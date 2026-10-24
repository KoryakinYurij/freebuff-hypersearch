# Есть ли способ проще? — Deep research по проверенным источникам

**Дата:** 2026-08-01
**Тип документа:** research — проверка гипотезы «тот же результат можно получить заметно проще»
**Статус:** предложение к решению, код не менялся

---

## TL;DR (вердикт)

**Да, способ проще есть, и он радикально проще.**

Индустрия (включая саму Anthropic и открытые репозитории-эталоны) сошлась на паттерне
«**plan → bounded sweep → синтез с цитатами**» — это один файл `SKILL.md` на ~100–150 строк,
**без единой строчки кода**. Всё, что в текущем hypersearch поверх этого паттерна
(vault SQLite+FTS5, CLI, run-manifest, 8 фаз с 4 критиками, 84 теста), — это
**инфраструктура под корпус, которого ещё нет**. Ваша же `archive/MAP.md` это признаёт:

> «T11 и расширенная часть T12 заморожены до среза (2026-07-31) — надстройки над корпусом, которого пока нет»

Ключевые факты проверки:

1. **Freebuff из коробки уже умеет ~70% «width sweep»**: встроенный субагент `researcher-web`
   (Gemini Flash Lite, `web_search` + `read_url`) работает итеративно и **обязан** прочитать
   ≥3 страницы (≥5 для сравнительных вопросов) до ответа — это подтверждено открытым кодом
   Codebuff/Freebuff. Он бесплатный и запускается из чата. Не хватает только: плана с
   подвопросами, персистентности источников и длинного отчёта с цитатами — а это **скилл
   на 100 строк**, а не 19 тикетов.
2. **Бесплатных «готовых» deep-research-агентов не существует**: dzhng/deep-research,
   gpt-researcher, STORM, open_deep_research требуют API-ключи на LLM и поиск; hyperresearch
   требует платный Claude Code. Freebuff — единственный бесплатный хостинг «модели + поиск»,
   поэтому оставаться в Freebuff — правильное решение. Вопрос только в сложности скилла.
3. **Встроенные Deep Research в других чатах бесплатны только отчасти**: Gemini — да
   (несколько раз в месяц), ChatGPT — 0 на free-плане, Perplexity — ~5 Pro Search/день.
   Но это отдельные продукты без вашего vault и без интеграции с локальными файлами.
4. **Регрессионный тест уже есть**: запрос из T5 («RAG vs Fine-tuning») — эталон.
   Любой упрощённый вариант должен прогоняться на нём, иначе «стало лучше» — мнение.

---

## 1. Что построено сейчас (факты из репозитория)

| Слой | Реализация | Объём |
|---|---|---|
| Пайплайн | 8 фаз: decompose → width sweep → analysis → contradictions → draft → critique (4 критика) → patch → vault finalize | `archive/skills/hypersearch/SKILL.md` (~300 строк) |
| Vault | SQLite FTS5 (кеш) + markdown с YAML frontmatter (truth), 0 внешних зависимостей | `src/hypersearch/` ~5 модулей |
| CLI | `vault {add,search,list,show,update,sync,graph-hubs,backlinks}`, `run {init,status,track}` | `cli.py` |
| Тесты | pytest, ruff | 84 теста (T19) |
| Процесс | 19 тикетов wayfinder, T10/T11/T12/T13/T18 открыты или заморожены | `archive/tickets/`, `archive/MAP.md` |

История уже содержала одну волну упрощения: **T3 сократил 16 шагов hyperresearch до 8**
(убрав loci, triple draft, tool-locking, dissertation-уровень). Вопрос сейчас — нужны ли
оставшиеся 8 фаз и Python-vault, или это вторая волна упрощения, которую можно сделать сейчас.

---

## 2. Что Freebuff даёт из коробки (проверено по первоисточникам)

### 2.1 Продукт

