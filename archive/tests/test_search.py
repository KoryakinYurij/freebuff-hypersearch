"""Tests for VaultSearch: full-text search, ranked, backlinks, graph hubs."""



class TestSearch:
    def test_finds_match(self, search, store):
        store.add_note("RAG Guide", "Retrieval-Augmented Generation explained.")
        store.add_note("Quantum Physics", "Qubits and superposition.")
        results = search.search("retrieval generation")
        assert len(results) == 1
        assert results[0]["title"] == "RAG Guide"

    def test_empty_query_returns_all(self, search, store):
        store.add_note("A", "One")
        store.add_note("B", "Two")
        results = search.search("")
        assert len(results) == 2

    def test_no_results(self, search, store):
        store.add_note("Something", "Else")
        results = search.search("zzz_nonexistent_term_zzz")
        assert len(results) == 0

    def test_ranked(self, search, store):
        """Ranked search weights results by quality_score — higher quality ranks higher."""
        # Identical content so FTS rank is equal; quality_score breaks the tie
        store.add_note("Low Quality", "RAG retrieval augmented generation", quality_score=0.2)
        store.add_note("High Quality", "RAG retrieval augmented generation", quality_score=0.9)
        results = search.search("RAG", ranked=True)
        assert len(results) >= 2
        # Higher quality → lower combined_rank → appears first
        assert results[0]["title"] == "High Quality"

    def test_include_body(self, search, store, note_id):
        results = search.search("test content", include_body=True)
        assert len(results) >= 1
        assert "_note" in results[0]
        assert results[0]["_note"]["title"] == "Test Note"

    def test_respects_limit(self, search, store):
        for i in range(5):
            store.add_note(f"Note {i}", "common search term")
        results = search.search("common search", limit=3)
        assert len(results) == 3


class TestGraphHubs:
    def test_clusters_by_source_type(self, search, store):
        store.add_note("Blog A", "Content", source_type="blog")
        store.add_note("Blog B", "Content", source_type="blog")
        store.add_note("Academic", "Content", source_type="academic")
        hubs = search.graph_hubs()
        assert len(hubs) >= 2
        source_types = {h["source_type"] for h in hubs}
        assert "blog" in source_types
        assert "academic" in source_types
        # Blog cluster should have count >= 2
        blog = next(h for h in hubs if h["source_type"] == "blog")
        assert blog["cnt"] >= 2


class TestBacklinks:
    def test_finds_same_domain(self, search, store):
        nid = store.add_note("Source A", "Content", url="https://example.com/page1")
        store.add_note("Source B", "Content", url="https://example.com/page2")
        store.add_note("Other", "Content", url="https://other.com/page")
        links = search.backlinks(nid)
        assert len(links) == 1
        assert links[0]["title"] == "Source B"

    def test_no_url_returns_empty(self, search, store):
        nid = store.add_note("No URL", "Content")
        links = search.backlinks(nid)
        assert links == []

    def test_nonexistent_note_returns_empty(self, search):
        links = search.backlinks("nonexistent")
        assert links == []

    def test_no_backlinks_for_solo_domain(self, search, store):
        nid = store.add_note("Solo", "Content", url="https://solo.com/page")
        links = search.backlinks(nid)
        assert links == []
