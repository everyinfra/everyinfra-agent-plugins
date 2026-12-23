---
name: everydata
description: Discover and call EveryData structured-data capabilities across social, commerce, travel, jobs, finance, reviews, and other public platforms. Use when the user needs platform profiles, posts, comments, search results, listings, reviews, or other structured public data.
---

# EveryData

Use the MCP tools `everyinfra_list_capabilities` and `everyinfra_call_api` (or direct REST `POST https://api.everyinfra.com/api/v1/social`, compact catalog `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1`, 1688 platform slug `alibaba1688`; if an API key is missing, see `https://everyinfra.com/auth.md`).

1. Call `everyinfra_list_capabilities` first. Pass `platform` when the platform is already known.
2. Select the exact `platform` and `action` from the returned catalog. Read required parameters,
   optional parameters, `max_limit` and current price. Use availability only when the catalog
   actually returns it; catalog membership alone is not proof that live inventory exists.
3. Put only catalog-declared parameters under `params`. Do not add other fields, and do not guess
   an action name.
4. Call `everyinfra_call_api`. Request the largest useful result within `max_limit` when that avoids
   needless repeated charges.
5. Treat empty, partial and failed results according to the response fields. Report the returned
   `billing` block rather than estimating cost from a stale document.

EveryData returns a normalized and redacted customer contract. Do not promise raw internal output,
internal identifiers, private data, or fields not present in the live capability catalog.

To clean, label or summarize collected records, use EveryAI (`everyinfra_chat`), which is free for
accounts that have topped up. The former data cleanup tools were retired on 2026-10-09.
