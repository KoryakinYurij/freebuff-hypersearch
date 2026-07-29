# T6 — Task: pytest tests

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** Buffy (DeepSeek v4 Pro, 2026-07-25)
> **Status:** ✅ closed

## Question / Checklist

Написать pytest-тесты на vault store и search. Покрыть: CRUD, sync, frontmatter-парсинг, FTS-индексацию, поиск (ranked/unranked), backlinks, graph_hubs.

- [x] `tests/conftest.py` — фикстуры: `tmp_vault` (monkeypatch `_vault_root`), `store`, `search`, `note_id`
- [x] `tests/test_store.py` — 17 тестов: add_note, get_note, list_notes, sync, _parse_frontmatter, close
- [x] `tests/test_search.py` — 12 тестов: search, ranked, backlinks, graph_hubs
- [x] 29/29 pass, ruff clean

## Resolution

29 тестов, все зелёные. Изоляция через `tmp_path` + `monkeypatch` — каждый тест со свежим in-memory SQLite, не трогает реальный vault.

**Покрытие:**
- `add_note`: basic, all optional fields, FTS body indexing
- `get_note`: existing → dict, missing → None
- `list_notes`: count, limit, date ordering
- `sync`: empty dir, rebuild from markdown (+ FTS searchable), corrupted binary (skip), empty markdown, notes_dir missing early return (triggers preserved)
- `_parse_frontmatter`: valid YAML, no frontmatter, malformed, claims/tags keys skipped
- `close`: single, double (safe no-op)
- `search`: match, no results, empty query → all, limit, ranked (quality_score weighting), include_body
- `graph_hubs`: source_type clustering
- `backlinks`: same domain, no URL, nonexistent ID, solo domain

**Попутный баг-фикс:** ranked search в `search.py` использовал `rank / (quality_score + 0.01)`, но FTS5 BM25 rank — отрицательные числа. Деление на quality_score делало higher quality *хуже*. Исправлено на `rank * (quality_score + 0.01)`.

**Верификация:**
```bash
cd projects/hypersearch
uv run pytest tests/ -v    # 29 passed
uv run ruff check tests/ src/  # All checks passed
```