- **Freebuff** — бесплатный CLI-агент (модель монетизации — текстовые рекламные вставки между
  ходами агента). Модели включены: DeepSeek v4 Pro, Kimi, GLM, MiniMax; Gemini Flash Lite —
  для файлов и research. Официально: [launch post](https://freebuff.com/blog/freebuff-launch),
  [subagents deep-dive](https://freebuff.com/blog/freebuff-subagents-deep-dive).
- 9 встроенных субагентов, включая **researcher**: «Does web research with citations…
  Returns a **short brief** with linked sources» — то есть краткая сводка, **не** длинный отчёт.

### 2.2 Код субагента researcher-web (первоисточник: `CodebuffAI/codebuff`, открытый)

`agents/researcher/researcher-web.ts` (проверено чтением файла в текущем `main`):

- модель: `GEMINI_3_5_FLASH_LITE_MODEL_ID`;
- инструменты: `web_search` (Serper JSON) + `read_url` (извлечение читаемого текста);
- system prompt: «Search snippets and answer boxes are NOT evidence and are often stale —
  you must read source pages with read_url before answering»;
- instructions: итеративный цикл — 1–2 поиска → параллельные `read_url` → уточняющие поиски →
  ответ с цитатами; **HARD RULE: до ответа минимум 3 успешных `read_url`, для сравнительных
  вопросов — 5+**;
- `outputMode: 'last_message'`, без истории сообщений — дёшево по контексту.

Рядом — `researcher-docs.ts` (`read_docs`), а `spawn_agents` подтверждён в тестах
`agents/__tests__/context-pruner.test.ts`. То есть инструменты, на которые опирается
ваш скилл (`researcher_web`, `researcher_docs`, `spawn_agents`), — реальные имена субагентов Freebuff.

### 2.3 Механизм скиллов

Документация Codebuff (наследуется Freebuff): скиллы живут в `~/.agents/skills/<name>/SKILL.md`,
загружаются автоматически через `skill` tool и доступны как slash-команда `/skill:<name>`
([docs](https://www.codebuff.com/docs/tips/skills)). Ваш текущий symlink
`~/.agents/skills/hypersearch` — корректный механизм, менять не нужно.

**Вывод:** «бесплатный веб-поиск из чата» — уже встроенная функция Freebuff.
Вопрос не в том, как добыть поиск, а в том, какую оркестрацию поверх него писать.

---

## 3. Ландшафт альтернатив (проверено)

### 3.1 Встроенные Deep Research в бесплатных чатах

| Платформа | Free-доступ | Что даёт | Ограничения |
|---|---|---|---|
| Gemini (app) | да, «a few times a month» ([официальный блог Google, март 2025](https://www.searchenginejournal.com/google-opens-gemini-deep-research-to-free-users-with-limits/542022/)) | многостраничный отчёт с цитатами, редактируемый план, экспорт в Docs | не Freebuff; нет локального vault; лимит |
| ChatGPT | **0** на free-плане ([Prismer, 2026](https://prismer.ai/blog/deep-research-queries-per-month-all-tools)) | полный Deep Research | платно |
| Perplexity | ~5 Pro Search/день на free | быстрые сводки | Deep Research — платно |
| Microsoft Copilot | ~5 deep search/день | сводки | поверхностно |
| **Freebuff** | **да, без лимита в рамках сессий** | итеративный исследователь с цитатами | краткая сводка, нет плана/отчёта |

Интересный факт: «бесплатный deep research из чата» уже существует как встроенная фича —
но **вне** Freebuff и **без** персистентности. Это одновременно аргумент «можно вообще ничего
не строить» (если согласны на Gemini) и аргумент «Freebuff — единственное место, где это
бесплатно и рядом с вашими файлами».

### 3.2 Открытые deep-research-агенты (все проверены через GitHub API/README)

| Проект | ★ | Суть | Требует |
|---|---|---|---|
| [dzhng/deep-research](https://github.com/dzhng/deep-research) | ~19.5k | «простейшая реализация», <500 LoC: цикл breadth×depth — сгенерировать запросы → обработать → learnings+directions → углубиться → отчёт | Firecrawl + OpenAI ключи |
| [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) | ~28.8k | автономный исследователь на любых LLM | LLM + search API ключи |
| [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research) | ~12.5k | LangGraph-агент с планом и source-graph | LLM + search ключи |
| [stanford-oval/storm](https://github.com/stanford-oval/storm) | ~30.5k | генерация длинного отчёта с цитатами | LLM + search ключи |
| [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) | ~1.5k | оригинал: 16 шагов, vault, 250+ источников | платный Claude Code |

**Вывод:** свободные лицензии есть у всех, но **«бесплатно без ключей» — ни у кого**.
Значит, вариант «взять готовый агент и запускать его из чата Freebuff» отпадает:
они не умеют работать инструментами Freebuff и требуют собственные ключи.
Единственный бесплатный путь «из чата» — скилл поверх встроенных инструментов Freebuff.
Это подтверждает направление проекта, но не его масштаб.

### 3.3 Скиллы-эталоны: паттерн «web-research skill»

Полный текст эталонного скилла проверен в репозитории [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents)
(`.github/skills/web-research/SKILL.md`). Весь скилл — **3 шага, ~100 строк, ноль кода**:

1. **Plan** — разбить вопрос на 2–5 непересекающихся подтем, сохранить `research_plan.md`;
   рекомендации: fact-finding → 1–2 подтемы, сравнение → по подтеме на элемент (≤3),
   сложное → 3–5 подтем.
2. **Delegate** — спавнить субагентов (до 3 параллельно), каждому: конкретный вопрос,
   бюджет **3–5 поисков**, findings писать **в файл** (`findings_<subtopic>.md`).
3. **Synthesize** — прочитать все файлы, собрать ответ с URL-цитатами, явно перечислить
   пробелы/ограничения; опционально `research_report.md`.

Ровно этот же паттерн повторяется во множестве независимых скиллов
(Claude-экосистема, Codex, OpenCode), что говорит о его зрелости.

Философия Anthropic ([anthropics/skills](https://github.com/anthropics/skills), ~165k★,
[инженерный блог](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)):
скилл — это папка с `SKILL.md`, progressive disclosure, **«keep skills focused»**,
начинать с оценки потребности, а не с инфраструктуры. Официальный репозиторий на текущий
момент (проверено через GitHub API) **не содержит** research-скиллов — research-паттерн
живёт в экосистеме, а не в ядре, и это осознанный минимализм.

---

## 4. Что в hypersearch необходимо, а что преждевременно

### Необходимо (ядро «того же результата»)

1. **Декомпозиция** — атомарные подвопросы + план. Без неё «глубокий» ресёрч вырождается
   в один широкий поиск.
2. **Параллельный bounded sweep** — уже реализовано Freebuff (`researcher-web`), скилл
   только задаёт волны и лимиты.
3. **Синтез в отчёт с цитатами** — финальный артефакт.
4. **(Опционально) один проход самокритики** — «прочитай отчёт как адвокат дьявола,
   найди CRITICAL-пробелы, исправь хирургически».

### Преждевременно для MVP (по фактам репозитория)

| Механизм | Объём усилий | Факт против |
|---|---|---|
| **Vault SQLite+FTS5+markdown+CLI** | ~5 модулей + 84 теста | корпус по лимиту archive/MAP.md — **≤10 заметок на run**; поиск по 10 markdown-файлам = `grep`; FTS5-баг с дефисами (T5, known) уже создаёт трения |
| **Run isolation** (manifest, `_current`, track, HANDOFF-протокол) | T8+T19 | нужен, только если run реально не помещается в сессию; light-tier (4 фазы) влезает; в худшем случае — один HANDOFF.md вручную |
| **4 параллельных критика + patch** | фазы 6–7 | паттерн из Claude-мира (Opus-субагенты, tool-locking); на DeepSeek/Freetier те же правки делает один проход самокритики |
| **Отдельные фазы analysis + contradictions** | фазы 3–4 | естественно встраиваются в draft: каждый раздел — синтез, а «Разногласия» — обычная секция отчёта |
| **Claims storage contract, graph-hubs, backlinks, verify** | T11, T12 | заморожены вами же «до корпуса» |

Самый сильный внутренний аргумент: **вертикальный срез до сих пор не пройден**
(archive/MAP.md: «сначала измеряем реальный context/tool cost» — прим.: карта в архиве), а 80% усилий ушло в хранилище.
То есть риск не в качестве кода — он качественный, — а в **порядке инвестиций**:
хранилище строилось до доказательства пайплайна.

---

## 5. Рекомендация: минимальный скилл (вариант B)

4 фазы, **один файл SKILL.md (~120 строк), ноль Python, ноль зависимостей**.
Кладётся в `~/.agents/skills/hypersearch/` (механизм уже работает), запускается из чата,
бесплатно, использует встроенный `researcher-web`.

```
research/<дата>_<slug>/
├── query.md                # verbatim-запрос
├── plan.md                 # 3–8 атомарных подвопросов
├── sources/<n>-<slug>.md   # заметки источников (title, url, body, quality)
├── draft.md                # черновик с цитатами [^id]
└── final_report.md         # после самокритики
```

1. **Plan** — verbatim в `query.md`; 3–8 подвопросов в `plan.md`.
2. **Sweep** — на каждый подвопрос 2–3 поисковых запроса через `spawn_agents`
   (`researcher-web`), волны по 3, до 10–15 источников на run; полный текст из ответа
   субагента сохраняется в `sources/` (это уже принятый MVP-компромисс из вашего SKILL.md).
3. **Draft** — по разделу на подвопрос, цитаты `[^id]`, секции «Разногласия» и «Пробелы».
4. **Check** — один проход: покрыты ли все подвопросы, нет ли цитат без источника,
   ≥60% источников с полным текстом; хирургические правки → `final_report.md`.

**Gate check** (наследуется из текущего SKILL.md, без изменений): verbatim-запрос сохранён,
все подвопросы освещены, цитаты ведут на существующие заметки, средний quality > 0.5.

**Регрессия:** прогон на эталонном запросе T5 («RAG vs Fine-tuning»), сравнение с
результатом 2026-07-25 (23 источника, draft.md).

Оценка: вариант B даёт **~90% результата при ~5% сложности поддержки**. Единственное,
что он не воспроизводит, — персистентный поиск по корпусу; но до появления корпуса
(50–100+ заметок, повторные run'ы по тем же темам) он не нужен.

---

## 6. Что оставить от текущей архитектуры

- **Markdown как source of truth, SQLite как кеш** — архитектура правильная. Просто рано:
  reintroduce vault (или хотя бы `vault add/search/sync`) триггером, когда корпус реально
  перевалит за ~50–100 заметок или появится второй run по той же теме. Тогда же оживут
  T11/T12 (claims, verify).
- **AGY fallback, PDF extraction, academic API-клиенты** — остаются отложенными (как уже
  записано в `archive/MAP.md` «Out of scope» / «Not yet specified»).
- **Wayfinder-процесс** — можно сохранить, но для варианта B это один тикет:
  «T20 — Design: compress 8-phase skill to 4-phase, drop vault from MVP».

---

## 7. Таблица решений

| Вариант | Бесплатно | Из чата Freebuff | План | Многоисточник. синтез | Цитаты | Персистентность | Resume | Сложность |
|---|---|---|---|---|---|---|---|---|
| **A. Как есть (8 фаз + vault)** | да | да | да | да | да [^id]→vault | SQLite+FTS5 | manifest+HANDOFF | высокая |
| **B. Минимальный скилл (рекоменд.)** | да | да | да | да | да [^id]→sources/ | папка + grep | HANDOFF при нужде | низкая |
| **C. Скилл + vault без SQLite** | да | да | да | да | да | markdown-папка | HANDOFF | средняя |
| **D. Gemini Deep Research (вне Freebuff)** | да (лимит) | нет | да (авто) | да | да | нет (Docs) | нет | нулевая |
| **E. Готовый агент (dzhng, gpt-researcher, STORM…)** | нет (ключи) | нет | да | да | да | разная | разная | средняя |

**Итоговая рекомендация:** вариант **B**, с планом перехода B → A/C по мере роста корпуса
(пункт 6). Гипотеза «тот же результат проще» подтверждена: всё необходимое уже есть либо
в Freebuff (research-субагенты, скилл-механизм), либо в виде 100-строчного паттерна,
который индустрия использует как эталон.

---

## Приложение A. Черновик минимального скилла (вариант B)

> Черновик для обсуждения; правки в `skills/hypersearch/SKILL.md` — через evals (см. `docs/SKILL-hypersearch-v2-draft.md`).

```markdown
---
name: hypersearch
description: Deep research from chat — plan, sweep sources with the built-in
  researcher, synthesize a cited report. Use for deep research, literature
  reviews, comparative analysis, anything needing synthesis across many sources.
---

# hypersearch (minimal, 4 phases)

## When to use
User asks to research / compare / review literature / «что известно о» / deep research.

## Phase 1 — Plan
1. Save the verbatim query to `research/<date>_<slug>/query.md`.
2. Split into 3–8 atomic sub-questions; write `plan.md` (what to search, where, expected sources).

## Phase 2 — Sweep
1. Per sub-question: 2–3 different search phrasings.
2. Spawn `researcher-web` subagents via `spawn_agents`, waves of max 3, max 10–15 sources per run.
   Demand full page text, not snippets (researcher-web already enforces read_url >= 3).
3. Save each source to `sources/<n>-<slug>.md` (title, url, body, body_status, quality_score).
   Dedupe by URL. Empty/paywall/error sources are recorded with their status, not skipped.

## Phase 3 — Draft
Write `draft.md`: one section per sub-question, citations as [^id] pointing to sources/,
plus sections «Disagreements» and «Gaps».

## Phase 4 — Check
1. Read draft as a devil's advocate: coverage, weak claims, missing angles.
2. Fix critically (surgical edits only), then write `final_report.md`.
3. Gate: all sub-questions covered; every [^id] exists; >=60% sources body_status=full;
   no citation points to empty/paywall/error.

## Rules
- Query in query.md is truth — re-read it every phase.
- Patch, never regenerate.
- Reuse: before Phase 2, grep `research/` for prior runs on the same topic.
```

---

## Приложение B. Источники (проверено 2026-08-01)

1. Freebuff launch / subagents / comparisons — https://freebuff.com/blog/freebuff-launch ,
   https://freebuff.com/blog/freebuff-subagents-deep-dive ,
   https://freebuff.com/blog/free-claude-code-cli-coding-agent-alternative-freebuff
2. Код субагентов Codebuff/Freebuff (первоисточник инструментов) —
   https://github.com/CodebuffAI/codebuff (`agents/researcher/researcher-web.ts`,
   `agents/researcher/researcher-docs.ts`, `agents/__tests__/context-pruner.test.ts`)
3. Документация скиллов Codebuff — https://www.codebuff.com/docs/tips/skills
4. Anthropic skills (репозиторий + инженерный блог) —
   https://github.com/anthropics/skills , https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
5. Эталонный web-research skill — https://github.com/langchain-ai/deepagents (`.github/skills/web-research/SKILL.md`)
6. Deep-research-агенты: https://github.com/dzhng/deep-research ,
   https://github.com/assafelovic/gpt-researcher , https://github.com/langchain-ai/open_deep_research ,
   https://github.com/stanford-oval/storm , https://github.com/jordan-gibbs/hyperresearch
7. Бесплатные лимиты Deep Research: https://prismer.ai/blog/deep-research-queries-per-month-all-tools ,
   https://www.searchenginejournal.com/google-opens-gemini-deep-research-to-free-users-with-limits/542022/
8. Внутренние факты (архив): `archive/MAP.md` (лимиты волн, заморозка T11/T12), `archive/tickets/T3-pipeline-simplification.md`,
   `archive/tickets/T5-e2e-first-run.md`, `archive/AUDIT-T8-T16-2026-07-31.md` (70→84 теста, exit-code контракты).
