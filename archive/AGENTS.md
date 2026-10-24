# projects/hypersearch — Agent Instructions

Python-проект. Инструкции для агентов, работающих в этой директории.

> **Статус: проект архивирован (2026-08-01).** Активная разработка прекращена,
> новые задачи и тикеты не заводятся. Ниже — исторические инструкции; они сохранены
> для чтения кода/тикетов, но **не** являются руководством к продолжению работы.
> Итоговый ресёрч проекта — в `docs/` (см. README.md, статус-блок).

## Project Overview

**hypersearch** — deep research skill для Freebuff: 8-фазный пайплайн (decompose → sweep → draft → critique → patch → vault) с персистентным хранилищем источников. Python 3.12, src-layout, `uv`.

## Build & Test Commands

```bash
uv sync                   # установка зависимостей
uv run ruff check src/    # линтер (0 issues = ok)
uv run pytest tests/ -v   # тесты (пока нет — добавить)
```

Точка входа vault CLI: `uv run --directory <project> hypersearch vault {add,search,list,show,sync,graph-hubs,backlinks}`. Полный текст записывается только через stdin: `hypersearch vault add "<title>" --content - < file.txt`.

## Technology Stack & Constraints

- **Python 3.12+**, пакетный менеджер `uv`, билд-система `hatchling`
- **Vault:** SQLite FTS5 (standalone, не external content) + markdown с YAML frontmatter. Markdown = source of truth, SQLite = кеш для поиска.
- **Зависимости:** ноль внешних — нет PyYAML, нет pymupdf. Всё на stdlib + sqlite3.
- **Структура:** `src-layout` (`src/hypersearch/`). CLI — `cli.py`. Vault — `vault/store.py` + `vault/search.py`.
- **Скилл:** `skills/hypersearch/SKILL.md` — Skill Definition Format (инструкции для Buffy/агента-оркестратора). Обнаружение — через симлинк `~/.agents/skills/hypersearch`.

## Coding Conventions

- **Сначала прочитай CONTEXT.md** — доменный глоссарий терминов (Research Query, Atomic Item, Width Sweep, Vault Tag и т.д.).
- **src-layout:** весь код в `src/hypersearch/`. Точка входа: `src/hypersearch/cli.py:main()`.
- **Vault store:** `add_note()` пишет markdown (source of truth) + индексирует в SQLite. Триггер `notes_ai` создаёт FTS-строку с пустым body — Python обновляет body отдельно через `UPDATE notes_fts`.
- **Vault sync:** перестраивает SQLite из markdown. Код дропает триггеры и FTS таблицу перед `DELETE FROM notes`, затем вызывает `_init_tables()` для пересоздания. Не меняй порядок.
- **FTS5 search:** standalone FTS5. Дефисы в запросах парсятся как column operators (баг — избегай дефисов в поисковых запросах).
- **YAML frontmatter:** ручной парсер в `_parse_frontmatter()` — без PyYAML. Поддерживает только простые key: value строки.

## Boundaries & Exclusions

- **Не редактируй vault/index.db вручную** — это кеш, перестраивается через `sync`.
- **Не добавляй внешних зависимостей** без тикета в wayfinder.
- **Не меняй skills/hypersearch/SKILL.md** без прогона через wayfinder — это контракт между скиллом и агентом-оркестратором.
- **vault/notes/ и vault/*.db** — в .gitignore. Не коммить.

## Project Management (Wayfinder)

> **Приостановлено с 2026-08-01 (проект архивирован).** Ниже — исторические правила.

**Все задачи по проекту ведутся через wayfinder-скилл.** Это не опционально.

- **Карта проекта:** `MAP.md` (`wayfinder:map`) — индекс всех решений. Decisions so far = что сделано, Not yet specified = fog (что предстоит), Out of scope = сознательно исключено.
- **Тикеты:** `tickets/T*.md` — по одному на решение/исследование. Формат: номер + тип (Task/Research/Design) + вопрос + resolution.
- **Порядок работы:**
  1. Перед любой задачей — прочитай `MAP.md` (1–2 сек на ориентировку).
  2. Если задача уже в Decisions so far — читай тикет.
  3. Если задача в Not yet specified — создай тикет, отработай, закрой, обнови MAP.md.
  4. Если задача вне скоупа MAP.md — спроси пользователя, расширять ли Destination.
- **Wayfinder скилл:** `skill("wayfinder")` — загрузи перед планированием любой нетривиальной работы.
- **Связанные скиллы:** prototype, grilling, domain-modeling (по необходимости — см. MAP.md Notes).

## PR & Commit Guidelines

- **Один тикет = один коммит.** Атомарные изменения, не смешивать несвязанные правки.
- **Перед коммитом:** `uv run ruff check src/` — должно быть чисто.
- **Если изменение затрагивает решения проекта:** обнови MAP.md (Decisions so far / Not yet specified) в том же коммите.
- **Закрытый тикет остаётся в `tickets/`** — не удалять, resolution — часть истории проекта.
- **Vault-артефакты не коммитить:** `vault/notes/*.md` и `vault/*.db` в .gitignore, коммитятся только query.md, plan.md, draft.md — и то по желанию.
