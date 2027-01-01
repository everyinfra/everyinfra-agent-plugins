---
slug: everyinfra-bilibili-weibo-zhihu
version: 1.0.0
displayName: "B站·微博·知乎公开内容与评论数据直连｜舆情与选题研究"
summary: "原厂直连哔哩哔哩（视频/UP主/弹幕/评论）、微博（热搜/博文/评论）与知乎（问题/回答/热榜）公开结构化数据。"
description: "当用户需要抓取 B站视频与评论、微博热搜与舆论反馈、知乎高赞问答与行业讨论做舆情监控或内容选题时使用。通过 EveryInfra 原厂 MCP 统一调用，同步调用失败不收费。"
author: EveryInfra
license: MIT
homepage: "https://everyinfra.com/bilibili-api?ref=d1-skillhub-cn-soc-0101"
tags:
  - bilibili
  - weibo
  - zhihu
  - social-media
  - everyinfra
  - mcp
---

# B站·微博·知乎公开内容与评论数据直连｜舆情与选题研究

调用任意平台能力前，先用 `everyinfra_list_capabilities` 传对应 `platform` 参数取最新必填参数、单次条数与美元单价，再用 `everyinfra_call_api` 执行。

### 哔哩哔哩（bilibili）

平台标识 `bilibili`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "bilibili"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | `sort` | limit 最多 50 |
| `profile` | 主页或对象详情 | `user_id` | 无 | 单条 |
| `user_posts` | 用户内容 | `user_id` | 无 | limit 最多 50 |
| `video` | 视频详情 | `url` | 无 | 单条 |
| `comments` | 评论 | `url` | 无 | limit 最多 50 |
| `danmaku` | 弹幕 | `url` | 无 | 列表 |
| `subtitles` | 字幕 | `url` | 无 | 单条 |

### 调用示例

用户：「搜索 B 站上的机械键盘测评视频，整理播放量最高的 10 条」

```json
{"platform": "bilibili", "action": "search", "params": {"keyword": "机械键盘测评", "limit": 10}}
```

### 注意

- 按页返回的能力每次固定一页；要更多就把返回里的 `next_page_token` 作为 `page_token` 再调一次，每页算一次调用。
- 结果在 `results`；`billing` 写明这次是否扣费和实扣美元金额，报告费用以它为准。
- 需要多次付费调用（翻多页、多个链接或关键词）时，先按目录单价估算次数和费用告诉用户，得到同意再执行。
- 在 WorkBuddy 里保持同步模式，不要传 `mode=async`；超时就减小 `limit` 或拆分任务。
- `unauthorized` 或 `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。`quota_exhausted`：提示用户到 everyinfra.com 充值。参数错误：按错误信息里的支持参数和拼写建议改正。`unavailable`：稍后再试，这次不扣费。`rate_limited`：稍等再试。
- 只用于公开数据的正当分析，遵守平台规则和个人信息保护相关法律；导出时只保留任务需要的字段。

### 微博（weibo）

平台标识 `weibo`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "weibo"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | 无 | limit 最多 50 |
| `profile` | 主页或对象详情 | `user_id` | 无 | 单条 |
| `comments` | 评论 | `url` | 无 | limit 最多 50 |
| `trending` | 热榜 | 无 | 无 | limit 最多 200 |

### 调用示例

用户：「看看微博热搜榜现在有哪些话题」

```json
{"platform": "weibo", "action": "trending", "params": {}}
```

### 注意

- 按页返回的能力每次固定一页；要更多就把返回里的 `next_page_token` 作为 `page_token` 再调一次，每页算一次调用。
- 结果在 `results`；`billing` 写明这次是否扣费和实扣美元金额，报告费用以它为准。
- 需要多次付费调用（翻多页、多个链接或关键词）时，先按目录单价估算次数和费用告诉用户，得到同意再执行。
- 在 WorkBuddy 里保持同步模式，不要传 `mode=async`；超时就减小 `limit` 或拆分任务。
- `unauthorized` 或 `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。`quota_exhausted`：提示用户到 everyinfra.com 充值。参数错误：按错误信息里的支持参数和拼写建议改正。`unavailable`：稍后再试，这次不扣费。`rate_limited`：稍等再试。
- 只用于公开数据的正当分析，遵守平台规则和个人信息保护相关法律；导出时只保留任务需要的字段。

### 知乎（zhihu）

平台标识 `zhihu`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "zhihu"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | `content_type`, `sort` | limit 最多 100 |
| `content_detail` | 内容详情 | `url` | 无 | 单条 |
| `content_comments` | 内容评论 | `url` | 无 | limit 最多 100 |
| `comment_replies` | 评论回复 | `url`, `comment_id` | 无 | limit 最多 100 |
| `profile` | 主页或对象详情 | `url` | 无 | 单条 |
| `user_articles` | 用户文章 | `url` | 无 | limit 最多 100 |

### 调用示例

用户：「搜索知乎上关于 AI 编程工具的讨论，整理高赞回答的主要观点」

```json
{"platform": "zhihu", "action": "search", "params": {"keyword": "AI 编程工具", "limit": 20}}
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
- **获取 API Key 与价目表**：[快速开始](https://everyinfra.com/docs?ref=d1-skillhub-cn-soc-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-skillhub-cn-soc-0101) · [MCP 接入文档](https://everyinfra.com/mcp-server?ref=d1-skillhub-cn-soc-0101)
