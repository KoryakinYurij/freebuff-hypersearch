# T2 — Design: Skill-driven orchestration

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** fixedius (2026-07-25)
> **Status:** ✅ closed

## Question

Как организовать исследовательский пайплайн? Варианты:
1. **Python-скрипт** — жёсткий контроль, сложнее менять поведение
2. **Freebuff skill** — инструкции для агента, гибкая оркестрация через инструменты
3. **Гибрид** — Python для vault, skill для пайплайна

## Resolution

**Выбрано: гибрид (Python для vault, skill для пайплайна).**

- **Python** (`src/hypersearch/`) — vault management: CRUD, FTS5-поиск, CLI. Утилитарный код, не содержащий логики пайплайна.
- **Skill** (`skills/hypersearch.md`) — оркестрация: 8 фаз (decompose → width sweep → analyze → contradictions → draft → critique → patch → vault finalize). Каждая фаза описывает какие Freebuff-инструменты использовать и какие артефакты создать.

**Почему не Python-пайплайн:**
- Freebuff-агент (Buffy на DeepSeek) уже имеет доступ к `spawn_agents`, `researcher_web`, `researcher_docs`, `read_url`, `write_file` — нет смысла оборачивать это в Python.
- Skill-инструкции читаются агентом и исполняются native-инструментами — это ближе к тому, как работает оригинальный Hyperresearch (Claude Code skills).
- Легче итерировать: поправил `skills/hypersearch.md` — новое поведение в следующем прогоне, без переустановки пакета.

**Почему не чистый skill:**
- Vault-операции (SQLite, FTS5, sync) требуют кода — это не то, что агент должен делать вручную через `basher` с сырыми SQL-запросами.
- CLI даёт пользователю прямой доступ к vault вне исследовательских сессий.
