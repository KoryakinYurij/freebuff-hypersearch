# T10 — Design: Progressive disclosure skill pack

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Blocked by:** [T7 — Task: Vault robustness and Skill packaging](T7-vault-robustness-and-skill-packaging.md), [T8 — Design: Run isolation layout](T8-run-isolation-layout.md), [T9 — Design: Full-text-at-fetch contract](T9-full-text-at-fetch-contract.md)
> **Blocks:** [T13 — Task: Restructure skill pack on disk](T13-restructure-skill-pack-on-disk.md)

## Question

Как разложить 8-фазный пайплайн, чтобы Freebuff/Buffy не терял процедуры к mid-run (урок hyperresearch V7→V8)?

Сейчас всё в одном `skills/hypersearch.md` (~233 строки). На light ок; на full (analysis → contradictions → draft → 4 critics → patch) риск context compaction / step-skipping.

Решить (без Claude-only `Skill` tool, если Freebuff его нет):

1. **Layout:** `SKILL.md` (router) + `phases/0N-*.md` — да/нет; альтернативы
2. **Как router грузит фазу?** явный `read_files phases/0N-….md` перед каждой фазой
3. **Что в router always-on?** principles, tier table, exit criteria list, path to vault CLI, **не** full procedures
4. **Что в каждой phase file?** goal, steps, tools, **checkable completion criterion**, artifacts paths (из T8), failure/escalation
5. **Tier routing:** light/full step lists — где живут (router only)
6. **Academic-first guidance** (до web) — в phase 2, не отдельный ticket
7. **Где физически:** `.agents/skills/hypersearch/` vs `skills/` vs symlink — согласовать с T7
8. **Deprecate** плоский `skills/hypersearch.md`?

**Критерий done:** tree + responsibilities router vs phase + light/full sequence table. Реализация — отдельный task (T13).

## Resolution

_(open)_
