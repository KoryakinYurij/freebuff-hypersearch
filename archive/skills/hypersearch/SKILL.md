---
name: hypersearch
description: Deep research pipeline for Freebuff — decompose a research query into atomic questions, sweep sources in parallel, analyse, draft, critique, patch, and persist every source into a SQLite+markdown vault. Use for deep research, literature reviews, comparative analysis, and any request needing synthesis across many sources.
---

# hypersearch — Deep Research Skill for Freebuff

Адаптированный аналог [Hyperresearch](https://github.com/jordan-gibbs/hyperresearch) под экосистему Freebuff.

## Когда использовать

Пользователь просит глубокое исследование темы, сравнительный анализ, обзор литературы, или любой запрос, требующий сбора и синтеза множества источников.

**Триггеры:** «исследуй», «сделай deep research», «собери источники по», «напиши обзор», «что известно о», «сравни подходы к».

## Вызов CLI

Все команды vault в этом скилле выполняются так, из любой рабочей директории:

```bash
uv run --directory /home/fixedius/projects/hypersearch hypersearch <команда>
```

Флага `--cwd` у CLI нет. Альтернатива, если бинарь установлен в PATH: задай путь к хранилищу через переменную окружения `HYPERSEARCH_VAULT_DIR=/home/fixedius/projects/hypersearch/vault`.

Ниже по тексту эта преамбула сокращена до `hypersearch <команда>` — подставляй полную форму при запуске.

## Принципы

1. **Verbatim-запрос как истина.** Исходный запрос пользователя сохраняется в `query.md` и перечитывается каждым шагом. Никаких вольных интерпретаций.
2. **Patch, never regenerate.** После создания черновика — только хирургические правки. Никакой перегенерации отчёта.
3. **Ничего не выбрасывается.** Каждый источник попадает в vault. Следующая сессия ищет в vault до того, как фетчить новое.

## Pipeline (8 фаз)

### Фаза 1: Decompose

**Цель:** Разбить запрос на атомарные подвопросы.

**Действия:**
1. Сохранить verbatim-запрос пользователя в `query.md`
2. Проанализировать запрос: выделить ключевые сущности, аспекты, допущения
3. Разбить на 3–8 атомарных подвопросов
4. Для каждого подвопроса указать: что искать, где искать (web/docs/academic), ожидаемый тип источников
5. Записать план в `plan.md`

**Инструменты:** `write_file`, `thinker_with_files_gemini` (для сложной декомпозиции)

**Результат:** `query.md` + `plan.md` со списком atomic items

---

### Фаза 2: Width Sweep (параллельный сбор)

**Цель:** Собрать как можно больше релевантных источников по всем подвопросам.

**Действия:**
1. Для КАЖДОГО atomic item сформировать 2–3 поисковых запроса (разные формулировки, разные углы).
2. Работать bounded waves: для первого MVP запускать не более **3 `researcher_web`/`researcher_docs` источников на волну** и не более **10 источников на run**. Не запускать следующую волну, пока текущая не сохранена и проверена.
3. В задании каждому субагенту требовать **полный текст страницы**, а не сниппет. Полный текст неизбежно проходит через контекст Buffy — это принятый MVP-компромисс, а не context-offloading.
4. После возврата каждого источника Buffy сразу пишет body через stdin, не через аргумент:
   ```bash
   hypersearch vault add "<title>" --content - --url "<url>" --source-type <type> < /tmp/hs_fetch.txt
   ```
   Передавать текст статьи внутри `--content "..."` запрещено: он рвётся на первой же кавычке. После записи проверить `id`, `word_count`, `body_status`.
5. Если полный текст не пришёл — сохранять заметку с явным статусом: `--body-status paywall`, `--body-status error` или `--body-status empty`. Источник остаётся в vault как след попытки.
6. AGY **не использовать для обычного sweep**. Разрешён только как opt-in fallback для критичного источника со статусом `empty`, `paywall` или `error`, если пользовательская resource policy допускает расход AGY. Результат AGY также должен записываться через stdin и возвращать только metadata.
7. Дедуплицировать источники по URL.

**Инструменты:** `spawn_agents` (bounded waves: максимум 3 источника), `write_file`, `basher`; `agy` — только opt-in fallback для критичного источника

**Результат:** до 10 vault-заметок в MVP-run; расширять лимит только после вертикального среза и измерения context/tool cost

---

### Фаза 3: Source Analysis (анализ источников)

**Цель:** Глубоко прочитать и переварить каждый источник.

**Действия:**
1. **Повторный `read_url` по источникам, уже лежащим в vault с телом, запрещён.** Тело берётся из vault: `hypersearch vault show <id> --body`. Фаза 2 уже заплатила за фетч.
2. `read_url` допустим только для заметок со статусом `empty` или `error` — одна попытка добора, после неё статус фиксируется окончательно
3. Для каждого источника со статусом `full` или `partial`: извлечь ключевые утверждения (claims), аргументы, цитаты, контекст; оценить качество (authority, recency, bias)
4. Обновить vault-заметки через `hypersearch vault update <id> --quality-score X --body-status Y`; claims пока писать в run-артефакт (развязывает T11)
5. Для длинных источников (>5000 слов) — спавнить `thinker_with_files_gemini` для глубокого анализа

**Инструменты:** `read_files`, `write_file`, `basher` (vault show --body / vault update), `read_url` (только для добора `empty`/`error`)

**Результат:** Обогащённые vault-заметки с claims и quality scores

---

### Фаза 4: Contradiction Detection (противоречия)

**Цель:** Найти конфликтующие позиции и разногласия между источниками.

**Действия:**
1. Сравнить claims из разных источников
2. Сгруппировать противоречия по темам
3. Для каждого противоречия: какие источники за, какие против, какие аргументы
4. Записать в `contradictions.md`

**Инструменты:** `thinker_with_files_gemini` (чтение всех claims, поиск конфликтов), `write_file`

**Результат:** `contradictions.md`

---

### Фаза 5: Draft (черновик)

**Цель:** Написать синтезированный черновик отчёта.

**Действия:**
1. На основе `plan.md`, vault-заметок и `contradictions.md`:
   - Введение: контекст и рамки исследования
   - Основная часть: по одному разделу на atomic item
   - Противоречия: честное освещение разногласий
   - Выводы: что известно, что нет, рекомендации
2. Каждое утверждение должно ссылаться на vault-заметку (формат: `[^id123]`)
3. Сохранить в `draft.md`

**Инструменты:** `write_file`, `read_files` (читать vault-заметки)

**Результат:** `draft.md` с citation links

---

### Фаза 6: Critique (адверсариальная критика)

**Цель:** Найти пробелы, слабые места и упущенные углы в черновике.

**Действия:**
1. Спавнить **4 критика параллельно** через `spawn_agents`:
   - **Coverage Critic** (thinker_with_files_gemini): какие atomic items не покрыты или покрыты слабо?
   - **Depth Critic** (thinker_with_files_gemini): где анализ поверхностный? Где не хватает глубины?
   - **Bias Critic** (thinker_with_files_gemini): какие углы/перспективы упущены?
   - **Quality Critic** (thinker_with_files_gemini): какие источники ненадёжны? Где цитаты не подтверждают утверждения?
2. Собрать все findings в `critique.md`
3. Приоритизировать: CRITICAL (блокирует отгрузку) vs SUGGESTION

**Инструменты:** `spawn_agents` (4 × thinker_with_files_gemini), `write_file`

**Результат:** `critique.md`

---

### Фаза 7: Patch (хирургические правки)

**Цель:** Исправить CRITICAL-находки из critique, НЕ перегенерируя отчёт.

**Действия:**
1. Прочитать `critique.md`, выделить все CRITICAL
2. Для каждого CRITICAL — применить хирургическую правку через `str_replace`:
   - Добавить упущенный аргумент (1–3 предложения)
   - Заменить ненадёжный источник
   - Уточнить поверхностное утверждение
3. **Запрещено:** переписывать целые секции или регенерировать отчёт
4. Если CRITICAL требует крупной переделки — эскалировать как структурную проблему
5. Сохранить результат в `final_report.md`

**Инструменты:** `str_replace`, `read_files`, `write_file`

**Результат:** `final_report.md`

---

### Фаза 8: Vault Finalization (финализация)

**Цель:** Убедиться, что все источники в vault, синхронизировать индексы.

**Действия:**
1. `hypersearch vault sync` — перестроить SQLite индекс
2. Проверить, что все citation links из `final_report.md` ведут на существующие vault-заметки
3. Удалить дубликаты источников
4. Сохранить `final_report.md` в vault как заметку (для будущих сессий)

**Инструменты:** `basher`

**Результат:** Всё сохранено, vault синхронизирован

---

## Vault CLI (cheatsheet)

```bash
# Добавить источник
hypersearch vault add "Title" --content - --url "https://..." < body.txt
hypersearch vault add "Title" --content - --url "https://..." --force < body.txt  # дубликат

# Поиск
hypersearch vault search "quantum error correction" --ranked
hypersearch vault search "neural networks" --include-body -n 10

# Просмотр
hypersearch vault list -n 30
hypersearch vault show <id>
hypersearch vault show <id> --body  # с телом

# Обновление
hypersearch vault update <id> --quality-score 0.85
hypersearch vault update <id> --body-status full

# Синхронизация
hypersearch vault sync

# Запуски
hypersearch run init "My Research Topic"
hypersearch run status
hypersearch run track --phase sweep                    # продвинуть фазу
hypersearch run track --add-source <id> --add-source <id>  # зафиксировать источники
```

## Границы сессий (multi-session resume)

Полный research-run (10 полных источников ≈ 200k токенов) может не поместиться в одну сессию. Это нормально: состояние живёт на диске (manifest + артефакты), а не в контексте. Сессия может оборваться на любой фазе — следующая сессия продолжает с той же точки.

**В конце сессии (обязательно, перед закрытием):**

1. Продвинуть фазу: `hypersearch run track --phase <текущая фаза>` (например, `sweep` после волн фазы 2).
2. Добавить собранные источники: `hypersearch run track --add-source <id>` — после каждой волны фазы 2, чтобы `manifest.source_ids` отражал корпус.
3. Написать `HANDOFF.md` в run-директорию (`vault/runs/<дата>_<slug>/HANDOFF.md`):
   - Что сделано (фазы, число источников, ключевые id)
   - Где продолжать (следующая фаза + её критерий done)
   - Где артефакты (`query.md`, `plan.md`, `draft.md`, ...)
   - Открытые вопросы / риски / статусы источников

**В начале сессии (обязательно, перед работой):**

1. `hypersearch run status` — есть ли активный run и на какой он фазе.
2. Прочитать `HANDOFF.md` из run-директории, если есть.
3. Продолжить с фазы из manifest — не переделывать сделанное.

**Правила:**
- Фаза из manifest — истина. Если `phase: draft`, но `draft.md` пуст — сначала дописать draft, потом `track --phase critique`.
- `run track` менять только после фактического завершения фазы, не до.
- Артефакты фаз пишутся в run-директорию (`vault/runs/<дата>_<slug>/`), а не в корень vault.
- Дубликаты `--add-source` дедуплицируются автоматически — можно вызывать повторно без опаски.

**Отложено:** продолжение посреди фазы (partial re-entry mid-phase) не реализовано — границы сессий проходят только между фазами.

## Качество источников (quality_score)

| Тип источника | Базовый score |
|---------------|---------------|
| academic (arXiv, DOI) | 0.9 |
| official docs | 0.85 |
| reputable news | 0.7 |
| blog / medium | 0.5 |
| forum / social | 0.3 |
| неизвестный | 0.4 |

Модификаторы: +0.1 за свежесть (< 1 года), −0.2 за явный bias, −0.3 за отсутствие автора.

## Gate Check (перед отгрузкой отчёта)

Перед тем как показать `final_report.md` пользователю, проверь:

- [ ] `query.md` существует и содержит verbatim-запрос
- [ ] Все atomic items из `plan.md` освещены в отчёте
- [ ] Все CRITICAL из `critique.md` обработаны
- [ ] Все citation links ведут на существующие vault-заметки
- [ ] Нет цитат, которых нет в источниках (hallucination check)
- [ ] Качество источников в среднем > 0.5
- [ ] Доля заметок со статусом `body_status: full` не ниже 60% — иначе draft писать не на чем
- [ ] Ни одна цитата не ссылается на заметку со статусом `empty`, `paywall` или `error`

## Профили (tiers)

| Tier | Что запускается | Для каких запросов |
|------|-----------------|-------------------|
| **light** | Фазы 1, 2, 5, 8 | Простые фактические запросы, быстрые обзоры |
| **full** (default) | Все 8 фаз | Глубокий анализ, сравнения, спорные темы |

Определяй tier автоматически по запросу: если запрос требует сравнения точек зрения или глубокого анализа → full. Если простой факт-чекинг → light.

**Ограничение light tier.** Light пропускает фазу 3, поэтому draft пишется прямо по телам заметок из фазы 2. Это допустимо, только если доля заметок со статусом `full` не ниже 60%. Если ниже — либо эскалируй в full tier, либо останови run и сообщи пользователю, что источники не добрались. Писать отчёт по сниппетам запрещено.

## Важно

- **Не блокируй пользователя.** Если фаза занимает > 5 минут — покажи промежуточный результат и спроси, продолжать ли.
- **Vault переиспользуется.** Перед фазой 2 всегда проверяй `hypersearch vault search "<query>"` — возможно, ответ уже есть в vault.
- **Эскалация.** Если натыкаешься на paywall/CAPTCHA — сообщи пользователю, не пытайся обойти.

## Пример сессии (light tier)

```
Пользователь: /hypersearch Что такое retrieval-augmented generation?

Buffy:
1. Decompose: 3 atomic items (определение RAG, архитектура, сравнение с fine-tuning)
2. Width sweep: bounded waves по 3 источника, максимум 10 заметок в MVP-run; AGY только при явном opt-in fallback
3. [light: skip analysis, skip contradictions]
4. Draft: синтез из 25 источников → draft.md с citation links
5. [light: skip critique, skip patch]
6. Vault finalize: sync, проверка ссылок → final_report.md
```
