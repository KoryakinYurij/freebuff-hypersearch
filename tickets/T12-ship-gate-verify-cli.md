# T12 — Design: Ship gate / verify CLI

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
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

## Resolution

_(open)_
