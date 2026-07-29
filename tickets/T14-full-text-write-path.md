# T14 — Task: Full-text write path

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Blocked by:** [T9 — Design: Full-text-at-fetch contract](T9-full-text-at-fetch-contract.md) ✅
> **Blocks:** —

## Question / Checklist

Материализовать контракт T9. Без этого тикета решение T9 остаётся текстом: пайплайн продолжит писать в vault заметки по 24 слова.

- [ ] **CLI приём тела:** `vault add --content -` читает полный текст из stdin (альтернатива/дополнение — `--content-file PATH`). Причина: десятки килобайт в argv через shell-кавычки рвутся на первом апострофе.
- [ ] **`body_status`:** вычисляется при записи заметки по порогам T9 (`full` ≥ 500 слов, `partial` 100–499, `empty` < 100), пишется в frontmatter, читается при `sync`. Значения `paywall` / `error` ставятся агентом явным флагом.
- [ ] **Тесты:** stdin-путь, пороги `body_status`, round-trip через `sync`.
- [ ] **Скилл, фаза 2:** «сохрани сниппет» → «сохрани полный текст через stdin; верни в контекст только `id`, `word_count`, `body_status`».
- [ ] **Скилл, фаза 3:** явный запрет повторного `read_url` по источникам, уже лежащим в vault с телом.
- [ ] **Скилл, gate:** light-tier draft разрешён только при доле `full` ≥ 60%.
- [ ] **README / AGENTS.md:** обновить примеры `vault add` под новый путь записи.

## Resolution

_(open)_
