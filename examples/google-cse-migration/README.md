# Google Custom Search JSON API (2027-01-01 Sunset) Drop-In Migration Kit

> **TL;DR**: Migrate off `https://customsearch.googleapis.com/customsearch/v1` (`403 PERMISSION_DENIED` / `410 Gone` after `2027-01-01 00:00 UTC`) to EveryInfra **`POST https://api.everyinfra.com/api/v1/search`** in ~50 lines of stdlib Python or Node.js — or connect our hosted Remote MCP server (`https://api.everyinfra.com/mcp`) directly from Claude Code, Cursor, Codex, or VS Code.
>
> **Pricing & Scope**: Pay-as-you-go USD with **no monthly subscription** and **no 50-domain Vertex AI Search cap** — **`$0.694 / 1K`** for `POST /api/v1/search` (`tool: "web"`, `"media"`, `"deep"` summaries, `"lens"`) and **`$1.39 / 1K`** for deep full-text / Data API `web/search` (`184` platforms / `1,913` Data & SEO/GEO APIs + `17` AI search tools behind one key). **Failed synchronous calls are not charged.**
>
> [API Docs](https://everyinfra.com/en/docs?ref=d1-cse-dropin-0101) · [Transparent USD Pricing](https://everyinfra.com/en/pricing?ref=d1-cse-dropin-0101) · [Remote MCP Setup](https://everyinfra.com/en/mcp-server?ref=d1-cse-dropin-0101) ([`.md`](https://everyinfra.com/en/mcp-server.md)) · [Instant $10 Prepaid Key (No Signup)](https://everyinfra.com/en/prepaid?ref=d1-cse-dropin-0101) · [Console](https://everyinfra.com/app?ref=d1-cse-dropin-0101)

---

## 1. Full Parameter Mapping (`customsearch/v1` -> `POST /api/v1/search`)

EveryInfra enforces strict parameter validation on `/api/v1/search` (**unknown params return `HTTP 422`** instead of silently ignoring filters). Use this mapping when replacing `GET https://customsearch.googleapis.com/customsearch/v1`:

| Google CSE Param | EveryInfra `POST /api/v1/search` Target | Mapping & Behavior |
|---|---|---|
| `q` | `params.q` (`tool: "web"`) | Direct 1:1 query string (`site:`, quotes, boolean operators supported). |
| `cx` / `siteSearch` | `params.site` (`tool: "web"`) | Pass the target domain (e.g. `docs.python.org`) in `site`, or pass multiple domains in `q` using `(site:a.com OR site:b.com)`. **Does not read Google `cx` engine IDs** (see Honest Boundaries below). |
| `num` | `params.num` (`tool: "web"`) | Results per call (CSE capped at `10`; EveryInfra accepts `num` directly). |
| `start` | `params.page` (`tool: "web"`) | Convert 1-indexed CSE offset (`1, 11, 21`) to 1-indexed page: `page = ((start - 1) // num) + 1`. |
| `gl` | `params.location` (`tool: "web"`) | Country-level targeting: two-letter country code (`us`, `jp`, `de`) or country name. |
| `lr` | *(No direct param — see Boundary #2)* | Do **not** pass `lr` (rejected with `422`). Combine country `location` + native-language terms in `q`, or post-filter snippets client-side. |
| `dateRestrict` | `params.after` (+ optional `before`) | Convert `d7` / `w2` / `m1` / `y1` into ISO `YYYY-MM-DD` in `params.after` (handled automatically by the adapters below). |
| `searchType=image` | `tool: "media"` (`kind: "image"`) **or** `tool: "lens"` / `yandex/image_search` | **Keyword image search**: `{"tool": "media", "params": {"q": q, "kind": "image", "num": num}}` (`$0.694/1K`). **Reverse image search (image URL -> matching pages)**: `tool: "lens"` (`$0.694/1K`) or Data API `yandex/image_search` (`$1.11/1K`, requires `image_url`). |

### Honest Trade-Offs & Boundaries (Read Before Cutting Over)

1. **Not a byte-for-byte `/customsearch/v1` proxy**: EveryInfra uses `POST /api/v1/search` with JSON payloads rather than Google's `GET /customsearch/v1?key=...&cx=...` URL contract. Drop [`cse_adapter.py`](./cse_adapter.py) or [`cse_adapter.mjs`](./cse_adapter.mjs) in front of your existing caller to keep `{items: [{title, link, snippet, displayLink}]}` unchanged.
2. **No `cx` engine ID lookup & no `lr` param**: Google Programmable Search Engine `cx` configurations live inside Google Cloud; extract your domain list into `site` (or `site:` clauses in `q`). For `lr` language filters, pair country `location` with native query phrasing rather than sending `lr` (which returns `422`).
3. **`searchType=image` vs Reverse Image Search**: Use `tool: "media"` with `kind: "image"` (`$0.694/1K`) when searching images by text keyword. Data API `yandex/image_search` (`$1.11/1K`) requires an `image_url` input and is strictly for reverse image search / visual source matching, not text-to-image search.

---

## 2. Pricing Comparison by Exact Endpoint

| Use Case | EveryInfra Endpoint | Unit Price (USD) | Billing Policy |
|---|---|---|---|
| Standard web search (`q`, `site`, `location`, `after`, `page`, `num`) | `POST /api/v1/search` (`tool: "web"`) | **`$0.694 / 1K`** (`$0.000694/call`) | Pay-as-you-go USD; **failed synchronous calls are not charged** |
| Deep search summaries / Deep full-text & Data API search | `POST /api/v1/search` (`tool: "deep"`) / Data API `web/search` | **`$0.694 / 1K`** (Std `deep`) · **`$1.39 / 1K`** (Deep / Data `web/search`) | Pay-as-you-go USD; per-key spend caps & RPM limits |
| Keyword image search (`searchType=image` replacement) | `POST /api/v1/search` (`tool: "media"`, `kind: "image"`) | **`$0.694 / 1K`** | Pay-as-you-go USD; **failed synchronous calls are not charged** |
| Reverse image search (requires `image_url`) | `POST /api/v1/search` (`tool: "lens"`) / `POST /api/v1/social` (`yandex/image_search`) | **`$0.694 / 1K`** (`lens`) · **`$1.11 / 1K`** (`yandex/image_search`) | Pay-as-you-go USD; **failed synchronous calls are not charged** |

---

## 3. Ready-to-Run Adapters & Shutdown Detector (Zero Dependencies)

### A. Python Drop-In Adapter (`cse_adapter.py`)

```bash
# Offline dry-run (no API key required — prints exact translated payload & CSE-shaped output)
python3 examples/google-cse-migration/cse_adapter.py --dry-run

# Live run
export EVERYINFRA_API_KEY="ei_..."
python3 examples/google-cse-migration/cse_adapter.py --q "customsearch v1 migration" --site github.com --gl us --date-restrict m1 --num 10
```

### B. Node.js Drop-In Adapter (`cse_adapter.mjs`)

```bash
# Offline dry-run (Node 18+ stdlib fetch, zero npm dependencies)
node examples/google-cse-migration/cse_adapter.mjs --dry-run

# Live run
export EVERYINFRA_API_KEY="ei_..."
node examples/google-cse-migration/cse_adapter.mjs --q "customsearch v1 migration" --site github.com --gl us --date-restrict m1 --num 10
```

### C. Detect `403 PERMISSION_DENIED` / `410 Gone` Shutdown (`check_cse_shutdown.py`)

```bash
# Offline simulation of 403 / 410 / 200 classification
python3 examples/google-cse-migration/check_cse_shutdown.py --dry-run

# Probe your live Google CSE credentials (returns exit code 2 when shutdown 403/410 is detected)
python3 examples/google-cse-migration/check_cse_shutdown.py --api-key "$GOOGLE_CSE_KEY" --cx "$GOOGLE_CSE_CX"
```

---

## 4. Using a Remote MCP Server Instead (Claude Code / Cursor / Codex / VS Code)

If you called Google CSE inside an AI agent loop, skip custom HTTP wrappers and connect EveryInfra's hosted Remote MCP server (`https://api.everyinfra.com/mcp`, `10` unified tools covering all `184` platforms / `1,913` APIs + `17` AI search tools):

```bash
# Claude Code (one command)
claude mcp add --transport http everyinfra https://api.everyinfra.com/mcp \
  --header "Authorization: Bearer $EVERYINFRA_API_KEY"
```

```json
{
  "mcpServers": {
    "everyinfra": {
      "url": "https://api.everyinfra.com/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_EVERYINFRA_API_KEY"
      }
    }
  }
}
```

- Full MCP docs: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-cse-dropin-0101) (Markdown mirror: [everyinfra.com/en/mcp-server.md](https://everyinfra.com/en/mcp-server.md))
- Need a workflow template for n8n (`@0.2.12`) or Make.com? See [`n8n-google-cse-2027-replacement-serpapi-fallback.json`](https://github.com/everyinfra/n8n-nodes-everyinfra/blob/main/templates/n8n-google-cse-2027-replacement-serpapi-fallback.json) and [`make-google-cse-2027-replacement-serpapi-fallback.blueprint.json`](https://github.com/everyinfra/n8n-nodes-everyinfra/blob/main/templates/make-google-cse-2027-replacement-serpapi-fallback.blueprint.json).
