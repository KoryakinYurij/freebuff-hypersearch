# T11 — Design: Claims storage contract

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** ❄️ frozen — до первого работающего вертикального среза
>
> **Blocked by:** [T9 — Design: Full-text-at-fetch contract](T9-full-text-at-fetch-contract.md)
> **Blocks:** [T12 — Design: Ship gate / verify CLI](T12-ship-gate-verify-cli.md) (частично — quote/claim checks)

## Question

Где живут claims, чтобы phase 3/4 и search на них опирались без ложного контракта?

Сейчас `add_note` **пишет** YAML-list `claims:`, а `_parse_frontmatter` **скипает** `claims`/`tags` — после `sync` claims не first-class. Phase 3 говорит «добавь claims в frontmatter», phase 4 — «сравни claims».

Варианты:

| Option | Pros | Cons |
|--------|------|------|
| A. Claims в body (`## Claims`) | FTS индексирует, zero YAML complexity | structured query слабее |
| B. Нормальный YAML list + parser | ближе к original frontmatter | crude parser растёт |
| C. SQLite table `claims` | queryable, original-like | больше кода, dual write |
| D. Отдельный `claims.json` per run | просто для contradictions | не compounding across runs |

Решить MVP-выбор (один), правила записи агентом, влияние на `sync`/search, что **не** делать (не PyYAML ради list).

**Критерий done:** chosen option + write/read path + что индексируется.

## Заморозка (2026-07-31)

Тикет заморожен до того, как отработает один полный вертикальный срез (fetch → vault → чтение тела → draft с цитатами). Причина: claims — надстройка над корпусом, которого пока нет; строить под них схему БД раньше, чем доказано, что модель извлекает их стабильно, — дорогая инфраструктура под нестабильную сущность.

Замеры при проверке ревью 2026-07-31, поверх исходной формулировки тикета:

- **Через CLI claims вообще не записать.** `add_note()` принимает параметр `claims`, но `cmd_add` его не передаёт, и флага `--claims` у парсера нет (`cli.py:20-35`, `cli.py:96-107`). То есть проблема не «пишутся, но теряются при `sync`», а «путь записи существует только в Python-API».
- **Пропуск закреплён тестом.** `tests/test_store.py:177` — `test_skips_claims_and_tags_keys`. Поведение `_parse_frontmatter` (`store.py:247`) осознанное, а не упущение; правка T11 обязана менять и тест.

Следствие для вариантов: **A (claims в body `## Claims`)** дешевле остальных ровно потому, что не требует ни новой колонки, ни флага CLI, ни правки теста — FTS проиндексирует их как часть тела. Вариант C (таблица `claims`) стоит рассматривать только после доказанного стабильного извлечения.

Разморозить, когда: срез работает, и на реальном корпусе видно, что claims нужны для поиска противоречий *между* прогонами, а не только внутри одного.

## Resolution

_(open)_
