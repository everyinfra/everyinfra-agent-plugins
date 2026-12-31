# DeepSeek Harness (`dsh`) + EveryInfra Remote MCP (`toolLoading: on-demand`)

> **TL;DR**: Connect **DeepSeek Harness (`dsh v0.3+ / v0.4.0`)** to EveryInfra's hosted Remote MCP server (`https://api.everyinfra.com/mcp`) via `cordis.patch.yml` (`@deepseek-ai/dsh-mcp-client`) or the Desktop **Connectors** UI. Unlock **184 platforms / 1,913 Data & SEO/GEO APIs + 17 AI search tools** behind one Bearer API key with **`toolLoading: on-demand`** so tool schemas never bloat your context window.
>
> **Transparent USD Pricing**: Pay-as-you-go USD from **`$0.56 / 1K`** (`web` search `$0.694 / 1K`, zero monthly subscription, per-key spend caps & RPM limits). **Failed synchronous calls are not charged.**
>
> [Remote MCP Guide](https://everyinfra.com/en/mcp-server?ref=d1-dsh-mcp-0101) ([`.md` for LLMs](https://everyinfra.com/en/mcp-server.md)) · [Interactive 7-Language `cordis.patch.yml` Generator](https://everyinfra.github.io/everyinfra-browser-extension/deepseek-harness-dsh-mcp-config-generator.html) · [API Docs](https://everyinfra.com/en/docs?ref=d1-dsh-mcp-0101) · [USD Pricing](https://everyinfra.com/en/pricing?ref=d1-dsh-mcp-0101) · [Instant $10 Key (No Signup)](https://everyinfra.com/en/prepaid?ref=d1-dsh-mcp-0101) · [Console](https://everyinfra.com/app?ref=d1-dsh-mcp-0101)

---

## Why `toolLoading: on-demand` in DeepSeek Harness

- EveryInfra exposes **10 unified MCP tools** (`~3.5K` est. tokens total) instead of dumping 1,913 endpoint definitions into your prompt.
- Setting **`toolLoading: on-demand`** inside `@deepseek-ai/dsh-mcp-client` defers tool schema loading in `dsh` until the agent actually needs web search, video transcripts, or platform data.
- Tools mount under the `mcp__everyinfra__*` namespace (`everyinfra_search`, `everyinfra_call_api`, `everyinfra_list_capabilities`, `everyinfra_get_account`, etc.).

---

## Setup Option A — Install as a DeepSeek Harness Bundle (`dsh plugin add`) or Patch Layer

This directory ships a valid `dsh.bundle` manifest (`package.json` -> `./cordis.patch.yml`), or you can generate a custom config in the browser with the **[Interactive 7-Language `cordis.patch.yml` Generator](https://everyinfra.github.io/everyinfra-browser-extension/deepseek-harness-dsh-mcp-config-generator.html)**.

1. Create a dedicated API key in [EveryInfra Console](https://everyinfra.com/app?ref=d1-dsh-mcp-0101) (or get an instant no-signup key from `$10 USD` at [everyinfra.com/en/prepaid](https://everyinfra.com/en/prepaid?ref=d1-dsh-mcp-0101)) — never paste your raw key into chat history.
2. Install the bundle directly or use [`cordis.patch.yml`](./cordis.patch.yml):

```bash
export EVERYINFRA_API_KEY="ei_..."
dsh plugin add github:everyinfra/everyinfra-agent-plugins#examples/deepseek-harness-mcp
```

[`cordis.patch.yml`](./cordis.patch.yml):

```yaml
- insert:
    - id: dsh-everyinfra-mcp
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: everyinfra
        transport: streamable-http
        url: https://api.everyinfra.com/mcp
        toolLoading: on-demand
        catalogDescriptionMaxLength: 160
        toolCallTimeoutMs: 60000
        failOnStartupError: false
        headers:
          Authorization: !!js '`Bearer ${process.env.EVERYINFRA_API_KEY}`'
```

3. Validate locally (manifest + YAML + optional live anonymous discovery probe):

```bash
# Offline bundle + config validation (zero dependencies)
python3 examples/deepseek-harness-mcp/verify_dsh_config.py --dry-run

# Or pass the patch layer directly
dsh --patch examples/deepseek-harness-mcp/cordis.patch.yml
```

> **OAuth 2.1 option**: Clients using OAuth 2.1 CIMD can connect to `https://api.everyinfra.com/mcp/all` (`25` tools); API-key clients should always use `https://api.everyinfra.com/mcp` (`10` tools).

---

## Setup Option B — DeepSeek Harness Desktop UI (`dsh v0.3+ / v0.4.0` Connectors)

1. Open **Plugins** -> **Installed** -> **Experimental plugins** and toggle **Connectors** on (click **More** if hidden).
2. Open **Connectors** -> **Add MCP server**:
   - **Name**: `everyinfra`
   - **Connection**: `URL`
   - **URL**: `https://api.everyinfra.com/mcp`
   - **Authentication**: select **Bearer token** and paste your key (or add header `Authorization` = `Bearer <YOUR_KEY>` with a space after `Bearer`).
3. Click **Test connection** — `dsh` should discover `10` live tools.
4. **Mandatory `$0` Key Verification**: Open a new chat and ask:
   > `Use everyinfra_get_account to check my current USD balance.`
   - **Why this step matters**: `Test connection` calls anonymous tool discovery and reports success even if your API key has a typo. `everyinfra_get_account` costs **`$0`** and proves your Bearer token is accepted.

---

## 3 Ready-to-Run DeepSeek Harness Workflows

### 1. Video Link -> Clean Transcript & Article Draft (Platform-Native Endpoints)

Paste this reusable skill prompt into a new `dsh` conversation:

```text
Act as my video-to-article assistant. Whenever I send a video URL:
1. Call `everyinfra_call_api` once per URL using the matching platform endpoint:
   - YouTube: platform="youtube", action="transcript", params={"url": "<url>"} ($0.00056/call)
   - TikTok: platform="tiktok", action="transcript", params={"url": "<url>"} ($0.00056/call)
   - Douyin: platform="douyin", action="transcript", params={"url": "<url>"} ($0.00056/call; expand short links to full www.douyin.com/video/<id> URLs first)
   - Bilibili: platform="bilibili", action="subtitles", params={"url": "<url>"} ($0.00079/call; fallback to action="transcript" at $0.024/call if no native captions exist)
   - Xiaohongshu: platform="xiaohongshu", action="transcript", params={"url": "<url>"} ($0.0167/call; preserve the xsec_token query segment)
2. Return two sections: [Transcript] (light punctuation/cleanup only, no omissions) and [Draft Article] (strictly grounded in the transcript).
3. If an endpoint fails, report the error directly instead of retrying in a loop.
```

### 2. Social Media & E-Commerce Competitor Research

```text
Use everyinfra_call_api to run:
1. platform="reddit", action="search", params={"keyword": "DeepSeek Harness MCP"} ($0.792/1K)
2. platform="tiktok", action="ad_library_search", params={"keyword": "standing desk"} ($0.64/1K)
3. platform="shopify", action="products", params={"domain": "example-store.com"} ($0.67/1K)
Summarize key findings with source URLs in a Markdown table.
```

### 3. Live AI Web Search (Google CSE 2027 Sunset Replacement)

```text
Call everyinfra_search with tool="web" ($0.694/1K) for "DeepSeek Harness v0.4.0 MCP" (num=5), then run tool="read" on the top 2 docs pages and summarize the breaking changes.
```

---

## Troubleshooting & Honest Boundaries

| Symptom | Cause | Fix |
|---|---|---|
| **Test connection fails** | Trailing slash or extra space in URL/header | Use exact `https://api.everyinfra.com/mcp` and `Bearer <key>` (single space). |
| **Test connection OK, but `everyinfra_get_account` returns `401`** | Anonymous discovery passed, but Bearer token is invalid or env var unset | Re-check `EVERYINFRA_API_KEY` (and `!!js` quotes in `cordis.patch.yml`) or re-enter the token in **Connectors**. |
| **Tools do not appear in chat** | Existing session cached prior tool list, or `--patch` path wrong | Start a fresh conversation and verify `dsh --patch ./cordis.patch.yml`. |
| **Douyin / Xiaohongshu URL rejected** | Short redirect URL or stripped `xsec_token` | Open Douyin short links to copy `www.douyin.com/video/<id>`; keep `xsec_token` intact on Xiaohongshu links. |

**Honest trade-offs**:
- **Read-only public data**: EveryInfra fetches public web/social/ecommerce data and transcripts; it does not post, comment, or access private authenticated accounts.
- **Per-endpoint pricing varies**: Native caption/search endpoints start at `$0.56–$0.79 / 1K`, while specialized ASR/platform transcripts (`xiaohongshu/transcript` `$16.67 / 1K`, `bilibili/transcript` `$24.00 / 1K`) cost more — check live prices anytime with `everyinfra_list_capabilities` (`$0`).

---

## 中文快速接入（DeepSeek Harness v0.3+ / v0.4.0）

- **桌面端 Connectors 极速接入**：打开「插件 / Plugins」→「已安装」→「实验性插件」开启 **Connectors** → 点击 **Add MCP server**，填写 Name=`everyinfra`、Connection=`URL`、URL=`https://api.everyinfra.com/mcp`、Authentication 选 Bearer token 填入在 [控制台](https://everyinfra.com/app?ref=d1-dsh-mcp-0101) 创建的专用 Key。
- **必做 `$0` 验 Key**：点「测试连接」后，务必新开对话发一句 **`用 everyinfra_get_account 查我的余额`**（免费 `$0`），能报出 USD 余额才说明 Key 生效。
- **CLI / `cordis.patch.yml` 按需加载**：直接使用本目录 [`cordis.patch.yml`](./cordis.patch.yml)（内置 `toolLoading: on-demand`，避免将全量工具 Schema 塞满上下文），运行 `dsh --patch examples/deepseek-harness-mcp/cordis.patch.yml`。
- 计费统一按量 USD（**同步调用失败不收费**）：抖音字幕 `$0.00056/条`、B 站字幕 `$0.00079/条`（无字幕转写 `$0.024/条`）、小红书逐字稿 `$0.0167/条`、AI 网页搜索 `$0.694/1K`。
