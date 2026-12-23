# EveryInfra Plugin for Coze (扣子 / Coze Global)

Connect **156 platforms (1,595 structured data APIs)**, **21 sync Xiaohongshu & 15 sync Pinduoduo endpoints**, **9 platform-native video transcript endpoints**, and **17 live web search tools** inside Coze Bots and Workflows behind one EveryInfra API key.

- **Documentation**: <https://everyinfra.com/en/docs?ref=d1-coze-readme-b1>
- **Xiaohongshu API**: <https://everyinfra.com/en/xiaohongshu-api?ref=d1-coze-readme-b1>
- **Pinduoduo API**: <https://everyinfra.com/en/pinduoduo-api?ref=d1-coze-readme-b1>
- **Get API Key**: <https://everyinfra.com/app?ref=d1-coze-key-b1>

## Option 1: Coze CN (扣子) Native OAuth MCP Connection

EveryInfra's production MCP gateway natively supports Coze OAuth (`COZE_TOOLSET` on `https://api-cn.everyinfra.com/mcp/all` and `https://api.everyinfra.com/mcp/all`), exposing 6 clean, review-safe tools:

- `everyinfra_list_capabilities`
- `everyinfra_call_api`
- `everyinfra_get_job`
- `everyinfra_search`
- `everyinfra_get_account` (API key ID/prefix hidden automatically for public Coze examples)
- `everyinfra_get_topup_link`

## Option 2: 1-Click OpenAPI 3.0 Import (Coze Global & Custom Bots)

1. In Coze Studio, open **Plugins → Create Plugin → Import via JSON/YAML**.
2. Upload or paste [`everyinfra-coze-openapi.yaml`](everyinfra-coze-openapi.yaml).
3. Under **Authentication**, choose **Service / Header** → `Authorization: Bearer <EVERYINFRA_API_KEY>`.
4. Run a free test against `listEveryInfraCatalog` or `getEveryInfraAccount`, then attach `callEveryInfraPlatformData` and `runEveryInfraWebSearch` to your Bot or Workflow.
