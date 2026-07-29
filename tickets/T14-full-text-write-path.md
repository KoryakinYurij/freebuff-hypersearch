# T14 — Task: Full-text write path

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** agy (Antigravity CLI, 2026-07-29)
> **Status:** ✅ closed
>
> **Blocked by:** [T9 — Design: Full-text-at-fetch contract](T9-full-text-at-fetch-contract.md) ✅
> **Blocks:** —

## Question / Checklist

Материализовать контракт T9. Без этого тикета решение T9 остаётся текстом: пайплайн продолжит писать в vault заметки по 24 слова.

- [x] **CLI приём тела:** `vault add --content -` читает полный текст из stdin (альтернатива/дополнение — `--content-file PATH`). Причина: десятки килобайт в argv через shell-кавычки рвутся на первом апострофе.
- [x] **`body_status`:** вычисляется при записи заметки по порогам T9 (`full` ≥ 500 слов, `partial` 100–499, `empty` < 100), пишется в frontmatter, читается при `sync`. Значения `paywall` / `error` ставятся агентом явным флагом.
- [x] **Тесты:** stdin-путь, пороги `body_status`, round-trip через `sync`.
- [x] **Скилл, фаза 2:** «сохрани сниппет» → «сохрани полный текст через stdin; верни в контекст только `id`, `word_count`, `body_status`».
- [x] **Скилл, фаза 3:** явный запрет повторного `read_url` по источникам, уже лежащим в vault с телом.
- [x] **Скилл, gate:** light-tier draft разрешён только при доле `full` ≥ 60%.
- [x] **README / AGENTS.md:** обновить примеры `vault add` под новый путь записи.

## Resolution

**CLI:** `--content -` читает тело из stdin. Реализовано в `cmd_add`; вариант `--content-file` не понадобился — stdin покрывает случай. Добавлен `--body-status` с `choices` для явного проставления `paywall` / `error` / `empty`.

**`body_status`:** вычисляется в `add_note` по порогам T9, пишется в frontmatter сразу после `source_type`. Явно переданное значение приоритетнее вычисленного. Колонку в SQLite **не** добавляли: markdown остаётся source of truth, `_parse_frontmatter` подхватывает поле как обычную пару ключ-значение.

**Скилл:** фаза 2 требует полный текст от субагентов, пишет его через stdin и возвращает в контекст оркестратора только `id` / `title` / `url` / `word_count` / `body_status`. Фаза 3 больше не делает re-crawl — тело берётся из vault, `read_url` остался только как одна попытка добора для `empty` / `error`. В Gate Check добавлены два пункта (доля `full` ≥ 60%, запрет цитат на `empty`/`paywall`/`error`), в раздел tiers — ограничение light.

**Документация:** примеров `vault add` в README/AGENTS.md не оказалось; вместо этого поправлена строка точки входа CLI в AGENTS.md (канонический вызов из T7 + stdin-путь).

**Проверка:** 43 теста зелёные (38 + 5 новых в `tests/test_body_status.py`), ruff чист. Живой прогон: 600 слов через `printf ... | hypersearch vault add --content -` → заметка с `body_status: "full"`, тестовая заметка удалена, корпус вернулся к 26.

**Что осталось незакрытым:** старые 26 заметок по контракту T9 — брак (медиана 24 слова), их статус не проставлен задним числом. Первый же новый прогон соберёт корпус заново; до этого цитировать их нельзя.
