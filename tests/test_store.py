"""Tests for VaultStore: CRUD, sync, frontmatter parsing."""

from hypersearch.vault.store import VaultStore


class TestAddNote:
    def test_basic(self, store, tmp_vault):
        """add_note creates markdown file and SQLite record."""
        nid = store.add_note("Hello", "World")
        assert len(nid) == 12
        # Markdown file exists
        md = tmp_vault / "notes" / f"{nid}.md"
        assert md.exists()
        text = md.read_text()
        assert "Hello" in text
        assert "World" in text
        # SQLite record exists
        note = store.get_note(nid)
        assert note is not None
        assert note["title"] == "Hello"
        assert note["source_type"] == "web"

    def test_with_all_fields(self, store, tmp_vault):
        """add_note with url, source_type, tags, claims, quality_score."""
        nid = store.add_note(
            "Title",
            "Content body here.",
            url="https://example.com",
            source_type="academic",
            tags=["ai", "research"],
            claims=["RAG is better", "FT is faster"],
            quality_score=0.9,
        )
        md = tmp_vault / "notes" / f"{nid}.md"
        text = md.read_text()
        assert 'url: "https://example.com"' in text
        assert "source_type: academic" in text
        assert "tags: [ai, research]" in text
        assert 'claims:' in text
        assert '"RAG is better"' in text
        note = store.get_note(nid)
        assert note["quality_score"] == 0.9
        assert note["source_type"] == "academic"

    def test_contents_fts_indexed(self, store):
        """Body is stored in FTS and searchable via raw SQL."""
        nid = store.add_note("FTS Test", "quantum entanglement is real")
        row = store.conn.execute(
            "SELECT body FROM notes_fts WHERE id = ?", (nid,)
        ).fetchone()
        assert row is not None
        assert "quantum entanglement" in row["body"]


class TestGetNote:
    def test_existing(self, store, note_id):
        note = store.get_note(note_id)
        assert note is not None
        assert note["title"] == "Test Note"

    def test_missing(self, store):
        assert store.get_note("nonexistent") is None


class TestListNotes:
    def test_returns_all(self, store, note_id):
        store.add_note("Second", "Content")
        notes = store.list_notes()
        assert len(notes) >= 2

    def test_respects_limit(self, store):
        for i in range(5):
            store.add_note(f"Note {i}", f"Content {i}")
        notes = store.list_notes(limit=3)
        assert len(notes) == 3

    def test_ordered_by_date_desc(self, store):
        store.add_note("Old", "Content")
        store.add_note("New", "Content")
        notes = store.list_notes()
        # Most recent first
        assert notes[0]["title"] == "New"


class TestSync:
    def test_empty_dir(self, store, tmp_vault):
        """Sync with no markdown files returns zero stats."""
        # Clear any existing files
        notes_dir = tmp_vault / "notes"
        if notes_dir.exists():
            for f in notes_dir.glob("*.md"):
                f.unlink()
        stats = store.sync()
        assert stats == {"added": 0, "removed": 0, "total": 0}

    def test_rebuilds_from_markdown(self, store, tmp_vault):
        """Sync rebuilds SQLite from surviving markdown files."""
        store.add_note("Keep Me", "I survive sync.")
        store.add_note("Also Keep", "Me too.")
        # Delete the SQLite DB to force full rebuild
        db = tmp_vault / "index.db"
        db.unlink(missing_ok=True)
        # Re-create store (triggers fresh init)
        store2 = VaultStore(db_path=db)
        stats = store2.sync()
        assert stats["added"] == 2
        assert stats["total"] == 2
        notes = store2.list_notes()
        titles = {n["title"] for n in notes}
        assert "Keep Me" in titles
        assert "Also Keep" in titles
        # Verify FTS is searchable after sync
        from hypersearch.vault import VaultSearch
        s = VaultSearch(store2)
        results = s.search("survive")
        assert len(results) > 0
        store2.close()

    def test_handles_empty_markdown(self, store, tmp_vault):
        """Empty markdown files are handled gracefully."""
        notes_dir = tmp_vault / "notes"
        notes_dir.mkdir(exist_ok=True)
        (notes_dir / "empty.md").write_text("")
        store.add_note("Good", "Valid note.")
        stats = store.sync()
        assert stats["total"] >= 2

    def test_handles_corrupted_markdown(self, store, tmp_vault):
        """Binary/corrupted markdown is skipped without crashing sync."""
        notes_dir = tmp_vault / "notes"
        notes_dir.mkdir(exist_ok=True)
        (notes_dir / "corrupt.md").write_bytes(b"\x00\x01\x02binary junk")
        store.add_note("Good", "Valid note.")
        stats = store.sync()
        # Corrupt file is skipped; only the good note counts
        assert stats["total"] >= 1

    def test_sync_notes_dir_missing_early_return(self, store, tmp_vault):
        """Sync returns early when vault/notes/ doesn't exist — no side effects."""
        # Ensure triggers exist before sync
        _ = store.conn
        triggers_before = store.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger'"
        ).fetchall()

        notes_dir = tmp_vault / "notes"
        if notes_dir.exists():
            import shutil
            shutil.rmtree(notes_dir)

        stats = store.sync()
        assert stats == {"added": 0, "removed": 0, "total": 0}

        # Triggers untouched (no drop happened)
        triggers_after = store.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger'"
        ).fetchall()
        assert len(triggers_after) == len(triggers_before)


class TestParseFrontmatter:
    @staticmethod
    def _parse(text):
        return VaultStore._parse_frontmatter(text)

    def test_valid(self):
        result = self._parse("---\nid: abc123\ntitle: \"My Title\"\n---\n\nBody text.")
        assert result["id"] == "abc123"
        assert result["title"] == "My Title"
        assert result["body"] == "Body text."

    def test_no_frontmatter(self):
        result = self._parse("Just plain text, no frontmatter.")
        assert result["body"] == "Just plain text, no frontmatter."
        assert "id" not in result

    def test_skips_claims_and_tags_keys(self):
        """Parser ignores 'claims' and 'tags' keys in frontmatter."""
        result = self._parse(
            "---\nid: x\ntitle: \"T\"\nclaims: ignored\ntags: [also, ignored]\n---\n\nBody."
        )
        assert "claims" not in result
        assert "tags" not in result
        assert result["id"] == "x"


class TestClose:
    def test_closes_connection(self, store):
        # Trigger lazy connection init
        _ = store.conn
        assert store._conn is not None
        store.close()
        assert store._conn is None

    def test_double_close_safe(self, store):
        store.close()
        store.close()  # no-op
        assert store._conn is None
