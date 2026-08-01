# hypersearch — Deep Research Skill for Freebuff

> **Статус: проект архивирован (2026-08-01).** Разработка прекращена; репозиторий
> сохраняется как архив исследования. Ключевой вывод: «тот же результат достижим
> заметно проще» — см. `docs/RESEARCH-SIMPLER-ALTERNATIVES-2026-08-01.md`,
> `docs/SKILL-BEST-PRACTICES-2026-08-01.md` (ремесло скиллов) и готовый черновик
> упрощённого скилла `docs/SKILL-hypersearch-v2-draft.md`. Текст ниже — историческое
> описание того, как был устроен проект до архивации.

Аналог [Hyperresearch](https://github.com/jordan-gibbs/hyperresearch), адаптированный под экосистему **Freebuff** (DeepSeek v4 Pro + Gemini).

## Что делает

Превращает Freebuff в агента глубокого исследования:
1. **Декомпозиция** — разбивает исследовательский запрос на атомарные подвопросы
2. **Width Sweep** — параллельный сбор источников через `researcher_web` + `researcher_docs`
3. **Анализ** — дайджест каждого источника, извлечение ключевых утверждений
4. **Противоречия** — поиск конфликтующих позиций между источниками
5. **Черновик** — синтезированный отчёт
6. **Критика** — адверсариальные критики ищут пробелы
7. **Патч** — хирургические правки, без перегенерации
8. **Vault** — все источники сохраняются в персистентное хранилище (SQLite + markdown)

## Установка

```bash
cd <корень репозитория>   # исторический вариант: cd projects/hypersearch
uv sync
```

Скилл загружается в Freebuff через `skill` tool: `skill("hypersearch")`.
(Установка и использование — только как историческая справка; проект архивирован.)

## Использование

```
> Загрузи скилл hypersearch и исследуй: "Каковы текущие подходы к квантовой коррекции ошибок?"
```

## Структура

```
docs/               # Итоговые research-документы (см. статус вверху):
                    #   RESEARCH-SIMPLER-ALTERNATIVES-…, SKILL-BEST-PRACTICES-…,
                    #   SKILL-hypersearch-v2-draft.md
src/hypersearch/
├── vault/          # Хранилище источников (SQLite + markdown)
│   ├── store.py    # CRUD для заметок
│   ├── search.py   # Полнотекстовый поиск (FTS5)
│   └── runs.py     # Изоляция research-run'ов (run init/status)
└── cli.py          # CLI: hypersearch vault {add,search,list,show,update,sync,graph-hubs,backlinks}, hypersearch run {init,status}

skills/
└── hypersearch/
    └── SKILL.md    # Skill Definition — инструкции для Buffy
                    # (~/.agents/skills/hypersearch — симлинк сюда)

vault/
├── notes/          # Markdown-заметки с YAML frontmatter (shared corpus)
└── runs/           # Изолированные артефакты research-run'ов (<дата>_<slug>/)
```

## CLI

Все команды вызываются из корня репозитория (или через `HYPERSEARCH_VAULT_DIR`):

```bash
uv run hypersearch <команда>   # исторический вариант: uv run --directory projects/hypersearch hypersearch <команда>
```

Каноническая форма для скилла (из любой директории) — абсолютный путь, см. `skills/hypersearch/SKILL.md`.

**Vault:**

```bash
# Добавить источник (полный текст — через stdin, не через аргумент)
hypersearch vault add "Title" --content - --url "https://..." < body.txt
hypersearch vault add "Title" --content - --url "https://..." --force < body.txt  # дубликат URL

# Поиск / просмотр
hypersearch vault search "query" --ranked -n 10
hypersearch vault show <id>            # метаданные
hypersearch vault show <id> --body     # метаданные + тело из markdown

# Обновление метаданных
hypersearch vault update <id> --quality-score 0.85
hypersearch vault update <id> --body-status full

# Синхронизация SQLite-индекса из markdown (markdown = source of truth)
hypersearch vault sync
```

**Runs:**

```bash
hypersearch run init "Topic Name"   # создаёт vault/runs/<дата>_<slug>/ + manifest.json + query.md + plan.md
hypersearch run status              # текущий активный run (vault/runs/_current)
```

Повторный `run init` с тем же slug завершается с ненулевым exit code.

## Лицензия

MIT
