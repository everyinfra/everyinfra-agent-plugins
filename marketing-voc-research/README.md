# `marketing-voc-research` — Open-Source Agent Skill for Cross-Platform VoC Campaign Briefs

Turn any competitor brand or product name into an evidence-backed **`VoC Campaign Brief`** with verbatim customer quotes from **Trustpilot, G2, App Store, Reddit, and TikTok** — compared side-by-side against the competitor's live landing page to expose real messaging gaps.

Built to plug the live cross-platform consumer & B2B review data gap in **ChatGPT for Marketing**, **Claude**, **Cursor**, **Codex**, and **Windsurf** workflows.

- **Get an API Key**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-mktvoc-b1)
- **API Docs & Catalog (156 platforms / 1,595 capabilities)**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-mktvoc-b1)
- **Hosted Remote MCP (OAuth 2.1)**: `https://api.everyinfra.com/mcp/all` ([Setup Guide](https://everyinfra.com/en/mcp-server?ref=d1-mktvoc-b1))
- **Pricing**: Pay-as-you-go in USD from `$0.56 / 1K` calls with per-key USD spend caps and RPM limits.

---

## What It Pulls (100% Live EveryInfra Endpoints)

| Channel | EveryInfra Endpoint (`POST /api/v1/social`) | Signal Captured |
|---|---|---|
| **Trustpilot** | `trustpilot/profile`, `trustpilot/reviews` | Post-purchase friction, billing & support objections |
| **G2** | `g2/search`, `g2/reviews`, `g2/alternatives` | B2B switching triggers, missing features, shortlist rivals |
| **App Store** | `app_store/search`, `app_store/reviews` | Mobile UX regressions, top 1–3 star complaints |
| **Reddit** | `reddit/painpoint`, `reddit/comments` | Unfiltered buyer objections and "alternative to X" threads |
| **TikTok** | `tiktok/search`, `tiktok/comments`, `tiktok/transcript` | Creator sentiment, viral objections, native video captions (`$0.56/1K`) |
| **Landing Page Diff** | `POST /api/v1/search` (`tool: "read"`) | Live competitor headline promises vs. real customer quotes |

---

## Quick Start

### Option 1: Use as an Agent Skill (Claude / Cursor / Codex / ChatGPT / Windsurf)

1. Connect EveryInfra Remote MCP (`https://api.everyinfra.com/mcp/all`) or install this repository's plugin (`plugins/everyinfra/skills/marketing-voc-research/SKILL.md`).
2. Prompt your agent:

```text
Run marketing-voc-research on "AcmeCRM" (domain: acmecrm.com, landing page: https://acmecrm.com).
Pull live Trustpilot, G2, App Store, Reddit painpoint, and TikTok signals via EveryInfra,
compare them against their landing page promises, and draft a VoC Campaign Brief with verbatim quotes.
```

### Option 2: Run the Zero-Dependency Python CLI

Requires Python 3.9+ (standard library only, zero `pip install`):

```bash
# 1. Preview the exact API calls and brief layout without spending USD balance
python3 marketing-voc-research/voc_brief.py \
  --brand "Notion" \
  --domain "notion.so" \
  --landing-url "https://www.notion.com" \
  --dry-run

# 2. Run live with your EveryInfra API key (get one at https://everyinfra.com/app?ref=d1-mktvoc-b1)
export EVERYINFRA_API_KEY="your_api_key_here"
python3 marketing-voc-research/voc_brief.py \
  --brand "Notion" \
  --domain "notion.so" \
  --g2-url "https://www.g2.com/products/notion/reviews" \
  --app-id "1232780281" \
  --landing-url "https://www.notion.com" \
  --out voc-brief-notion.md
```

See [sample-voc-brief.md](./sample-voc-brief.md) for a sample output brief.

---

## Run Unit Tests

```bash
python3 -m unittest discover -s marketing-voc-research -p "test_*.py" -v
```
