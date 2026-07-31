# CLAUDE_SOTA_AUDIT.md — SOTA Deep Research Audit & Wayfinder Nuances

> **ATTENTION:** `[FOR CLAUDE CODE / BUFFY — MANDATORY READ & CRITIQUE]`
> **Date:** 2026-07-29
> **Author:** Antigravity AI
> **Scope:** Architecture, SOTA alignment, context management, and Wayfinder map critique for `projects/hypersearch`.

---

## 1. Executive Summary

Проект `hypersearch` находится на правильном пути адаптации паттернов `hyperresearch` (от Jordan Gibbs) для экосистемы Freebuff / Antigravity. Однако в процессе проектирования возникла опасность **over-engineering** (переусложнения структуры скиллов и CLI-валидаторов) на фоне **критически важного архитектурного требования SOTA-систем** — правильного роутинга контекста (Context Offloading).

В данном документе изложены ключевые инженерные нюансы, подкрепленные анализом SOTA-систем 2025–2026 годов (Stanford STORM, OpenAI Deep Research, LangGraph Open Deep Research).

---

## 2. SOTA Comparative Matrix (2025–2026)

| Компонент / Проблема | SOTA Подход (Stanford STORM, LangGraph, OpenAI) | Наше текущее состояние в hypersearch | Решение / Вердикт |
| :--- | :--- | :--- | :--- |
| **Context Routing (T15)** | Raw HTML / сырой текст веба **никогда** не сваливается родительскому агенту. Записывается в DB/Store, в контекст отдается только `note_id` + `summary` (3–5 предложений). | В T15 выявлено, что `researcher_web` сваливал спарсенный текст в контекст оркестратора Buffy. | **Критично исправить (SOTA standard).** Субагент выполняет `hypersearch vault add` и возвращает только метаданные + summary. |
| **Run Isolation (T8)** | Каждый запуск имеет изолированный каталог (`research/runs/<vault_tag>/`), при этом база знаний (SQLite + Markdown Vault) общая и накопительная. | `plan.md`, `draft.md` перетирались в корне vault. | **Необходимо внедрить (T8).** Использовать `vault/runs/<YYYY-MM-DD_slug>/`. |
| **Claims Storage (T11)** | Атомарные утверждения (claims) вытягиваются и индексируются в БД в режиме first-class данных для быстрого поиска противоречий. | `add_note` писал YAML `claims:`, но `_parse_frontmatter` игнорировал их при синхронизации. | **Исправить в Python CLI (T11).** Добавить распарсивание и индексацию `claims` в `store.py`. |
| **Skill Layout (T10/T13)** | Избегают овер-фрагментации. Используется единый Router + 1–2 файла референсов (вместо 8 мелких файлов). | Планировался разбор на 8 файлов подфаз. | **КРИТИКА: Отклонить раздувание.** Оставить `SKILL.md` (роутер) + `references/pipeline.md` (промпты фаз и критики). |
| **Verification Gate (T12)** | Минимальный CLI-контроль структуры (наличие файлов, целостность ссылок); семантика проверяется LLM. | Описаны попытки внедрения жесткого 50-пунктового валидатора в CLI. | **КРИТИКА: Упростить.** Реализовать легкий `hypersearch verify --run-id <id>`. |

---

## 3. Подробная критика открытых тикетов (Wayfinder Frontier)

### 🔴 T15 — Fetch routing (ВЫСОКИЙ ПРИОРИТЕТ)
* **Проблема:** Субагент `researcher_web` возвращал родительскому агенту спарсенный контент, высылая десятки килобайт текста прямо в контекстное окно. Это противоречит главному правилу `context-mode` (MANDATORY routing rule) и ведет к Context Rot.
* **Инструкция для Claude Code:** Субагент `researcher_web` должен выполнять запись в Вольт самостоятельно через CLI (`hypersearch vault add --file ...`), а в чат родителя возвращать исключительно сжатую JSON/YAML-структуру:
  ```yaml
  note_id: "20260729-123456"
  title: "..."
  url: "..."
  summary: "3-5 ключевых предложений"
  ```

### 🔴 T8 — Run isolation layout (СРЕДНИЙ ПРИОРИТЕТ)
* **Инструкция для Claude Code:** Реализовать в Python CLI команду `hypersearch run init "<topic_name>"`. Данная команда автоматически создаст директорию `vault/runs/<date>_<slug>/` и пропишет манифест запуска.

### 🟡 T11 — Claims storage contract (СРЕДНИЙ ПРИОРИТЕТ)
* **Инструкция для Claude Code:** Внести изменения в `src/hypersearch/vault/store.py` и `search.py`. Добавить парсинг YAML-массива `claims` из frontmatter заметки и прокидывание их в таблицу FTS5 SQLite.

### ⛔ T10 & T13 — Skill restructuring (КРИТИКА ОВЕР-ИНЖИНИРИНГА)
* **Критика:** Идея разбить скилл на 8 отдельных файлов на диске приведёт к потере связности и лишним вызовам инструментов чтений файлов при каждом прогоне.
* **Инструкция для Claude Code:** Отклонить разбиение на 8 файлов. Использовать структуру Progressive Disclosure из 2 файлов:
  1. `SKILL.md` (до 150 строк) — точки входа, выбор фаз, вызовы CLI.
  2. `references/pipeline.md` — исчерпывающие промпты для фаз синтеза, анализа противоречий и критериев 4 критиков.

