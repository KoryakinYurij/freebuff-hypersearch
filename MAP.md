# hypersearch — Wayfinder Map

> **Label:** `wayfinder:map`

> **Статус: ДИРЕКТОРИЯ ЗАКРЫТА (проект архивирован 2026-08-01).** Разработка
> прекращена, новые тикеты не заводятся. Карта сохранена как история решений.
>
> Итоги работы, вынесенные из проекта (см. `docs/`):
> - `RESEARCH-SIMPLER-ALTERNATIVES-2026-08-01.md` — «тот же результат проще»:
>   минимальный 4-фазный скилл вместо 8 фаз + vault; решение (вариант B) не
>   реализовывалось — проект закрыт до вертикального среза.
> - `SKILL-BEST-PRACTICES-2026-08-01.md` — ремесло Agent Skills: официальные
>   практики (agentskills.io, Anthropic), эмпирика (UC Irvine «skill smells»),
>   RhinoInsight, лернингс из hypersearch.
> - `SKILL-hypersearch-v2-draft.md` — готовый черновик скилла v3 (аудит по 26 smells).
>
> Замороженные тикеты T10/T11/T12/T13/T18 остаются открытыми навсегда — см. историю.

## Destination

Работающий deep-research **harness** для Freebuff (не монолитный research-prompt): discoverable skill с progressive disclosure, run-scoped артефактами, full-text vault corpus и hard ship-gate (`verify`), на базе 8-фазного пайплайна и stdlib SQLite+markdown vault.

## Notes

- **Язык:** Python 3.12 с `uv`, src-layout `src/hypersearch/`
- **Vault:** markdown = truth, SQLite FTS5 = cache; shared `notes/` + isolated `runs/<tag>/` (решение — в открытых design-тикетах)
- **Скилл:** `skills/hypersearch/SKILL.md` в репозитории; `~/.agents/skills/hypersearch` — симлинк на него (T7). Phase files добавит T13
- **Оркестратор:** Buffy (DeepSeek v4 Pro); сбор — `researcher_web` / `researcher_docs`; thinker — Gemini
- **CLI:** `uv run --directory <project> hypersearch …` (канонический, T7) либо `HYPERSEARCH_VAULT_DIR`; ship-gate — `hypersearch verify` (design)
- **Консультации:** wayfinder, prototype, grilling, writing-great-skills
- **Wayfinder mode:** chart decisions first; execution tickets only after their design blockers close. One ticket per session when working the map.
- **Порядок frontier (рекомендуемый):** ~~T7~~ ✅ → ~~T9~~ ✅ → ~~T14~~ ✅ → ~~T15~~ ✅ → ~~T16~~ ✅ → ~~T8~~ ✅ → **вертикальный срез** (researcher-web, максимум 3 источника на волну / 10 на run) → T10 → T13 → T12 → T11. T17 закрыт как capability proof, но AGY выбран только optional fallback; T18 не блокирует MVP и может выполняться после вертикального среза. T11 и расширенная часть T12 заморожены до среза (2026-07-31) — надстройки над корпусом, которого пока нет
- **Правило порядка:** пользователь выбрал policy B: сначала доказать дешёвый transport path (researcher-web → bounded batch → vault) и один сквозной прогон; строгий context offloading через AGY не является обязательным MVP-критерием. Сначала измеряем реальный context/tool cost, затем решаем, нужен ли отдельный adapter.
- **Подтверждено живьём (Buffy, 2026-07-29):** `researcher_web` возвращает читаемый полный текст статьи, а не сниппет. T15 зафиксировал MVP-маршрут через bounded parent-mediated batches; strict offload остаётся optional enhancement
- **Регрессия:** запрос из T5 — эталонный. Любое изменение пайплайна проверяется повторным прогоном на нём, иначе «стало лучше» — мнение

## Decisions so far

- [T4 — Task: Project scaffolding](tickets/T4-project-scaffolding.md) — ✅ src-layout, vault CLI, monolith skill MVP, pyproject+ruff+pytest green.

- [T1 — Research: Vault architecture](tickets/T1-vault-architecture.md) — ✅ SQLite+markdown, zero deps, FTS5 standalone, crude frontmatter parser.

