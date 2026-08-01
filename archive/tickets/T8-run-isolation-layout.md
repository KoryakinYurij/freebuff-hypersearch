# T8 — Design: Run isolation layout

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** ✅ closed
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

**Реализовано 2026-07-31.**

1. **Shared corpus:** `vault/notes/` — общий для всех ранов.
2. **Run artifacts:** `vault/runs/<YYYY-MM-DD>_<slug>/` — изолированная директория на каждый run: `manifest.json`, `query.md`, `plan.md`, `draft.md`, `critique.md`, `contradictions.md`, `final_report.md`.
3. **Vault tag:** `<date>_<slug>` генерируется CLI: `hypersearch run init "Topic Name"`. Дата по UTC.
4. **manifest.json:** минимальная schema — `run_id`, `topic`, `slug`, `created_at`, `phase`, `source_ids`, `tool_calls`, `errors`, `profile`. Достаточно для MVP; resume semantics отложены.
5. **CLI surface:** `hypersearch run init|status`. `vault/runs/_current` — symlink на активный run. Повторный `init` с тем же slug → ошибка; `status` не падает на битых симлинках/JSON.

**Отложено:** full resume (partial re-entry mid-phase). Manifest — foundation, не full state machine.

**Тесты:** 15 новых (slugify, init, status, edge-case регрессии из аудита: duplicate init → exit code 2, broken symlink, corrupted/missing manifest).
