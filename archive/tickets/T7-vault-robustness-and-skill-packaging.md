# T7 — Task: Vault robustness and Skill packaging

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** agy (Antigravity CLI, 2026-07-29)
> **Status:** ✅ closed
>
> **Blocked by:** —
> **Blocks:** [T10 — Design: Progressive disclosure skill pack](T10-progressive-disclosure-skill-pack.md) (нужен discoverable path и стабильный vault root)

## Question / Checklist

Сделать vault CLI и скилл реально usable из Freebuff-сессии, стартующей не только из `projects/hypersearch/`.

- [x] **Vault root:** `_vault_root()` учитывает `HYPERSEARCH_VAULT_DIR`, затем walk-up от `cwd` к якорю с `pyproject.toml` / `vault/`, fallback `cwd/vault`
- [x] **CLI invocation contract** зафиксирован в скилле: `uv run --directory <project> hypersearch …` или документированный PATH-install; один канонический способ
- [x] **Agent skill packaging:** `.agents/skills/hypersearch/SKILL.md` (discoverable) — даже если тело пока router-stub, путь discovery должен работать
- [x] **YAML frontmatter:** парсер читает только opening `---`…`---` с начала файла; `---` в body не рвёт frontmatter
- [x] **Тесты:** vault root resolution + frontmatter edge cases в `tests/`

## Resolution

**Vault root — три ступени, первая сработавшая выигрывает:**

1. `HYPERSEARCH_VAULT_DIR` (с `expanduser()`) — возвращается как есть, даже если директории пока нет;
2. walk-up от `cwd` вверх по родителям: существующая `<level>/vault` → она; иначе `<level>/pyproject.toml` → `<level>/vault` (даже несуществующая), обход прекращается;
3. fallback `cwd/vault`.

Якорь по `__file__` **убран сознательно** — он указывал на место установки пакета и ломался при install вне репозитория. Следствие: канонический вызов CLI из п.2 стал обязательным, а не желательным.

**CLI invocation contract — один канонический способ:**

```bash
uv run --directory /home/fixedius/projects/hypersearch hypersearch <команда>
```

Флага `--cwd` у CLI нет. Альтернатива для PATH-install — `HYPERSEARCH_VAULT_DIR`. Зафиксировано разделом «Вызов CLI» в SKILL.md; по тексту скилла вызовы сокращены до `hypersearch <команда>`. Проверено живьём из `/tmp` обоими способами.

**Skill packaging — симлинк, не копия:**

- `skills/hypersearch.md` → `skills/hypersearch/SKILL.md` (через `git mv`, история сохранена);
- добавлен YAML frontmatter (`name`, `description`) — до этого скилл не был обнаружим в принципе;
- `~/.agents/skills/hypersearch` → симлинк на `<project>/skills/hypersearch`, по конвенции остальных скиллов.

Копию в `.agents/` **не** делаем: два источника правды до T13 — гарантированный рассинхрон. Директория (а не плоский файл) выбрана, чтобы T13 добавил `phases/` без второго переезда. Решение обратимо одним `git mv`; вопрос 7 в T10 (где физически живёт pack) считается предрешённым в пользу симлинка, вопрос 8 (deprecate плоский файл) закрыт — плоского файла больше нет.

**Frontmatter — построчный разбор вместо `split('---', 2)`:**

Frontmatter существует, только если первая строка ровно `---` и ниже есть строка ровно `---`. Незакрытый блок → frontmatter нет, `body` = весь текст. Три дефиса внутри значения (`title: "quantum --- error correction"`) больше не рвут разбор. Пропуск ключей `claims`/`tags` **не тронут** — это решение T11.

**Тесты:** `tests/test_vault_root.py` (4) + `tests/test_frontmatter.py` (5). Всего 38 зелёных, ruff чист.
