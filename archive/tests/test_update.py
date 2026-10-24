"""Tests for vault update, show --body, and URL deduplication."""

import pytest

from hypersearch.vault.store import VaultStore


class TestShowBody:
    def test_get_note_with_body(self, store, tmp_vault):
        """get_note(include_body=True) returns body and body_status from markdown."""
        body = " ".join(["word"] * 600)
        nid = store.add_note("Show Me", body)
        note = store.get_note(nid, include_body=True)
        assert note is not None
        assert note["title"] == "Show Me"
        assert note["body"] == body
        assert note["body_status"] == "full"

    def test_get_note_with_body_status_comes_from_frontmatter(self, store, tmp_vault):
        """body_status read-back works after update."""
        nid = store.add_note("Status Readback", "Short.", body_status="empty")
        store.update_note(nid, body_status="full")
        note = store.get_note(nid, include_body=True)
        assert note["body_status"] == "full"

    def test_get_note_without_body_default(self, store, tmp_vault):
        """get_note() without include_body does not include 'body' key."""
        nid = store.add_note("No Body Key", "Hidden content")
        note = store.get_note(nid)
        assert note is not None
        assert note["title"] == "No Body Key"
        assert "body" not in note

    def test_show_body_nonexistent_file(self, store, tmp_vault):
        """get_note with include_body handles missing file gracefully."""
        nid = store.add_note("Will Be Deleted", "Content")
        # Delete the markdown file
        md = tmp_vault / "notes" / f"{nid}.md"
        md.unlink()
        note = store.get_note(nid, include_body=True)
        assert note is not None
        assert "body" not in note


class TestUpdateNote:
    def test_update_quality_score(self, store, tmp_vault):
        """update_note changes quality_score in SQLite and frontmatter."""
        nid = store.add_note("Update Me", "Body text.")
        ok = store.update_note(nid, quality_score=0.95)
        assert ok

        note = store.get_note(nid)
        assert note["quality_score"] == 0.95

        # Check markdown frontmatter
        md = tmp_vault / "notes" / f"{nid}.md"
        text = md.read_text()
        assert "quality_score: 0.95" in text

    def test_update_body_status(self, store, tmp_vault):
        """update_note changes body_status in frontmatter."""
        nid = store.add_note("Status Change", "Body text.", body_status="empty")
        ok = store.update_note(nid, body_status="full")
        assert ok

        md = tmp_vault / "notes" / f"{nid}.md"
        text = md.read_text()
        assert 'body_status: "full"' in text

    def test_update_both_fields(self, store):
        nid = store.add_note("Both", "Body.")
        ok = store.update_note(nid, quality_score=0.5, body_status="partial")
        assert ok

    def test_update_nonexistent(self, store):
        ok = store.update_note("nonexistent", quality_score=0.8)
        assert not ok

    def test_update_with_no_fields_returns_false(self, store):
        """update_note with no kwargs is a no-op — returns False."""
        nid = store.add_note("No-op", "Body.")
        ok = store.update_note(nid)
        assert not ok

    def test_update_idempotent(self, store, tmp_vault):
        """Double update does not corrupt frontmatter."""
        nid = store.add_note("Idempotent", "Body text.")
        store.update_note(nid, quality_score=0.7)
        store.update_note(nid, quality_score=0.9)

        note = store.get_note(nid)
        assert note["quality_score"] == 0.9

        md = tmp_vault / "notes" / f"{nid}.md"
        text = md.read_text()
        # Only one quality_score line
        assert text.count("quality_score:") == 1

    def test_update_preserves_body(self, store, tmp_vault):
        """update_note must not touch body text."""
        body = "Critical research content that must survive."
        nid = store.add_note("Preserve", body)
        store.update_note(nid, quality_score=0.8)

        note = store.get_note(nid, include_body=True)
        assert note["body"] == body


class TestReplaceFrontmatterField:
    def test_replace_existing_quoted(self):
        text = '---\nid: abc\ntitle: "Hello"\n---\n\nBody.'
        result = VaultStore._replace_frontmatter_field(text, "title", '"World"')
        assert 'title: "World"' in result
        assert "Hello" not in result

    def test_replace_existing_unquoted(self):
        text = '---\nid: abc\nquality_score: 0.5\n---\n\nBody.'
        result = VaultStore._replace_frontmatter_field(text, "quality_score", "0.9")
        assert "quality_score: 0.9" in result

    def test_append_new_field(self):
        text = '---\nid: abc\ntitle: "T"\n---\n\nBody.'
        result = VaultStore._replace_frontmatter_field(text, "quality_score", "0.8")
        assert "quality_score: 0.8" in result
        assert 'title: "T"' in result  # original preserved

    def test_no_frontmatter(self):
        text = "Just a body, no frontmatter."
        result = VaultStore._replace_frontmatter_field(text, "quality_score", "0.5")
        assert result == text


class TestURLDedup:
    def test_duplicate_url_raises(self, store):
        """Adding same URL twice raises ValueError."""
        url = "https://unique.example.com/article"
        store.add_note("First", "Content", url=url)
        with pytest.raises(ValueError, match="URL already in vault"):
            store.add_note("Second", "Content", url=url)

    def test_force_allows_duplicate(self, store):
        """force=True bypasses URL dedup check."""
        url = "https://force.example.com/article"
        nid1 = store.add_note("First", "Content", url=url)
        nid2 = store.add_note("Second", "Content", url=url, force=True)
        assert nid1 != nid2

        note1 = store.get_note(nid1)
        note2 = store.get_note(nid2)
        assert note1["url"] == note2["url"]

    def test_no_url_no_dedup(self, store):
        """Notes without URL never conflict."""
        nid1 = store.add_note("First", "Content")
        nid2 = store.add_note("Second", "Content")
        assert nid1 != nid2
