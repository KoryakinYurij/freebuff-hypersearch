# T12 — Design: Ship gate / verify CLI

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** ❄️ frozen (расширенная часть) — до появления реального failure corpus
>
> **Blocked by:** [T8 — Design: Run isolation layout](T8-run-isolation-layout.md), [T9 — Design: Full-text-at-fetch contract](T9-full-text-at-fetch-contract.md)
> **Blocks:** —

## Question

Какие ship-checks делаем **жёстко в CLI** (exit non-zero), а какие оставляем agent checklist?

Оригинал выигрывает structural enforcement: quote-integrity, citation binding, retracted sources, patch-only tool-lock. Freebuff не даёт tool-lock — checklist в markdown агент skip'ает под давлением.

Спроектировать минимальный:

```bash
uv run hypersearch verify <vault_tag>
```

1. **Must-block (MVP):**
   - citation ids из report → существующие note ids?
   - quoted spans ⊆ body какой-то note? (нужен full text — T9)
   - `query.md` / required artifacts present for tier?
   - CRITICAL findings resolved? (как кодируем resolution — файл? markers?)
2. **Warn-only (MVP):** avg quality_score, coverage atomic items (hard без NLP?)
3. **Out of verify MVP:** LLM cite-check, independence audit, retraction APIs
4. **Output:** human text + `-j` JSON? exit codes?
5. **Связь со скиллом:** phase 8 / gate section вызывает verify; ship only if 0

**Критерий done:** spec команд + список checks с severity + что сознательно soft.

## Сужение области (2026-07-31)

Расширенный gate заморожен: строить длинный список проверок до того, как есть корпус реальных отказов, — значит угадывать, что именно ломается. Проверки будут описывать воображаемые сбои, а не наблюдённые.

Граница проходит по тому, что CLI **способен** доказать:

**Механически проверяемо (остаётся в MVP):**
- манифест существует, обязательные артефакты фазы непусты;
- каждый citation id из отчёта резолвится в существующий note id;
- нет ссылок на заметки со статусом `empty` / `paywall` / `error`;
- доля `body_status: full` ≥ 60% (порог из T9, замер — медиана 24 слова на старом корпусе);
- список источников в отчёте совпадает с манифестом;
- бюджеты (tool calls, источники) не превышены.

**Механически недоказуемо (не пытаться загонять в CLI):**
- цитата семантически подтверждает утверждение;
- claim не искажает источник;
- противоречащие источники сопоставимы между собой;
- отчёт достаточно глубокий.

Второй список — отдельные LLM/agent-проверки с явными `confidence` и `severity`, сохраняемые как артефакт прогона. Они не блокируют exit code, пока не наберётся статистика по их точности.

Разморозить, когда: 3–5 прогонов вертикального среза дали конкретные наблюдённые режимы отказа.

## Resolution

_(open)_
