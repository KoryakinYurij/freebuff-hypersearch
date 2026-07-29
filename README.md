# hypersearch — Deep Research Skill for Freebuff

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
cd projects/hypersearch
uv sync
```

Скилл загружается в Freebuff через `skill` tool: `skill("hypersearch")`.

## Использование

```
> Загрузи скилл hypersearch и исследуй: "Каковы текущие подходы к квантовой коррекции ошибок?"
```

## Структура

```
src/hypersearch/
├── vault/          # Хранилище источников (SQLite + markdown)
│   ├── store.py    # CRUD для заметок
│   └── search.py   # Полнотекстовый поиск (FTS5)
└── cli.py          # CLI: hypersearch vault {add,search,list,sync,show}

skills/
└── hypersearch/
    └── SKILL.md    # Skill Definition — инструкции для Buffy
                    # (~/.agents/skills/hypersearch — симлинк сюда)

vault/notes/        # Markdown-заметки с YAML frontmatter
```

## Лицензия

MIT
