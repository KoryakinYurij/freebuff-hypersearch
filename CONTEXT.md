# Domain glossary — hypersearch

> **Статус: проект архивирован (2026-08-01).** Глоссарий сохранён как справочник
> для чтения исторических тикетов и кода. Итоговый ресёрч — в `docs/`:
> `RESEARCH-SIMPLER-ALTERNATIVES-2026-08-01.md`, `SKILL-BEST-PRACTICES-2026-08-01.md`,
> черновик упрощённого скилла `SKILL-hypersearch-v2-draft.md`.

Термины исследовательского пайплайна.

| Term | Meaning |
|------|---------|
| **Research Query** | Исходный запрос пользователя — verbatim, неизменяемый |
| **Atomic Item** | Атомарный подвопрос, на который можно ответить независимо |
| **Width Sweep** | Фаза параллельного сбора источников по всем атомарным вопросам |
| **Source** | Один источник (URL или документ), сохранённый в vault |
| **Note** | Markdown-заметка corpus с YAML frontmatter (id, title, url, tags, …) |
| **Claim** | Утверждение, извлечённое из источника (storage contract — T11) |
| **Draft** | Синтезированный черновик отчёта (run artifact) |
| **Critic** | Адверсариальный агент, ищущий пробелы в черновике |
| **Patch** | Хирургическая правка (Edit hunk) — не перегенерация |
| **Vault** | Персистентное хранилище: shared notes + SQLite FTS5 + run workspaces |
| **Vault Tag** | Уникальный id research-run; изолирует артефакты запуска |
| **Run** | Один проход пайплайна: `runs/<vault_tag>/` + manifest (design T8) |
| **Manifest** | Статус фаз run'а для status/resume |
| **Router skill** | Entry `SKILL.md`: tier routing + sequence; без полных procedure body |
| **Phase file** | Progressive-disclosure инструкция одной фазы; грузится перед фазой |
| **Ship gate** | Hard checks перед выдачей отчёта; CLI `verify` (design T12) |
| **HYPERSEARCH_VAULT_DIR** | Env override пути к директории vault |
