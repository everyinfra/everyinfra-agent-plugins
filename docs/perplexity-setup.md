# Connect EveryInfra to Perplexity Plugins (Remote MCP & GitHub Plugin)

Use [EveryInfra](https://everyinfra.com/en/mcp-server?ref=d1-pplx-doc-b1) inside **Perplexity** to pull structured real-time public data from **176+ platforms (1,800+ APIs)** — including Instagram, X (Twitter), YouTube, TikTok, TikTok Shop, Xiaohongshu, LinkedIn, Amazon, Reddit, Google Maps, US/UK/EU Product Recalls, and Agoda — plus **17 AI search tools**, all behind one API key.

- **Transparent pay-as-you-go USD pricing**: from `$0.56 / 1K` calls (no opaque multi-credit tier markups, no monthly seat subscription).
- **Clear failure billing**: failed synchronous calls are not charged.
- **Live catalog & docs**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-pplx-doc-b1) · [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-pplx-doc-b1) · `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1`

---

## Option 1 — Custom Remote MCP Connector (Recommended · Zero Wait)

Available on **Perplexity Pro, Max, and Enterprise** plans (web and desktop):

1. Open **Plugins** in the Perplexity sidebar (formerly *Customize → Connectors*).
2. Click **Add custom → Add MCP connector → Remote**.
3. Fill in the connector details:
   - **Name**: `EveryInfra`
   - **MCP Server URL (API Key auth — works immediately)**: `https://api.everyinfra.com/mcp`
   - **Transport**: `Streamable HTTP`
   - **Network access**: `Public`
   - **Authentication**: Choose **API Key** (Bearer token) and paste your `ei_...` key from [everyinfra.com/app](https://everyinfra.com/app?ref=d1-pplx-doc-b1) (or obtain an instant prepaid key without signup at [everyinfra.com/en/prepaid](https://everyinfra.com/en/prepaid?ref=d1-pplx-doc-b1)).
     - *OAuth 2.0 / RFC 9728 note*: If your Perplexity workspace uses RFC 9728 Protected Resource OAuth discovery, use `https://api.everyinfra.com/mcp/all` (`/.well-known/oauth-protected-resource/mcp/all`). If your client probes `/.well-known/oauth-authorization-server` directly on the API host, use **API Key** mode with `https://api.everyinfra.com/mcp` above.
4. Check the acknowledgment box, click **Add**, and toggle **EveryInfra** on inside any Perplexity thread.

---

## Option 2 — Install Directly from GitHub (`plugin.json`)

Perplexity Plugins also supports installing public GitHub plugin packages directly:

- **Repository**: `https://github.com/everyinfra/everyinfra-agent-plugins`
- **Portable manifest**: [`plugins/everyinfra/plugin.json`](../plugins/everyinfra/plugin.json)
- **Live MCP endpoint referenced**: `https://api.everyinfra.com/mcp`

---

## Example Prompts Inside Perplexity

1. **Social profile exact metrics (JSON, not rounded page numbers)**:
   > "Use EveryInfra to fetch exact follower count, post count, and recent engagement metrics for Instagram user `@nike` and YouTube channel `@veritasium`."
2. **Per-platform video transcripts (`$0.56/1K` native captions)**:
   > "Use EveryInfra `youtube/transcript` to pull the transcript of `https://www.youtube.com/watch?v=k8MffCphXJY` and summarize the 5 key technical points."
3. **E-commerce & cross-border research**:
   > "Use EveryInfra to compare top search listings and review pain points for 'magSafe battery pack' on Amazon and TikTok Shop."
4. **Global US/UK/EU Product Recall compliance check**:
   > "Use EveryInfra `product_recalls/search` to list recent 2026 lithium battery recalls across US CPSC, UK OPSS, and EU Safety Gate."
5. **AI Search & GEO citation audit**:
   > "Use EveryInfra `web` and `forum` search tools to audit developer discussions comparing remote MCP servers for structured social data."

---

## Official Listing Status & Enterprise Support

- EveryInfra has submitted for curation in the official Perplexity Plugins directory via `pplx.ai/connector-form-submission` (`connectors@perplexity.ai`).
- Enterprise admins can allow `https://api.everyinfra.com/mcp` under **Organization Settings → Connectors**.
- Security & trust verification: [SealKeeper Silver SEAL](https://sealkeeper.run/agents/everyinfra.com/api-everyinfra-com) · [Official MCP Registry (`com.everyinfra/everyinfra`)](https://registry.modelcontextprotocol.io/v0/servers?search=com.everyinfra/everyinfra).