- [T2 — Design: Skill-driven orchestration](tickets/T2-skill-vs-pipeline.md) — ✅ hybrid: Python vault only; pipeline lives in skill instructions.

- [T3 — Design: Pipeline simplification](tickets/T3-pipeline-simplification.md) — ✅ 8 phases vs 16; drop loci/triple-draft/tool-lock/dissertation for Freebuff.

- [T5 — Task: E2E first run](tickets/T5-e2e-first-run.md) — ✅ light tier RAG vs FT; 23 sources; FTS sync bugfixes; artifacts under flat `vault/*.md`.

- [T6 — Task: pytest tests](tickets/T6-pytest-tests.md) — ✅ 29 tests store+search; ranked BM25×quality fix.

- [T7 — Task: Vault robustness and Skill packaging](tickets/T7-vault-robustness-and-skill-packaging.md) — ✅ vault root: env → walk-up → cwd (якорь по `__file__` убран); канонический вызов CLI в скилле; `skills/hypersearch/SKILL.md` + frontmatter + симлинк в `~/.agents/skills/`; построчный парсер frontmatter; 38 тестов.

- [T9 — Design: Full-text-at-fetch contract](tickets/T9-full-text-at-fetch-contract.md) — ✅ body при первом fetch; текст на диск, не через контекст оркестратора; `body_status` (full/partial/empty/paywall/error); фаза 3 без re-crawl; light-tier draft только при ≥60% `full`. Замер: старый корпус — медиана 24 слова на заметку.

- [T14 — Task: Full-text write path](tickets/T14-full-text-write-path.md) — ✅ `vault add --content -` (stdin) + `--body-status`; `body_status` в frontmatter без изменения схемы SQLite; фазы 2/3 и Gate Check переписаны под контракт; 43 теста.

- [T17 — Research: Fetch-and-store boundary](tickets/T17-fetch-and-store-boundary.md) — ✅ `agy` runner независимо доказал `web fetch → full body → vault add → metadata-only response`; принятое решение — AGY только optional fallback, не основной sweep.

- [T16 — Task: Vault read-back and update contract](tickets/T16-vault-readback-contract.md) — ✅ `vault show --body` (тело + `body_status` из markdown); `vault update <id> --quality-score X --body-status Y` (SQLite + frontmatter, no-op без флагов); URL-дедупликация в `vault add` с `--force`; `body_status` доступен через `get_note(include_body=True)`.

- [T8 — Design: Run isolation layout](tickets/T8-run-isolation-layout.md) — ✅ `hypersearch run init "Topic"` → `vault/runs/<YYYY-MM-DD>_<slug>/` + `manifest.json` + `query.md` + `plan.md`; `hypersearch run status` (фаза, артефакты, source_ids); `vault/runs/_current` symlink; защита от повторного `init` с тем же slug; `status` не падает на битых симлинках/JSON.

- [T19 — Task: Run track + session protocol](tickets/T19-run-track-and-session-protocol.md) — ✅ `hypersearch run track --phase <name> [--add-source <id> ...]` обновляет `manifest.phase`/`source_ids` (валидация фаз, дедуп id, exit 2 на ошибки); SKILL.md описывает протокол границ сессий (HANDOFF.md + resume между фазами); 84 теста.

## Not yet specified

- **Full-tier parallel caps** — batch sizes for analysis/critics после T10 (сколько источников / spawn_agents за волну, чтобы субагенты не упирались в лимиты).
- **Resume semantics (mid-phase)** — границы сессий закрыты T19 (HANDOFF.md + resume между фазами); partial re-entry посреди фазы остаётся отложенным.
- **LLM cite-check** — skeptical binding check поверх structural `verify` (после T12).
- **Semantic search** — voyage/openai embeddings, optional.
- **PDF extraction** — pymupdf для arXiv/NBER/SSRN.

## Out of scope

- **Browser lane** — authenticated Chrome crawling.
- **Dedicated academic API clients** — Semantic Scholar / arXiv / OpenAlex fetchers (academic-*guidance* в skill — in scope via T10; отдельные API-клиенты — нет).
- **OACP-интеграция** — inbox/outbox multi-agent.
- **16-step 1:1 port** — hyperresearch step-for-step clone (закрыто T3).
- **Tool-locking subagents** — Claude Code allowlist; на Freebuff заменяем verify + skill discipline.
