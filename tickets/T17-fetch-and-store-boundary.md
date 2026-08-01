# T17 — Research: Fetch-and-store boundary

> **Labels:** `wayfinder:research` `afk`
>
> **Assigned to:** —
> **Status:** ✅ closed
>
> **Related:** [T15 — Design: Fetch routing](T15-fetch-routing.md) — capability question surfaced there; T17 could be researched independently
>
> **Outcome:** capability proof для optional fallback; не блокирует MVP

## Question

Как получить читаемый full text и записать его в vault так, чтобы тело не проходило через контекст Buffy?

T15 подтвердил CLI-путь `researcher-web → Buffy → vault add`, но он не решает context offloading. Прямой `researcher-web` не имеет shell-доступа, а nested spawn из агента с shell в текущем эксперименте не был продемонстрирован.

Исследовать только реально доступные в Freebuff механизмы:

1. существует ли агент или инструмент, который одновременно умеет получать читаемый текст и писать в локальный vault;
2. может ли агент с `basher` надёжно запускать `researcher-web` как вложенный агент;
3. если оба пути недоступны — какой отдельный адаптер/runner может связать fetch и `vault add`, не возвращая body Buffy;
4. какие failure modes должны возвращаться вместо тела: `empty`, `paywall`, `error`, `partial`;
5. как ограничить ответ Buffy до `id`, `title`, `url`, `word_count`, `body_status` и короткого summary.

## Acceptance criteria

- Вариант boundary выбран на основании наблюдаемого прогона, а не предположения.
- Есть один успешный тест на публичном источнике, где в vault появляется `full` body (не менее 500 слов или иной заранее зафиксированный объективный full-text порог); в результате записаны `word_count` и размер сохранённого файла.
- Ответ родителю проверяем наблюдаемым артефактом: он содержит только разрешённые поля `id`, `title`, `url`, `word_count`, `body_status` и короткий `summary`, не содержит `body`/полный текст, а его captured response size/content приложены к результату эксперимента.
- Если boundary не удаётся, отдельно зафиксирован failure/fallback (`partial`, `empty`, `paywall` или `error`) и его budget (размер batch/context); такой fallback не считается доказательством T15, а `SKILL.md` не обещает невозможное.
- Определены точные изменения для T15/T9 и следующий implementation ticket; production-код не меняется в рамках этого research-ticket.

## Resolution

### Решение

**Capability proof найден: локальный `agy` (Antigravity CLI) как отдельный fetch-and-store runner.** Это не capability встроенного `researcher-web` и не выбранный основной transport path; это отдельный runtime для optional fallback. После согласования resource policy лимиты AGY сохраняются для других задач, поэтому обычный sweep через него не запускается.

### Наблюдаемый прогон

Дата: 2026-07-31. Источник: публичный RFC 7230 (`https://datatracker.ietf.org/doc/html/rfc7230`). Использован временный vault; проектный `vault/`, tracked-файлы и секреты не затрагивались.

- `agy` отчитался о получении читаемого текста и записи его во временный файл.
- `agy` вызвал существующий CLI: `HYPERSEARCH_VAULT_DIR=<tmp> uv run --directory /home/fixedius/projects/hypersearch hypersearch vault add ... --content -`.
- Независимая проверка родительским shell нашла созданную markdown-заметку и `index.db`.
- Независимая проверка нашла `body_status: full`, `word_count: 29092` во frontmatter и размер markdown-файла `196265` байт; независимый `wc -w` файла дал `29111` слов.
- Captured parent response был одной JSON-строкой размером 367 байт и не содержал тело источника. Точная captured-строка:

  ```json
  {"id":"dd5fce5a7d9c","title":"RFC 7230 T17 probe","url":"https://datatracker.ietf.org/doc/html/rfc7230","word_count":29092,"body_status":"full","summary":"RFC 7230 - Hypertext Transfer Protocol (HTTP/1.1): Message Syntax and Routing Light Dark Auto RFC 7230 Proposed Standard Title Hypertext Transfer Protocol (HTTP/1.1): Message Syntax and Routing Docume..."}
  ```

  Диагностические поля capability-теста не входят в production-контракт; будущий production response зафиксирован в T18 как `id`, `title`, `url`, `word_count`, `body_status`, `summary`.

### Границы вывода

- **Подтверждено:** отдельный `agy`-runner может выполнить `web fetch → file → vault add → metadata-only response`.
- **Не подтверждено:** что Freebuff может запускать `agy` из вложенного `researcher-web`, или что `researcher-web` сам получает shell-доступ.
- Первый запуск был ложным отрицательным результатом из-за неверного формата `--print-timeout 150`; повторный запуск с `150s` завершился с exit code 0 и прошёл независимую проверку.

### Следующий шаг

Создан [T18 — Optional AGY fallback](T18-integrate-agy-fetch-and-store.md). T17 закрывает вопрос «существует ли подходящий исполнитель», но не утверждает, что AGY должен использоваться для обычного sweep или что интеграция уже готова.
