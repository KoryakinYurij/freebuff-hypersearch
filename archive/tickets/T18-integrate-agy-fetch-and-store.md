# T18 — Task: Optional AGY fallback

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Related:** [T17 — Research: Fetch-and-store boundary](T17-fetch-and-store-boundary.md) ✅; [T15 — Design: Fetch routing](T15-fetch-routing.md) ✅
>
> **Blocks:** — (optional quality/reliability enhancement; not the MVP vertical slice)

## Question

Как использовать доказанный `agy` fetch-and-store boundary только для редких критичных источников, не расходуя лимиты AGY на обычный research sweep?

T17 доказал внешний runtime-путь:

```text
agy: public URL → readable full text → temp file → hypersearch vault add --content -
parent: metadata-only JSON
```

Но resource policy проекта теперь другая: `researcher-web` относительно дешёвый и используется по умолчанию; AGY — дефицитный ресурс для других задач.

## Scope

1. Не включать AGY в обычный width sweep.
2. Определить opt-in trigger: только критичный источник со статусом `empty`, `paywall` или `error`, когда его отсутствие блокирует coverage.
3. Зафиксировать явное решение Buffy/пользователя перед расходом AGY, если это требуется текущим runtime policy.
4. Передавать в runner только безопасные параметры: URL, title, source type, vault path; не передавать секреты и не строить shell-команду из непроверенного title.
5. Возвращать parent context только `id`, `title`, `url`, `word_count`, `body_status`, `summary`.
6. Обработать timeout, unavailable body и неуспешный `vault add` без ложного `full`.

## Acceptance criteria

- Обычный MVP-run не вызывает AGY: это проверяется по captured tool trace или явному run log.
- Один opt-in fallback для критичного публичного источника проходит в изолированный vault; независимая проверка находит `body_status: full` и сохранённый body.
- Captured parent response содержит только разрешённые metadata-поля и не содержит body/full text.
- Есть негативный тест на timeout или unavailable body с корректным `body_status`, без ложного `full`.
- Wrapper не пишет в tracked project vault во время тестов и не раскрывает secrets.
- Основной контракт `SKILL.md` остаётся researcher-web + bounded batches; AGY упоминается только как optional fallback.

## Resolution

_(open)_
