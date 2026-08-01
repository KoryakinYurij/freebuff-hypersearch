# T4 — Task: Project scaffolding

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** fixedius (2026-07-25)
> **Status:** ✅ closed

## Question / Checklist

Подготовить структуру проекта hypersearch в `projects/hypersearch/`:

- [x] Создать `projects/hypersearch/` со структурой
- [x] `pyproject.toml`: Python 3.12, hatchling, ruff + pytest
- [x] `src-layout`: `src/hypersearch/vault/{store,search}.py`, `cli.py`
- [x] `skills/hypersearch.md` — Skill Definition (8-фазный пайплайн)
- [x] `MAP.md` (wayfinder:map) + `CONTEXT.md` (domain glossary)
- [x] `tests/` — заготовка
- [x] `vault/notes/` — дефолтное хранилище
- [x] `.gitignore`: `.venv/`, `uv.lock`, `vault/notes/*`, `vault/*.db`
- [x] `uv sync` — проходит
- [x] `ruff check src/` — чисто

## Resolution

Проект создан. Все checklist-пункты выполнены.

**Файлы:**
- `src/hypersearch/vault/store.py` — VaultStore: CRUD + sync
- `src/hypersearch/vault/search.py` — VaultSearch: FTS5 search + ranked + backlinks
- `src/hypersearch/cli.py` — CLI: `hypersearch vault {add,search,list,show,sync,graph-hubs,backlinks}`
- `skills/hypersearch.md` — Skill Definition: 8 фаз, light/full tiers, gate check
- `MAP.md` — Wayfinder map
- `CONTEXT.md` — Domain glossary

**CI:**
- `uv sync` ✅
- `ruff check src/` — 0 issues ✅
