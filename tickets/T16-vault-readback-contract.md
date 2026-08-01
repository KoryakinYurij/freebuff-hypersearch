# T16 — Task: Vault read-back and update contract

> **Labels:** `wayfinder:task`
>
> **Assigned to:** —
> **Status:** ✅ closed
>
> **Blocked by:** —
> **Blocks:** [T8 — Design: Run isolation layout](T8-run-isolation-layout.md) (частично — фаза 3 не исполнима без read-back)

## Question

Скилл ссылается на два пути чтения/записи, которых в CLI нет. Найдено при проверке ревью 2026-07-31, подтверждено по коду.

**1. `vault show <id>` не отдаёт тело.**
`VaultStore.get_note()` делает `SELECT * FROM notes`, а в схеме таблицы `notes` (`store.py:50-59`) колонки `body` нет вообще — тело живёт в markdown-файле и в `notes_fts`. `SKILL.md:80` при этом велит фазе 3 брать тело именно через `vault show <id>`. Инструкция не исполнима.

Смягчающее: `show` возвращает `file_path`, и у `search` есть `--include-body`. То есть тело достижимо обходными путями — сломан конкретно заявленный контракт, а не хранилище.

**2. `vault update` не существует.**
`SKILL.md:86` перечисляет его в инструментах фазы 3 («добавить claims и quality_score»). В CLI есть только `add, search, list, show, sync, graph-hubs, backlinks`. Агент либо перепишет markdown руками, либо инструкция останется декларативной.

Решить:

1. `show --body` отдельным флагом или `show` всегда с телом? (флаг — чтобы не раздувать вывод при инспекции метаданных)
2. Источник тела: читать `file_path` или тянуть из `notes_fts`? (файл = source of truth, FTS = кэш — значит файл)
3. Нужен ли `update` вообще, или фаза 3 пишет обогащение в run-артефакт, а не в заметку? Второе развязывает T11.
4. Если `update` нужен — что он может менять (`quality_score`, `body_status`) и что нет (`id`, `url`).
5. Дедупликация по URL: в схеме `notes` нет уникального индекса на `url` — повторный fetch создаст дубль. Решить сейчас или явно отложить.

**Критерий done:** `show --body` работает и покрыт тестом; фазы 3/8 в скилле ссылаются только на существующие команды; решение по `update` и дедупу записано.

## Resolution

**Реализовано 2026-07-31.**

1. **`show --body`** — отдельный флаг, не раздувает вывод. Тело берётся из markdown-файла (`file_path`), не из FTS (файл = source of truth). `get_note(include_body=True)` возвращает и `body`, и `body_status` из frontmatter.
2. **`vault update`** — обновляет `quality_score` (SQLite + frontmatter) и/или `body_status` (только frontmatter, колонки в SQLite нет). Без флагов — ошибка. Не меняет `id`, `url`, тело. Claims пока пишутся в run-артефакт, не в заметку (развязывает T11).
3. **Дедупликация по URL** — `add_note` проверяет URL перед созданием, выбрасывает `ValueError` если уже есть; `--force` позволяет дубль. Уникальный индекс на `url` в SQLite не добавлен (оставлено на уровне приложения).

**Тесты:** 18 новых в `tests/test_update.py` (show --body, update, dedup). Тесты T8 — в `tests/test_runs.py`. Всего 76 (включая edge-case регрессии из аудита T8/T16), все зелёные.

**Скилл:** SKILL.md обновлён — `vault show --body` и `vault update` вместо несуществовавших команд.
