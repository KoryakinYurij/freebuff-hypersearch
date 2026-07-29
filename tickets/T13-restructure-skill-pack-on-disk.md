# T13 — Task: Restructure skill pack on disk

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Blocked by:** [T10 — Design: Progressive disclosure skill pack](T10-progressive-disclosure-skill-pack.md), [T11 — Design: Claims storage contract](T11-claims-storage-contract.md), [T12 — Design: Ship gate / verify CLI](T12-ship-gate-verify-cli.md)
> **Blocks:** —

## Question / Checklist

Материализовать решения T7–T12 в репозитории (исполнение после design-пакета). Не начинать, пока T10 закрыт.

Ожидаемый checklist (уточнится resolutions T8–T12):

- [ ] Разложить skill pack по layout из T10 (router + phases)
- [ ] Прописать paths run isolation из T8
- [ ] Phase 2/3 соответствуют full-text contract (T9)
- [ ] Claims write path по T11
- [ ] Phase 8 / gate вызывает `hypersearch verify` по T12 (если verify уже есть — или stub + TODO)
- [ ] README + AGENTS.md: discovery path, `uv run`, HYPERSEARCH_VAULT_DIR
- [ ] Удалить/redirect устаревший `skills/hypersearch.md` если deprecated
- [ ] Smoke: light-tier dry-run инструкции читаются end-to-end (без полного research, если дорого)

## Resolution

_(open)_
