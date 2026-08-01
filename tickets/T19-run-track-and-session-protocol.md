# T19 — Task: Run track + session boundary protocol

> **Labels:** `wayfinder:task`
>
> **Assigned to:** —
> **Status:** ✅ closed
>
> **Blocked by:** [T8 — Design: Run isolation layout](T8-run-isolation-layout.md) ✅
> **Blocks:** вертикальный срез (multi-session resume)

## Question

Как продолжить research-run в новой сессии, не перечитывая контекст предыдущей?

T8 заложил manifest как foundation для resume, но `manifest.phase` навсегда остаётся `"init"`, а `source_ids` никто не заполняет. В CLI есть только `run init|status` — нет способа продвинуть состояние.

Без этого вертикальный срез на 10 полных источников (~200k токенов) не помещается в одну сессию, и каждая новая сессия не знает, где продолжать.

Решить:

1. **CLI `run track`** — обновление `manifest.json` активного run'а:
   - `--phase <name>` — продвинуть фазу (валидация по известному списку)
   - `--add-source <id>` — добавить id источника в `source_ids` (дедупликация, повторяемый флаг)
   - Без флагов — ошибка (exit code 2, как `vault update`)
2. **Протокол границ сессий** в SKILL.md — что делать в конце сессии и что читать в начале новой:
   - В конце: `run track --phase <текущая>` + запись `HANDOFF.md` в run-директорию (что сделано / что дальше / где артефакты)
   - В начале: `run status` + чтение `HANDOFF.md`, продолжение с фазы из manifest
3. **Что НЕ делаем:** полный resume mid-phase (машина состояний фаз) — остаётся отложенным; протокол покрывает только границы сессий

**Критерий done:** `run track` работает и покрыт тестами; SKILL.md описывает протокол границ сессий; `manifest.phase`/`source_ids` реально обновляются.

## Resolution

**Реализовано 2026-08-01.**

1. **`RunManager.track(phase=None, add_sources=None)`** в `runs.py`:
   - Валидация `phase` по `PHASES = ["init", "decompose", "sweep", "analysis", "contradictions", "draft", "critique", "patch", "finalize"]`;
   - `add_sources` дедуплицируется по существующим id в manifest;
   - Без флагов — `ValueError` (CLI → exit code 2);
   - Ошибки состояния run'а (нет активного, битый symlink, битый/отсутствующий manifest) — `ValueError` с понятным сообщением, не traceback;
   - Возвращает обновлённый manifest целиком (для проверки и для следующих фаз).
2. **CLI `hypersearch run track --phase <name> [--add-source <id> ...]`** — диспетчеризация в `cli.py`, `--add-source` с `action="append"` (повторяемый).
3. **SKILL.md:** новый раздел «Границы сессий (multi-session resume)» — обязательный протокол конца/начала сессии; cheatsheet дополнен `run track`.
4. **MAP.md:** T19 в Decisions so far; «Resume semantics» в Not yet specified уточнено — границы сессий закрыты, mid-phase остаётся отложенным.

**Тесты:** +8 (track: phase, add-source, дедуп, без флагов, неизвестная фаза, нет активного run, битый symlink; CLI: exit code). Всего 84, все зелёные.

**Отложено:** partial re-entry mid-phase (возобновление внутри фазы) — по-прежнему не делаем; manifest остаётся source of truth границ сессий, не машина состояний.
