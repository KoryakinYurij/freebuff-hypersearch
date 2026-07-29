# T11 — Design: Claims storage contract

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Blocked by:** [T9 — Design: Full-text-at-fetch contract](T9-full-text-at-fetch-contract.md)
> **Blocks:** [T12 — Design: Ship gate / verify CLI](T12-ship-gate-verify-cli.md) (частично — quote/claim checks)

## Question

Где живут claims, чтобы phase 3/4 и search на них опирались без ложного контракта?

Сейчас `add_note` **пишет** YAML-list `claims:`, а `_parse_frontmatter` **скипает** `claims`/`tags` — после `sync` claims не first-class. Phase 3 говорит «добавь claims в frontmatter», phase 4 — «сравни claims».

Варианты:

| Option | Pros | Cons |
|--------|------|------|
| A. Claims в body (`## Claims`) | FTS индексирует, zero YAML complexity | structured query слабее |
| B. Нормальный YAML list + parser | ближе к original frontmatter | crude parser растёт |
| C. SQLite table `claims` | queryable, original-like | больше кода, dual write |
| D. Отдельный `claims.json` per run | просто для contradictions | не compounding across runs |

Решить MVP-выбор (один), правила записи агентом, влияние на `sync`/search, что **не** делать (не PyYAML ради list).

**Критерий done:** chosen option + write/read path + что индексируется.

## Resolution

_(open)_
