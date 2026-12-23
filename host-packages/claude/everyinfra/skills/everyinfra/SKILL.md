---
name: everyinfra
description: Route a task to the correct EveryInfra product and use its MCP or REST contract safely. Use when the user mentions EveryInfra generally, wants to combine multiple EveryInfra products, or is unsure whether a task belongs to EveryData, EverySearch, EveryAI, EveryMail, or EveryProxy.
---

# EveryInfra router

Use the remote `everyinfra` MCP server for capability discovery and the four MCP-enabled product
lines. For direct REST (`curl`), always include the `/api` prefix: `POST https://api.everyinfra.com/api/v1/social` (1688 platform slug is `alibaba1688`) and `POST https://api.everyinfra.com/api/v1/search` (17 tools). Compact catalog endpoint: `https://api.everyinfra.com/api/v1/social/catalog?compact=1`. If an API key is missing, read `https://everyinfra.com/auth.md`. Never copy the API key into a
prompt, file, command output, log, URL query string, or response; the MCP server receives it from the plugin's
API key setting.

## Route by outcome

- Structured public platform data: EveryData.
- Current web, semantic, academic, forum, page or site retrieval: EverySearch.
- Text completion, extraction, classification, translation or summarization, including cleaning and
  labeling data collected with EveryData: EveryAI, the AI API.
- Transactional email: EveryMail.
- Traffic-billed proxy credentials: EveryProxy.

Do not infer a tool from an old document. MCP tool discovery and the free REST catalogs are the
runtime truth. If the requested product is unavailable, report that state instead of silently
substituting a different mechanism.

## Common workflow

1. Identify the requested outcome and whether it has external side effects or a charge.
2. Use a free discovery tool or catalog before the first paid call.
3. Validate required parameters, limits, solution shape, availability and current price.
4. Invoke the paid operation only when the user's request authorizes that operation.
5. Read returned `billing`, `quota`, status and error fields when present; never infer success,
   availability, or a charge from HTTP 200 or catalog membership alone. If a tool omits billing,
   report that the charge is not observable from that response.
6. Report the useful result, the actual charge state and any remaining external action separately.

EveryInfra uses one account, API key and wallet across product lines, but product-specific scopes
may still deny a call. A scope error is not a reason to broaden or replace the key automatically.

The former data cleanup tools were retired on 2026-10-09; do not look for them. EveryAI
(`everyinfra_chat`) is free for accounts that have topped up, with per-minute limits that follow
cumulative top-ups; an account that has not topped up receives `ai_topup_required`.
