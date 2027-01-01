---
slug: everyinfra-douyin-data
version: 1.0.0
displayName: "抖音公开数据直连｜作品搜索·博主主页·评论·热榜分析"
summary: "原厂直连抖音公开数据：关键词搜作品、作品详情、评论与回复、博主主页与视频列表、实时热榜，免登录免 Cookie。"
description: "当用户需要查询抖音短视频搜索、爆款视频评论、达人主页与作品列表、抖音热点榜单及竞品对标分析时使用。通过 EveryInfra 原厂直连 MCP，纯 USD 按次计费，同步调用失败不收费。"
author: EveryInfra
license: MIT
homepage: "https://everyinfra.com/douyin-api?ref=d1-skillhub-dy-0101"
tags:
  - douyin
  - short-video
  - social-media
  - everyinfra
  - mcp
  - data-api
---

# 抖音数据

平台标识 `douyin`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "douyin"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

## 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | `publish_time`, `sort` | limit 最多 50 |
| `profile` | 主页或对象详情 | `user_id` | 无 | 单条 |
| `user_posts` | 用户内容 | `user_id` | `page_token`, `since` | limit 最多 100 |
| `video` | 视频详情 | `url` | 无 | 单条 |
| `comments` | 评论 | `url` | `page_token` | limit 最多 150 |
| `comment_replies` | 评论回复 | `url`, `comment_id` | `page_token` | limit 最多 100 |
| `trending` | 热榜 | 无 | `boards` | limit 最多 60 |
| `transcript` | 视频文稿 | `url` | 无 | 单条 |
| `creator_search` | 达人搜索 | `keyword` | `follower_range`, `user_type` | limit 最多 20 |
| `creator_audience` | 达人粉丝画像 | `user_id` | `dimension` | 单条 |
| `creator_trend` | 达人涨粉趋势 | `user_id` | 无 | 单条 |
| `creator_benchmark` | 同类达人对比 | `user_id` | 无 | 单条 |
| `xingtu_creator_search` | 星图达人搜索 | `keyword` | 无 | limit 最多 20 |
| `xingtu_creator_analytics` | 星图达人分析 | `douyin_id` | 无 | 单条 |
| `xingtu_rate_card` | 星图达人报价 | `douyin_id` | 无 | 单条 |
| `xingtu_creator_rankings` | 星图达人榜单 | `industry`, `ranking_type`, `time_window` | 无 | limit 最多 5 |
| `product_search` | 商品搜索 | `keyword` | 无 | limit 最多 5 |
| `product_detail` | 商品详情 | `product_id` | 无 | 单条 |
| `live_product_search` | 直播商品搜索 | `keyword` | 无 | limit 最多 3 |

## 调用示例

用户：「看看抖音今天的热榜前 30」

```json
{"platform": "douyin", "action": "search", "params": {"keyword": "咖啡探店", "limit": 20}}
```

## 注意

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
- **获取 API Key 与价目表**：[快速开始](https://everyinfra.com/docs?ref=d1-skillhub-dy-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-skillhub-dy-0101) · [MCP 接入文档](https://everyinfra.com/mcp-server?ref=d1-skillhub-dy-0101)
