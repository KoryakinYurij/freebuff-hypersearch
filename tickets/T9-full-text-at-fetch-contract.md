# T9 — Design: Full-text-at-fetch contract

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** fixedius (2026-07-29)
> **Status:** ✅ closed
>
> **Blocked by:** —
> **Blocks:** [T10 — Design: Progressive disclosure skill pack](T10-progressive-disclosure-skill-pack.md), [T11 — Design: Claims storage contract](T11-claims-storage-contract.md), [T12 — Design: Ship gate / verify CLI](T12-ship-gate-verify-cli.md) — subject to the accepted MVP transport policy in T15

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
3. **Строгая target-архитектура:** полный текст идёт на диск, не через контекст оркестратора; родителю возвращаются только metadata. Это по-прежнему желательная долгосрочная цель, но напрямую `researcher-web` её не выполняет.
   > **Принятое MVP-исключение (policy B, T15):** researcher-web → Buffy → `vault add --content -` допускается bounded batches: максимум 3 источника на волну и 10 на run. Тело проходит через Buffy, поэтому это не strict context offloading; компромисс выбран пользователем ради сохранения дефицитного AGY.
4. **AGY fallback:** доказанный отдельный runner используется только opt-in для критичных `empty`/`paywall`/`error` источников. Он не является обычным transport path.

5. **`body_status` в frontmatter** — `full` (≥ 500 слов), `partial` (100–499), `empty` (< 100), `paywall`, `error`. Ставится при записи заметки.
6. **Цитировать можно только `full` и `partial`.** `empty` / `paywall` / `error` остаются в vault как след попытки, но в draft не идут и в citation-проверку не попадают.
7. **Фаза 3 (Source Analysis) не делает re-crawl.** Она работает поверх лежащего в vault тела: digest, claims, quality_score. Если тела нет — источник в анализ не берётся.
8. **Light tier может писать draft без фазы 3** — но только если доля заметок со статусом `full` не ниже 60%. Иначе light деградирует до full tier либо run останавливается. Это же закрывает пункт «Light-tier quality bar» из fog в MAP.

### Implied changes (реализация — отдельным тикетом)

- **CLI:** `vault add --content "<текст>"` непригоден для полного текста — десятки килобайт в argv через shell-кавычки рвутся на первом же апострофе. Нужен приём тела из stdin (`--content -`) или `--content-file`.
- **Скилл, фаза 2:** для MVP policy B — bounded waves, parent-mediated запись полного текста через stdin; strict metadata-only offload — target для отдельного fallback boundary, не обязательное условие MVP.
- **Скилл, фаза 3:** явный запрет повторного `read_url` по уже сохранённым источникам.
- **Скилл, gate:** проверка доли `full` перед разрешением light-tier draft.
- **Старые 26 заметок** — по контракту это брак. Перезаливать не нужно, но и цитировать их нельзя; при следующем прогоне корпус собирается заново.
