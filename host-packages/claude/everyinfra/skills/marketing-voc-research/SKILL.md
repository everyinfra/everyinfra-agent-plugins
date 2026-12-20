---
name: marketing-voc-research
description: Run cross-platform Voice of Customer (VoC) market research and draft a cited marketing campaign brief from real buyer reviews across Trustpilot, G2, App Store, Reddit, and TikTok via EveryInfra. Use for competitor teardowns, messaging gap analysis, and campaign positioning briefs.
---

# Marketing VoC research & campaign brief

Use EveryInfra's remote MCP (`https://api.everyinfra.com/mcp/all`) or structured REST API to turn any competitor brand or product name into an evidence-backed `VoC Campaign Brief` with verbatim buyer quotes.

## Workflow (Market Research to Draft Marketing Brief)

1. **Resolve exact targets first** (when URLs or IDs are not already given):
   - Call `everyinfra_list_capabilities` to confirm current required parameters before running batch requests.
   - Discover target IDs with `g2/search` (`{"keyword": "AcmeCRM"}`) and `app_store/search` (`{"keyword": "AcmeCRM"}`).
2. **Pull live multi-channel Voice of Customer signals in parallel**:
   - **Trustpilot**: `trustpilot/profile` and `trustpilot/reviews` (`{"company": "acmecrm.com"}`) for customer trust, onboarding, and support friction.
   - **G2**: `g2/reviews` and `g2/alternatives` (`{"url": "https://www.g2.com/products/acmecrm/reviews"}`) for B2B feature gaps, switching triggers, and shortlist competitors.
   - **App Store**: `app_store/reviews` (`{"app_id": "123456789"}`) for mobile UX complaints and repeat feature requests (pair with `google_play/reviews` when Android matters).
   - **Reddit**: `reddit/painpoint` (`{"keyword": "AcmeCRM"}`) and `reddit/comments` (`{"url": "https://www.reddit.com/r/marketing/comments/example"}`) for unfiltered buyer objections and switching stories.
   - **TikTok**: `tiktok/search` (`{"keyword": "AcmeCRM review"}`), `tiktok/comments`, and `tiktok/transcript` (`{"url": "https://www.tiktok.com/@creator/video/7400000000000000000"}`) for short-video creator sentiment and viral objections.
3. **Compare customer reality against the competitor's landing page**:
   - Call `everyinfra_search` with `tool: "read"` on the competitor's official product page URL to extract headline promises and core claims.
   - Map every top marketing promise against contradicting or confirming verbatim customer quotes.
4. **Output the `VoC Campaign Brief`**:
   - **Top 5 Buyer Pain Points & Switching Triggers**: each backed by 1–2 verbatim customer quotes, platform name, rating/date, and source link.
   - **Promise vs. Reality Positioning Gaps**: table comparing competitor landing-page claim vs. real customer feedback vs. counter-positioning hook.
   - **Ready-to-Test Campaign Angles**: 3 headline and landing-page copy angles using the exact vocabulary buyers use in reviews.
   - **Keep quotes verbatim and auditable**: never invent reviews, never fabricate quotes, and confirm batch size with the user before paginating deep review histories.
