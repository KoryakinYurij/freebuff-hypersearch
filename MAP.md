# hypersearch — Wayfinder Map

> **Label:** `wayfinder:map`

## Destination

Работающий deep-research **harness** для Freebuff (не монолитный research-prompt): discoverable skill с progressive disclosure, run-scoped артефактами, full-text vault corpus и hard ship-gate (`verify`), на базе 8-фазного пайплайна и stdlib SQLite+markdown vault.

## Notes

- **Язык:** Python 3.12 с `uv`, src-layout `src/hypersearch/`
- **Vault:** markdown = truth, SQLite FTS5 = cache; shared `notes/` + isolated `runs/<tag>/` (решение — в открытых design-тикетах)
- **Скилл:** цель — `.agents/skills/hypersearch/` (router + phase files); плоский `skills/hypersearch.md` — legacy MVP
- **Оркестратор:** Buffy (DeepSeek v4 Pro); сбор — `researcher_web` / `researcher_docs`; thinker — Gemini
- **CLI:** `uv run hypersearch vault …`; ship-gate — `hypersearch verify` (design)
- **Консультации:** wayfinder, prototype, grilling, writing-great-skills
- **Wayfinder mode:** chart decisions first; execution tickets only after their design blockers close. One ticket per session when working the map.
- **Порядок frontier (рекомендуемый):** T7 → T8 ∥ T9 → T10 / T11 / T12 → T13

## Decisions so far

- [T4 — Task: Project scaffolding](tickets/T4-project-scaffolding.md) — ✅ src-layout, vault CLI, monolith skill MVP, pyproject+ruff+pytest green.

- [T1 — Research: Vault architecture](tickets/T1-vault-architecture.md) — ✅ SQLite+markdown, zero deps, FTS5 standalone, crude frontmatter parser.

- [T2 — Design: Skill-driven orchestration](tickets/T2-skill-vs-pipeline.md) — ✅ hybrid: Python vault only; pipeline lives in skill instructions.

- [T3 — Design: Pipeline simplification](tickets/T3-pipeline-simplification.md) — ✅ 8 phases vs 16; drop loci/triple-draft/tool-lock/dissertation for Freebuff.

- [T5 — Task: E2E first run](tickets/T5-e2e-first-run.md) — ✅ light tier RAG vs FT; 23 sources; FTS sync bugfixes; artifacts under flat `vault/*.md`.

- [T6 — Task: pytest tests](tickets/T6-pytest-tests.md) — ✅ 29 tests store+search; ranked BM25×quality fix.

## Not yet specified

- **Full-tier parallel caps** — batch sizes for analysis/critics после T9/T10 (сколько `read_url` / spawn_agents за волну).
- **Light-tier quality bar** — нужен ли mini-polish / обязательный verify на light.
- **Resume semantics** — partial re-entry mid-phase vs only phase boundaries (зависит от manifest в T8).
- **LLM cite-check** — skeptical binding check поверх structural `verify` (после T12).
- **Semantic search** — voyage/openai embeddings, optional.
- **PDF extraction** — pymupdf для arXiv/NBER/SSRN.

## Out of scope

- **Browser lane** — authenticated Chrome crawling.
- **Dedicated academic API clients** — Semantic Scholar / arXiv / OpenAlex fetchers (academic-*guidance* в skill — in scope via T10; отдельные API-клиенты — нет).
- **OACP-интеграция** — inbox/outbox multi-agent.
- **16-step 1:1 port** — hyperresearch step-for-step clone (закрыто T3).
- **Tool-locking subagents** — Claude Code allowlist; на Freebuff заменяем verify + skill discipline.
