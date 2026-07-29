# T8 — Design: Run isolation layout

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Blocked by:** —
> **Blocks:** [T10 — Design: Progressive disclosure skill pack](T10-progressive-disclosure-skill-pack.md), [T12 — Design: Ship gate / verify CLI](T12-ship-gate-verify-cli.md)

## Question

Как изолировать артефакты одного research-run, не ломая shared vault corpus?

Сейчас `vault/query.md`, `plan.md`, `draft.md` лежат в корне vault — второй запуск затирает первый. Оригинал hyperresearch держит `research/runs/<vault_tag>/` + manifest + resume. Нужно решить layout под Freebuff MVP:

1. **Где shared corpus?** (`vault/notes/` остаётся общим?)
2. **Где run artifacts?** (`query`, `plan`, `draft`, `critique`, `final_report`, contradictions…)
3. **Как генерируется `vault_tag`?** (slug из query? timestamp? CLI `run init`?)
4. **Нужен ли `manifest.json` уже в MVP?** (phase status / resume) — да/нет и минимальная schema
5. **CLI surface:** только convention в скилле, или `hypersearch run init|status`?

**Критерий done:** одностраничный resolution с деревом путей + кто пишет что + что можно отложить (resume full).

## Resolution

_(open)_
