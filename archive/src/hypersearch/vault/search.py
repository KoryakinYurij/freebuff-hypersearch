"""VaultSearch: full-text search over vault notes via SQLite FTS5."""


from .store import VaultStore


class VaultSearch:
    """Search the vault's SQLite FTS5 index."""

    def __init__(self, store: VaultStore | None = None):
        self.store = store or VaultStore()

    def search(
        self,
        query: str,
        *,
        include_body: bool = False,
        limit: int = 20,
        ranked: bool = False,
    ) -> list[dict]:
        """Full-text search. Ranked mode weighs by quality_score."""
        if not query.strip():
            return self.store.list_notes(limit)

        if ranked:
            rows = self.store.conn.execute(
                """SELECT n.id, n.title, n.url, n.source_type, n.fetched_at,
                          n.quality_score, n.word_count,
                          rank * (n.quality_score + 0.01) AS combined_rank
                   FROM notes_fts f
                   JOIN notes n ON f.id = n.id
                   WHERE notes_fts MATCH ?
                   ORDER BY combined_rank ASC
                   LIMIT ?""",
                (query, limit),
            ).fetchall()
        else:
            rows = self.store.conn.execute(
                """SELECT n.id, n.title, n.url, n.source_type, n.fetched_at,
                          n.quality_score, n.word_count,
                          rank
                   FROM notes_fts f
                   JOIN notes n ON f.id = n.id
                   WHERE notes_fts MATCH ?
                   ORDER BY rank
                   LIMIT ?""",
                (query, limit),
            ).fetchall()

        results = [dict(r) for r in rows]

        if include_body:
            for r in results:
                note = self.store.get_note(r["id"])
                if note:
                    r["_note"] = note

        return results

    def graph_hubs(self, limit: int = 20) -> list[dict]:
        """Most-connected notes by URL domain clusters (simplified: by source_type)."""
        rows = self.store.conn.execute(
            """SELECT source_type, COUNT(*) as cnt, AVG(quality_score) as avg_quality
               FROM notes GROUP BY source_type
               ORDER BY cnt DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

    def backlinks(self, note_id: str) -> list[dict]:
        """Notes that share tags or URL domain with the given note."""
        note = self.store.get_note(note_id)
        if not note or not note.get("url"):
            return []

        domain = self._domain(note["url"])
        if not domain:
            return []
        rows = self.store.conn.execute(
            """SELECT id, title, url, quality_score
               FROM notes WHERE id != ? AND url LIKE ?
               ORDER BY quality_score DESC LIMIT 20""",
            (note_id, f"%://{domain}/%"),
        ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def _domain(url: str) -> str:
        from urllib.parse import urlparse
        return urlparse(url).netloc

    def close(self) -> None:
        self.store.close()
