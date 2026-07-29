# T3 — Design: Pipeline simplification (8 vs 16 phases)

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** fixedius (2026-07-25)
> **Status:** ✅ closed

## Question

Оригинальный Hyperresearch имеет 16-шаговый пайплайн. Многие шаги завязаны на Claude-специфичные фичи (tool-locking через allowlist, Opus-субагенты, Skill tool для оркестрации шагов). Сколько фаз реально нужно для Freebuff?

## Resolution

**Выбрано: 8 фаз вместо 16.**

Убраны/объединены шаги, не имеющие смысла в экосистеме Freebuff:

| Оригинал (16) | hypersearch (8) | Причина |
|---|---|---|
| 1. Decompose | 1. Decompose | — |
| 1.5 Chapter partition | — | Dissertation tier — out of scope |
| 2. Width sweep | 2. Width sweep | — |
| 3. Contradiction graph | 4. Contradiction Detection | Объединён с 7 (Source tensions) |
| 4. Loci analysis | — | Claude-специфичный sub-orchestration паттерн |
| 5. Depth investigation | 3. Source Analysis | Объединён: анализ каждого источника |
| 6. Cross-locus reconcile | — | Без loci нет reconcile |
| 7. Source tensions | 4. Contradiction Detection | Объединён с 3 |
| 8. Corpus critic | — | Интегрирован в Critique (фаза 6) |
| 9. Evidence digest | 3. Source Analysis | Интегрирован: claims + quotes в vault |
| 10. Triple draft | 5. Draft | Один драфт вместо трёх (нет Opus для multi-draft orchestration) |
| 11. Synthesize | 5. Draft | Объединён |
| 12. Critics (4 шт.) | 6. Critique (4 шт.) | — |
| 13. Gap-fetch | 6. Critique | Интегрирован в критику (critic предлагает новые источники) |
| 14. Patcher | 7. Patch | — |
| 14.5 Cite-check | — | Out of scope MVP |
| 15. Polish | 7. Patch | Объединён |
| 16. Readability audit | — | Out of scope MVP |

**Ключевые отличия:**
- Нет tool-locking (Claude Code allowlist) — вместо этого инструкция «patch, never regenerate» в скилле
- Нет Opus-субагентов — один драфт вместо трёх параллельных
- Анализ источников (3) объединяет depth investigation + evidence digest
- Критика (6) объединяет critics + gap-fetch