---

## 4. Чек-лист готовности к передаче (Hand-off Checklist)

- [ ] **[Python CLI]** Реализована поддержка `claims` в `store.py` (T11).
- [ ] **[Python CLI]** Реализована структура `hypersearch run init` для изоляции ранов (T8).
- [ ] **[Sub-agent Contract]** Обновлен контракт `researcher_web` для прямых записей в Вольт минуя контекст (T15).
- [ ] **[Skill Docs]** Компактный `SKILL.md` скомпонован вместе с `references/pipeline.md` (вместо 8 файлов).
- [ ] **[Verification]** Пройден успешный E2E-прогон `uv run pytest` и тестовый исследовательский запуск.

---

## 5. Master Implementation Plan & Self-Critique

### 5.1 Self-Critique (Самокритический анализ и устранённые пробелы)

В первоначальном варианте плана были выявлены и устранены следующие технические нюансы:

1. **T11 — Парсинг YAML без внешних зависимостей:**
   - В `store.py` используется свой построчный парсер `_parse_frontmatter` без библиотеки `PyYAML`. 
   - *Упущение в прошлом плане:* Обычный `split(":")` ломает списки `claims: ["...", "..."]` и `claims:\n  - ...`.
   - *Решение:* Написать чистый встроенный парсер для двух вариантов записи YAML-массивов (`["a", "b"]` и построчные `- item`) в `_parse_frontmatter`.
   - *Схема БД:* Колонку `claims` хранить в JSON-формате в таблице `notes` и индексировать в `notes_fts` (или отдельной таблице `claims_fts`). Добавить ключ `--claims` в `hypersearch search`.

2. **T8 — Структура каталогов изолированных ранов:**
   - *Детализация:* Файлы этапов исследования (`plan.md`, `draft.md`, `critique.md`, `final.md`) и `manifest.yaml` хранятся строго в `vault/runs/<YYYY-MM-DD_slug>/`.
   - Заметки источников хранятся в общей директории `vault/notes/` и глобальном SQLite вольте для обеспечения накопления знаний между запусками.

3. **T15 — Жесткий формат ответа субагента для Context Offloading:**
   - Субагент сохранения записывает текст напрямую в Вольт через `hypersearch vault add --content -` (или `--file`).
   - Формат ответа субагента для родителя (оркестратора) должен быть строго ограничен YAML/JSON структурой до 10 строк: `note_id`, `title`, `url`, `body_status`, `word_count`, `summary` (не более 5 предложений).

4. **T12 — Числовые критерии команды `hypersearch verify`:**
   - CLI-команда `hypersearch verify --run-dir <dir>` выполняет следующую проверку:
     - Проверка существования `manifest.yaml`.
     - Наличие непустых `plan.md`, `draft.md`, `final.md`.
     - Вычисление процента источников со статусом `body_status: full` (должно быть ≥ 60%).
     - Возвращает `exit status 0` при успешной верификации и `1` при ошибках.

5. **T10 / T13 — Progressive Disclosure Скилла:**
   - Отклонена овер-инжиниринговая структура из 8 файлов.
   - Скилл объединяется в 2 файла: `skills/hypersearch/SKILL.md` (роутер до 150 строк) и `skills/hypersearch/references/pipeline.md` (подробные промпты фаз, критерии 4 критиков, гайд по академическим источникам).

---

## 6. Пошаговые задачи реализации (Execution Steps)

1. **[T15] Fetch Routing Contract:**
   - Закрыть [tickets/T15-fetch-routing.md](file:///home/fixedius/projects/hypersearch/tickets/T15-fetch-routing.md) с решением (Вариант С / Direct vault write via CLI by subagents).
   - Зафиксировать лаконичный формат возврата в скилле.

2. **[T8] Изоляция ранов (`vault/runs/<date>_<slug>/`):**
   - Создать `src/hypersearch/vault/runs.py`.
   - Добавить CLI-команды `hypersearch run init "<topic>"` и `hypersearch run status`.
   - Написать модульные тесты `tests/test_runs.py`.

3. **[T11] Индексация Claims:**
   - Обновить `_parse_frontmatter` в `src/hypersearch/vault/store.py` для чистого парсинга массивов `claims`.
   - Обновить SQLite схему, добавление колонки `claims` и индексацию в FTS.
   - Добавить флаг `--claims` в CLI поиска `src/hypersearch/vault/search.py`.
   - Написать тесты `tests/test_claims.py`.

4. **[T12] Команда верификации рана:**
   - Создать `src/hypersearch/vault/verify.py` с логикой проверки манифеста, файлов фаз и метрики `body_status >= 60% full`.
   - Добавить CLI-команду `hypersearch verify --run-dir <path>`.
   - Написать тесты `tests/test_verify.py`.

5. **[T10/T13] Progressive Disclosure Skill Pack:**
   - Обновить `skills/hypersearch/SKILL.md` и перенести подробные промпты в `skills/hypersearch/references/pipeline.md`.
   - Обновить симлинк `~/.agents/skills/hypersearch`.

6. **Финализация и приемка:**
   - Прогнать `uv run pytest`.
   - Закомитить изменения и обновить `MAP.md`.

---
*Документ составлен и дополнен Antigravity AI.*

