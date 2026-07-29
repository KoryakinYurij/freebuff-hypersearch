# T9 — Design: Full-text-at-fetch contract

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** fixedius (2026-07-29)
> **Status:** ✅ closed
>
> **Blocked by:** —
> **Blocks:** [T10 — Design: Progressive disclosure skill pack](T10-progressive-disclosure-skill-pack.md), [T11 — Design: Claims storage contract](T11-claims-storage-contract.md), [T12 — Design: Ship gate / verify CLI](T12-ship-gate-verify-cli.md)

## Question

Когда полный текст источника попадает в vault — и что делает phase 2 vs phase 3?

Сейчас width sweep кладёт **snippet** через `vault add --content "<snippet>"`, а phase 3 делает `read_url` заново на 20–80 URL. Light tier при этом **скипает** analysis → draft пишется по сниппетам → риск галлюцинаций. Оригинал кладёт full text в vault на fetch.

Решить:

1. **Canonical rule:** full body at first successful fetch — да/нет
2. **Кто fetch'ит body?** researcher_web ответ? отдельный `read_url` wave сразу после discovery? basher + curl?
3. **Что остаётся phase 3 (Source Analysis)?** claims / quality / deep digest — без re-crawl
4. **Light tier:** можно ли писать draft без phase 3, если notes уже full-text?
5. **Failure modes:** paywall, empty body, truncated researcher output — как помечать note (`source_type`, flag, skip)?
6. **CLI:** хватает ли `vault add`, или нужен `vault add --from-url` / stdin?

**Критерий done:** контракт «discovery → note body → analysis» в 10–15 строк + implied skill changes (без реализации).

## Resolution

### Замер, с которого всё начинается

Vault после T5: 26 заметок, `word_count` min 7 / медиана 24 / max 33. **Все** под 100 слов. Это не корпус, а список закладок с аннотацией — синтезировать из него нечего, модель достраивает содержание источника по заголовку и URL. Порог приёмки ниже выведен из этого замера, а не из общих соображений.

### Контракт «discovery → note body → analysis»

1. **Body при первом успешном fetch.** Заметка без тела — брак, а не «заготовка». Второго прохода за телом не предусмотрено.
2. **Фетчит `researcher_web`** — он умеет возвращать полный текст. `read_url` остаётся точечным фолбэком для источников, где текст не пришёл.
3. **Полный текст идёт на диск, не через контекст оркестратора.** Сбор ведут субагенты; в контекст Buffy возвращаются только `id`, `title`, `url`, `word_count`, `body_status`. Это не оптимизация, а условие выживания run'а: 23 источника × полный текст = переполнение контекста на фазе 2 и потеря процедур к фазе 5.
   > **Поправка (2026-07-29).** Пункт написан на предположении, что субагент сам пишет в vault. Если у `researcher_web` нет доступа к shell, п.2 и п.3 не сходятся: возвращённое субагентом неизбежно оседает в контексте Buffy. Требование п.3 остаётся в силе, механизм его исполнения вынесен в [T15 — Design: Fetch routing](T15-fetch-routing.md). До закрытия T15 фаза 2 не считается реализованной.
4. **`body_status` в frontmatter** — `full` (≥ 500 слов), `partial` (100–499), `empty` (< 100), `paywall`, `error`. Ставится при записи заметки.
5. **Цитировать можно только `full` и `partial`.** `empty` / `paywall` / `error` остаются в vault как след попытки, но в draft не идут и в citation-проверку не попадают.
6. **Фаза 3 (Source Analysis) не делает re-crawl.** Она работает поверх лежащего в vault тела: digest, claims, quality_score. Если тела нет — источник в анализ не берётся.
7. **Light tier может писать draft без фазы 3** — но только если доля заметок со статусом `full` не ниже 60%. Иначе light деградирует до full tier либо run останавливается. Это же закрывает пункт «Light-tier quality bar» из fog в MAP.

### Implied changes (реализация — отдельным тикетом)

- **CLI:** `vault add --content "<текст>"` непригоден для полного текста — десятки килобайт в argv через shell-кавычки рвутся на первом же апострофе. Нужен приём тела из stdin (`--content -`) или `--content-file`.
- **Скилл, фаза 2:** инструкция «сохрани сниппет» → «сохрани полный текст через stdin, верни в контекст только id + word_count + body_status».
- **Скилл, фаза 3:** явный запрет повторного `read_url` по уже сохранённым источникам.
- **Скилл, gate:** проверка доли `full` перед разрешением light-tier draft.
- **Старые 26 заметок** — по контракту это брак. Перезаливать не нужно, но и цитировать их нельзя; при следующем прогоне корпус собирается заново.
