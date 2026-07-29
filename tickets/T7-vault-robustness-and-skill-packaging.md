# T7 — Task: Vault robustness and Skill packaging

> **Labels:** `wayfinder:task` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Blocked by:** —
> **Blocks:** [T10 — Design: Progressive disclosure skill pack](T10-progressive-disclosure-skill-pack.md) (нужен discoverable path и стабильный vault root)

## Question / Checklist

Сделать vault CLI и скилл реально usable из Freebuff-сессии, стартующей не только из `projects/hypersearch/`.

- [ ] **Vault root:** `_vault_root()` учитывает `HYPERSEARCH_VAULT_DIR`, затем walk-up от `cwd` к якорю с `pyproject.toml` / `vault/`, fallback `cwd/vault`
- [ ] **CLI invocation contract** зафиксирован в скилле: `uv run --directory <project> hypersearch …` или документированный PATH-install; один канонический способ
- [ ] **Agent skill packaging:** `.agents/skills/hypersearch/SKILL.md` (discoverable) — даже если тело пока router-stub, путь discovery должен работать
- [ ] **YAML frontmatter:** парсер читает только opening `---`…`---` с начала файла; `---` в body не рвёт frontmatter
- [ ] **Тесты:** vault root resolution + frontmatter edge cases в `tests/`

## Resolution

_(open)_
