"""VaultStore: SQLite + markdown CRUD for research notes.

Markdown files in vault/notes/ are the source of truth.
SQLite is a cache, fully rebuildable via `sync`.
"""

import os
import re
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path


def _vault_root() -> Path:
    """Resolve vault root via env var, parent walk-up, or CWD fallback."""
    env_val = os.getenv("HYPERSEARCH_VAULT_DIR")
    if env_val:
        return Path(env_val).expanduser()

    cwd = Path.cwd()
    for level in [cwd, *cwd.parents]:
        vault_cand = level / "vault"
        if vault_cand.is_dir():
            return vault_cand
        if (level / "pyproject.toml").exists():
            return vault_cand

    return cwd / "vault"


class VaultStore:
    """Manage the SQLite index for vault notes."""

    def __init__(self, db_path: Path | None = None):
        self.root = _vault_root()
        self.db_path = db_path or (self.root / "index.db")
        self._conn: sqlite3.Connection | None = None

    @property
    def conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(str(self.db_path))
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._init_tables()
        return self._conn

    def _init_tables(self) -> None:
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS notes (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                url TEXT,
                source_type TEXT DEFAULT 'web',
                fetched_at TEXT,
                quality_score REAL DEFAULT 0.5,
                file_path TEXT NOT NULL,
                byte_size INTEGER DEFAULT 0,
                word_count INTEGER DEFAULT 0
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts
                USING fts5(id, title, body);
            -- Triggers to keep FTS in sync (standalone FTS5 — use standard DELETE)
            CREATE TRIGGER IF NOT EXISTS notes_ai AFTER INSERT ON notes BEGIN
                INSERT INTO notes_fts(rowid, id, title, body)
                VALUES (new.rowid, new.id, new.title, '');
            END;
            CREATE TRIGGER IF NOT EXISTS notes_ad AFTER DELETE ON notes BEGIN
                DELETE FROM notes_fts WHERE rowid = old.rowid;
            END;
            CREATE TRIGGER IF NOT EXISTS notes_au AFTER UPDATE ON notes BEGIN
                DELETE FROM notes_fts WHERE rowid = old.rowid;
                INSERT INTO notes_fts(rowid, id, title, body)
                VALUES (new.rowid, new.id, new.title, '');
            END;
        """)

    # -- CRUD ----------------------------------------------------------------

    def add_note(
        self,
        title: str,
        content: str,
        *,
        url: str | None = None,
        source_type: str = "web",
        body_status: str | None = None,
        tags: list[str] | None = None,
        claims: list[str] | None = None,
        quality_score: float = 0.5,
        force: bool = False,
    ) -> str:
        """Create a markdown note + index it. Returns note id."""
        # URL dedup check
        if url and not force:
            existing = self.conn.execute(
                "SELECT id FROM notes WHERE url = ?", (url,)
            ).fetchone()
            if existing:
                raise ValueError(
                    f"URL already in vault as note {existing[0]!r}. Use --force to add anyway."
                )

        note_id = uuid.uuid4().hex[:12]
        now = datetime.now(UTC).isoformat()

        word_count = len(content.split())
        if body_status is None:
            if word_count >= 500:
                computed_status = "full"
            elif word_count >= 100:
                computed_status = "partial"
            else:
                computed_status = "empty"
        else:
            computed_status = body_status

        # Write markdown file
        self.root.mkdir(parents=True, exist_ok=True)
        notes_dir = self.root / "notes"
        notes_dir.mkdir(parents=True, exist_ok=True)
        file_path = notes_dir / f"{note_id}.md"

        frontmatter = [
            "---",
            f"id: {note_id}",
            f'title: "{title.replace(chr(34), chr(92) + chr(34))}"',
            f"source_type: {source_type}",
            f'body_status: "{computed_status}"',
            f"fetched_at: {now}",
            f"quality_score: {quality_score}",
        ]
        if url:
            frontmatter.append(f"url: \"{url}\"")
        if tags:
            frontmatter.append(f"tags: [{', '.join(tags)}]")
        if claims:
            frontmatter.append("claims:")
            for c in claims:
                frontmatter.append(f"  - \"{c}\"")
        frontmatter.append("---")

        file_path.write_text("\n".join(frontmatter) + "\n\n" + content, encoding="utf-8")

        # Index in SQLite
        word_count = len(content.split())
        self.conn.execute(
            """INSERT OR REPLACE INTO notes
               (id, title, url, source_type, fetched_at, quality_score, file_path, byte_size, word_count)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (note_id, title, url, source_type, now, quality_score,
             str(file_path.relative_to(self.root.parent)), len(content.encode()), word_count),
        )
        # Update FTS body (inserted empty by trigger, fill now)
        self.conn.execute(
            "UPDATE notes_fts SET body = ? WHERE rowid = ?",
            (content, self.conn.execute("SELECT rowid FROM notes WHERE id = ?", (note_id,)).fetchone()[0]),
        )
        self.conn.commit()
        return note_id

    def get_note(self, note_id: str, *, include_body: bool = False) -> dict | None:
        """Read a note by id.

        If include_body=True, reads the body from the markdown file and
        includes it under the 'body' key.
        """
        row = self.conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
        if row is None:
            return None
        result = dict(row)
        if include_body:
            parsed = self._read_frontmatter_for_body(result["file_path"])
            if parsed:
                result["body"] = parsed.get("body", "")
                result["body_status"] = parsed.get("body_status", "")
        return result

    def _read_frontmatter_for_body(self, rel_path: str) -> dict | None:
        """Read body text and body_status from a markdown note file."""
        full_path = self.root.parent / rel_path
        if not full_path.exists():
            return None
        text = full_path.read_text(encoding="utf-8")
        return self._parse_frontmatter(text)

    def update_note(
        self,
        note_id: str,
        *,
        quality_score: float | None = None,
        body_status: str | None = None,
    ) -> bool:
        """Update note metadata. Returns True if note found.

        quality_score is written to SQLite + markdown frontmatter.
        body_status is written to markdown frontmatter only (no SQLite column).
        At least one of quality_score or body_status must be provided.
        """
        if quality_score is None and body_status is None:
            return False  # nothing to update
        note = self.get_note(note_id)
        if note is None:
            return False

        file_path = self.root.parent / note["file_path"]
        text = file_path.read_text(encoding="utf-8")

        if quality_score is not None:
            self.conn.execute(
                "UPDATE notes SET quality_score = ? WHERE id = ?",
                (quality_score, note_id),
            )
            text = self._replace_frontmatter_field(text, "quality_score", str(quality_score))

        if body_status is not None:
            text = self._replace_frontmatter_field(text, "body_status", f'"{body_status}"')

        file_path.write_text(text, encoding="utf-8")
        self.conn.commit()
        return True

    @staticmethod
    def _replace_frontmatter_field(text: str, field: str, value: str) -> str:
        """Replace a frontmatter field value in markdown text.

        Handles both quoted and unquoted values. Appends the field
        before the closing '---' if it doesn't exist.
        """
        lines = text.split("\n")
        in_fm = False
        closing_idx = -1
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped == "---":
                if not in_fm:
                    in_fm = True
                else:
                    closing_idx = i
                    break
        if closing_idx == -1:
            return text

        for i in range(1, closing_idx):
            if re.match(rf"^{re.escape(field)}:\s*", lines[i].strip()):
                indent = len(lines[i]) - len(lines[i].lstrip())
                lines[i] = " " * indent + f"{field}: {value}"
                return "\n".join(lines)

        # Field not found — insert before closing ---
        lines.insert(closing_idx, f"{field}: {value}")
        return "\n".join(lines)

    def list_notes(self, limit: int = 50) -> list[dict]:
        """List recent notes."""
        rows = self.conn.execute(
            "SELECT id, title, url, source_type, fetched_at, quality_score, word_count "
            "FROM notes ORDER BY fetched_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

    # -- Sync ----------------------------------------------------------------

    def sync(self) -> dict:
        """Rebuild SQLite index from markdown files. Returns stats."""
        notes_dir = self.root / "notes"
        if not notes_dir.exists():
            return {"added": 0, "removed": 0, "total": 0}

        # Clear existing — drop triggers + FTS to bypass restrictive FTS5 match errors
        self.conn.executescript("""
            DROP TRIGGER IF EXISTS notes_ai;
            DROP TRIGGER IF EXISTS notes_ad;
            DROP TRIGGER IF EXISTS notes_au;
            DROP TABLE IF EXISTS notes_fts;
            DELETE FROM notes;
        """)
        self._init_tables()

        added = 0
        for md_file in sorted(notes_dir.glob("*.md")):
            try:
                text = md_file.read_text(encoding="utf-8")
                note = self._parse_frontmatter(text)
                if note.get("id") is None:
                    note["id"] = md_file.stem
                self.conn.execute(
                    """INSERT INTO notes
                       (id, title, url, source_type, fetched_at, quality_score, file_path, byte_size, word_count)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        note.get("id"),
                        note.get("title", md_file.stem),
                        note.get("url"),
                        note.get("source_type", "web"),
                        note.get("fetched_at"),
                        note.get("quality_score", 0.5),
                        str(md_file.relative_to(self.root.parent)),
                        len(text.encode()),
                        len(note.get("body", "").split()),
                    ),
                )
                # Trigger already created the FTS row with empty body — update it
                last_rowid = self.conn.execute("SELECT last_insert_rowid()").fetchone()[0]
                self.conn.execute(
                    "UPDATE notes_fts SET body = ? WHERE rowid = ?",
                    (note.get("body", ""), last_rowid),
                )
                added += 1
            except Exception as e:  # noqa: BLE001 — skip corrupted user files in sync
                import sys
                print(f"sync: skipping {md_file.name}: {e}", file=sys.stderr)
                continue

        self.conn.commit()
        return {"added": added, "removed": 0, "total": added}

    @staticmethod
    def _parse_frontmatter(text: str) -> dict:
        """Line-by-line YAML frontmatter parse without external dependencies."""
        result: dict = {"body": text}
        lines = text.split("\n")
        if not lines or lines[0].rstrip() != "---":
            return result

        closing_idx = -1
        for i in range(1, len(lines)):
            if lines[i].rstrip() == "---":
                closing_idx = i
                break

        if closing_idx == -1:
            return result

        result["body"] = "\n".join(lines[closing_idx + 1 :]).strip()
        for line in lines[1:closing_idx]:
            line = line.strip()
            if ":" in line:
                key, _, val = line.partition(":")
                key = key.strip()
                val = val.strip().strip('"')
                if key not in ("claims", "tags"):
                    result[key] = val
        return result

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None
