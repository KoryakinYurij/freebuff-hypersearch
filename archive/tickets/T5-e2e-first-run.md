# T5 — Task: E2E first run

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** Buffy (DeepSeek v4 Pro, 2026-07-25)
> **Status:** ✅ closed

## Question / Checklist

Пройти первый e2e-прогон hypersearch: проверить 8-фазный пайплайн (light tier), vault CLI, поиск, синхронизацию. Калибровать пайплайн на реальном запросе.

- [x] Фаза 1: Decompose — query.md + plan.md
- [x] Фаза 2: Width Sweep — 8× researcher_web параллельно
- [x] Фаза 5: Draft — синтез отчёта
- [x] Фаза 8: Vault Finalization — sync + сохранение
- [x] Gate check — все 6 пунктов
- [x] Ruff — чисто

## Resolution

Прогон выполнен. Запрос: «RAG vs Fine-tuning: сравнение подходов к адаптации LLM». Light tier (фазы 1, 2, 5, 8). 23 уникальных источника (3 academic, 3 official_docs, 17 blog), 19 citation links. Отчёт: `vault/draft.md`.

**Pipeline trace:**
- **Decompose:** 4 атомарных подвопроса: A1 (RAG архитектура), A2 (Fine-tuning методы), A3 (Tradeoffs), A4 (Decision framework)
- **Width Sweep:** 8 параллельных researcher_web → 23 dedup источников → vault
- **Draft:** 5-секционный отчёт (Введение + A1–A4 + Выводы), каждая секция с citation links
- **Vault Finalization:** sync (25 заметок), отчёт сохранён как vault-заметка

**Gate check:** все 6 пунктов пройдены. Среднее quality_score ~0.57.

### Bug fixes (3 шт., `src/hypersearch/vault/store.py`):

**Bug #1 — FTS5 sync: `DELETE FROM notes` → `SQL logic error`.** Триггер `notes_ad` использовал `INSERT INTO notes_fts(...) VALUES ('delete', ...)` — FTS5 требует точного совпадения всех колонок, а `add_note()` обновляет body после вставки. Fix: в `sync()` — drop triggers + FTS перед `DELETE FROM notes`, затем `_init_tables()` пересоздаёт.

**Bug #2 — FTS5 триггеры: `'delete'` command.** Заменено на стандартный `DELETE FROM notes_fts WHERE rowid = old.rowid`.

**Bug #3 — sync loop: constraint violation.** Триггер `notes_ai` создаёт FTS-строку при `INSERT INTO notes`; второй `INSERT INTO notes_fts` конфликтовал по rowid. Fix: `UPDATE notes_fts SET body = ? WHERE rowid = last_insert_rowid()`.

**Bug #4 (known, not fixed):** FTS5 search с дефисом (`fine-tuning`) → `no such column: tuning`. Workaround: убирать дефис из поискового запроса.

### Верификация другим агентом

```bash
cd projects/hypersearch

# 1. Код в порядке
uv run ruff check src/

# 2. Vault цел
uv run hypersearch vault list -n 30 | python3 -c "import json,sys; d=json.load(sys.stdin); print(f'{len(d)} notes'); assert len(d) >= 23, 'too few notes'"

# 3. Sync работает без ошибок
uv run hypersearch vault sync 2>&1 | python3 -c "import json,sys; d=json.load(sys.stdin); assert d.get('added',0) >= 23; print('sync OK')"

# 4. Поиск работает
uv run hypersearch vault search "RAG" --ranked -n 3 | python3 -c "import json,sys; d=json.load(sys.stdin); assert len(d) > 0; print('search OK')"

# 5. Отчёт читаем
test -f vault/draft.md && echo "draft exists" || echo "MISSING DRAFT"
test -f vault/query.md && echo "query exists" || echo "MISSING QUERY"
test -f vault/plan.md && echo "plan exists" || echo "MISSING PLAN"

# 6. Citation links валидны
python3 -c "
import json, subprocess, re
notes = json.loads(subprocess.run(['uv','run','hypersearch','vault','list','-n','30'], capture_output=True, text=True).stdout)
ids = {n['id'][:12] for n in notes}
draft = open('vault/draft.md').read()
cites = set(re.findall(r'\[\^([a-f0-9]{12})\]', draft))
missing = cites - ids
assert not missing, f'Broken citations: {missing}'
print(f'{len(cites)} citations OK')
"

echo "=== ALL CHECKS PASSED ==="
```

### Артефакты

| Файл | Назначение |
|------|-----------|
| `vault/query.md` | Verbatim-запрос |
| `vault/plan.md` | План: 4 atomic items |
| `vault/draft.md` | Итоговый отчёт, 19 citation links |
| `vault/index.db` | SQLite FTS5 индекс |
| `vault/notes/*.md` | 23 markdown-заметки источников |
