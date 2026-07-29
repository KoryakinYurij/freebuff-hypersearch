# T9 — Design: Full-text-at-fetch contract

> **Labels:** `wayfinder:design` `afk`
>
> **Assigned to:** —
> **Status:** 📋 open
>
> **Blocked by:** —
> **Blocks:** [T10 — Design: Progressive disclosure skill pack](T10-progressive-disclosure-skill-pack.md), [T11 — Design: Claims storage contract](T11-claims-storage-contract.md), [T12 — Design: Ship gate / verify CLI](T12-ship-gate-verify-cli.md)

## Question

Когда полный текст источника попадает в vault — и что делает phase 2 vs phase 3?

Сейчас width sweep кладёт **snippet** через `vault add --content "<snippet>"`, а phase 3 делает `read_url` заново на 20–80 URL. Light tier при этом **скипает** analysis → draft пишется по сниппетам → риск галлюцинаций. Оригинал кладёт full text в vault на fetch.

Решить:

1. **Canonical rule:** full body at first successful fetch — да/нет
2. **Кто fetch'ит body?** researcher_web ответ? отдельный `read_url` wave сразу после discovery? basher + curl?
3. **Что остаётся phase 3 (Source Analysis)?** claims / quality / deep digest — без re-crawl
4. **Light tier:** можно ли писать draft без phase 3, если notes уже full-text?
5. **Failure modes:** paywall, empty body, truncated researcher output — как помечать note (`source_type`, flag, skip)?
6. **CLI:** хватает ли `vault add`, или нужен `vault add --from-url` / stdin?

**Критерий done:** контракт «discovery → note body → analysis» в 10–15 строк + implied skill changes (без реализации).

## Resolution

_(open)_
