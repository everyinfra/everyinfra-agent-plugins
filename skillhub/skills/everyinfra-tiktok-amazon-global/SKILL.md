---
slug: everyinfra-tiktok-amazon-global
version: 1.0.0
displayName: "TikTok·Amazon 出海社媒与电商数据原厂直连"
summary: "面向跨境电商与出海营销：原厂直连 TikTok（视频/博主/评论/话题）与 Amazon（多站点商品/评论/热销榜）公开数据。"
description: "当用户需要出海选品、TikTok 爆款视频与达人分析、Amazon 多国站点商品与差评洞察时使用。一把 Key 通调全站 184 平台，纯 USD 按次计费、同步调用失败不收费。"
author: EveryInfra
license: MIT
homepage: "https://everyinfra.com/tiktok-api?ref=d1-skillhub-global-0101"
tags:
  - tiktok
  - amazon
  - cross-border
  - ecommerce
  - everyinfra
  - mcp
---

# TikTok·Amazon 出海社媒与电商数据原厂直连

调用任意平台能力前，先用 `everyinfra_list_capabilities` 传对应 `platform` 参数取最新必填参数、单次条数与美元单价，再用 `everyinfra_call_api` 执行。

### TikTok（tiktok）

平台标识 `tiktok`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "tiktok"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | `content_type` | limit 最多 200 |
| `profile` | 主页或对象详情 | `username` | 无 | 单条 |
| `user_videos` | 用户视频 | `username` | `min_likes`, `sort`, `until` | limit 最多 50 |
| `video` | 视频详情 | `url` | 无 | 单条 |
| `comments` | 评论 | `url` | 无 | limit 最多 200 |
| `hashtag` | 话题内容 | `hashtag` | 无 | limit 最多 30 |
| `followers` | 粉丝数量 | `username` | `channel` | 单条 |
| `transcript` | 视频文稿 | `url` | 无 | 单条 |
| `shop_search` | 电商商品搜索 | `keyword` | `country`, `page` | limit 最多 100 |
| `shop_creator` | 带货达人 | `username` | `country` | 单条 |

### 调用示例

用户：「搜索 TikTok 上关于 portable blender 的热门视频」

```json
{"platform": "tiktok", "action": "search", "params": {"keyword": "portable blender", "limit": 30}}
```

### 注意

- 按页返回的能力每次固定一页；要更多就把返回里的 `next_page_token` 作为 `page_token` 再调一次，每页算一次调用。
- 结果在 `results`；`billing` 写明这次是否扣费和实扣美元金额，报告费用以它为准。
- 需要多次付费调用（翻多页、多个链接或关键词）时，先按目录单价估算次数和费用告诉用户，得到同意再执行。
- 在 WorkBuddy 里保持同步模式，不要传 `mode=async`；超时就减小 `limit` 或拆分任务。
- `unauthorized` 或 `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。`quota_exhausted`：提示用户到 everyinfra.com 充值。参数错误：按错误信息里的支持参数和拼写建议改正。`unavailable`：稍后再试，这次不扣费。`rate_limited`：稍等再试。
- 只用于公开数据的正当分析，遵守平台规则和个人信息保护相关法律；导出时只保留任务需要的字段。

### Amazon（amazon）

平台标识 `amazon`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "amazon"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | `domain`, `lang` | limit 最多 50 |
| `profile` | 主页或对象详情 | `url` | `lang` | 单条 |
| `reviews` | 评价 | `url` | `domain` | 列表 |
| `bestsellers` | 畅销榜 | `keyword` | `lang` | limit 最多 100 |
| `sellers` | 卖家搜索 | `keyword` | `lang` | limit 最多 50 |

### 调用示例

用户：「看看亚马逊上 standing desk 的畅销榜前 50」

```json
{"platform": "amazon", "action": "bestsellers", "params": {"keyword": "standing desk", "limit": 50}}
```

### 注意

- 按页返回的能力每次固定一页；要更多就把返回里的 `next_page_token` 作为 `page_token` 再调一次，每页算一次调用。
- 结果在 `results`；`billing` 写明这次是否扣费和实扣美元金额，报告费用以它为准。
- 需要多次付费调用（翻多页、多个链接或关键词）时，先按目录单价估算次数和费用告诉用户，得到同意再执行。
- 在 WorkBuddy 里保持同步模式，不要传 `mode=async`；超时就减小 `limit` 或拆分任务。
- `unauthorized` 或 `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。`quota_exhausted`：提示用户到 everyinfra.com 充值。参数错误：按错误信息里的支持参数和拼写建议改正。`unavailable`：稍后再试，这次不扣费。`rate_limited`：稍等再试。
- 只用于公开数据的正当分析，遵守平台规则和个人信息保护相关法律；导出时只保留任务需要的字段。
## 接入方式与计费口径（原厂直连）

- **远程 MCP 入口**：中国大陆直连 `https://api-cn.everyinfra.com/mcp`（全球通用 `https://api.everyinfra.com/mcp`，同一套 API Key）。
- **覆盖范围**：一把 Key 通调全站 **`184` 个平台 / `1,914` 项公开数据能力 + `17` 种 AI 搜索工具**。
- **计费规则**：纯 USD 原厂按次公开价（数据接口每千次 `$0.56` 起），**同步调用失败不收费**；无月费、无 QPS 提速卡、支持控制台单 Key 消费上限与 RPM 速率限制。
- **实扣以返回为准**：每次调用返回的 `billing` 字段包含实际是否扣费（`charged`）与美元金额（`amount`），请直接依据 `billing` 向用户汇报费用。
- **获取 API Key 与价目表**：[快速开始](https://everyinfra.com/docs?ref=d1-skillhub-global-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-skillhub-global-0101) · [MCP 接入文档](https://everyinfra.com/mcp-server?ref=d1-skillhub-global-0101)
