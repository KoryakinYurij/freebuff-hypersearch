# T1 — Research: Vault architecture

> **Labels:** `wayfinder:research` `afk`
>
> **Assigned to:** fixedius (2026-07-25)
> **Status:** ✅ closed

## Question

Как организовать персистентное хранилище источников? Оригинальный Hyperresearch использует SQLite + markdown (markdown = truth, SQLite = cache для поиска). Нужно ли портировать 1:1 или можно упростить под Freebuff?

## Resolution

**Выбрано: SQLite + markdown, как в оригинале, но без внешних зависимостей.**

- **Markdown** — source of truth. Заметки в `vault/notes/*.md` с YAML frontmatter (id, title, url, source_type, fetched_at, quality_score, tags, claims).
- **SQLite FTS5** — rebuildable cache для полнотекстового поиска. `vault/index.db`.
- **FTS5 standalone** (не external content) — упрощение относительно оригинала: триггеры на INSERT/UPDATE/DELETE держат FTS в sync, плюс ручной UPDATE для body.
- **Без PyYAML** — crude parser на 30 строк, избегает транзитивной зависимости.
- **Без pymupdf** — PDF extraction вне скоупа MVP.

**CLI:** `hypersearch vault {add,search,list,show,sync,graph-hubs,backlinks}`.

**Принятые компромиссы:**
- Frontmatter-парсер не обрабатывает вложенные списки (claims, tags) — acceptable для MVP.
- sync() перестраивает индекс с нуля — не инкрементальный, но для масштаба vault'а в сотни заметок это ок.
