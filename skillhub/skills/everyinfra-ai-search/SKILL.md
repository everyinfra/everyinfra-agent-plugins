---
slug: everyinfra-ai-search
version: 1.0.0
displayName: "万有引擎全网搜索与网页正文读取｜17 种实时检索直连"
summary: "通过 EveryInfra 原厂 MCP 直连 17 种全网搜索、学术、社区讨论、新闻检索与整站正文抓取工具，返回可溯源链接。"
description: "当用户需要实时网页检索、新闻/学术/社区讨论搜寻、读取指定网页正文或按指令爬取公开站点页面时使用。直连 https://api-cn.everyinfra.com/mcp，按次纯 USD 计费，同步调用失败不收费。"
author: EveryInfra
license: MIT
homepage: "https://everyinfra.com/mcp-server?ref=d1-skillhub-search-0101"
tags:
  - web-search
  - mcp
  - everyinfra
  - crawl
  - ai-search
  - research
---

# EveryInfra 网页检索

使用 MCP 工具 `everyinfra_search`。它的 `tool` 枚举和参数以工具自带的输入说明为准。

```json
{"tool": "web", "params": {"q": "WorkBuddy 连接器 开放平台", "num": 10}}
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `tool` | string | 是 | 检索方式，取自工具说明里的枚举 |
| `params` | object | 视检索方式而定 | 该检索方式的参数 |

## 选哪种检索

- 普通查找用 `web`；新闻用 `news`；论文和专利用 `scholar`；真人讨论用 `forum`；商品比价用 `shopping`；地点和商户用 `places`；图片视频用 `media`。
- 用一句话描述要找的内容、关键词搜不准时用 `semantic`；找与某个网页相似的页面用 `similar`。
- 已知链接直接用 `read` 读正文，不要再搜一遍；先看一个站有哪些页面用 `map`，要成批取正文用 `crawl`。
- 要断言具体事实（版本号、价格、政策、某项服务是否存在）时用 `crosscheck`，见 everyinfra-crosscheck-research 技能。
- `harvest` 可能要几分钟，容易超过同步时限；只在 `crawl` 拿不到时使用，并提前告诉用户可能较慢。

## 使用要求

- 查询条数与任务规模相称，不要为了保险把条数开到最大。
- 引用结论时给出返回结果里的原始来源链接。
- 空结果或失败不能当成「不存在」的证据，只能说明这次没检索到。
- 读返回里的 `billing` 了解是否扣费；同步调用失败不收费，最终以返回为准。

## 错误与恢复

- `unauthorized` / `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。
- `quota_exhausted`：余额不足，提示用户到 everyinfra.com 充值。
- 参数错误：错误信息会列出可用参数，按提示改正后再试一次。
- `rate_limited`：稍等再试。
## 接入方式与计费口径（原厂直连）

- **远程 MCP 入口**：中国大陆直连 `https://api-cn.everyinfra.com/mcp`（全球通用 `https://api.everyinfra.com/mcp`，同一套 API Key）。
- **覆盖范围**：一把 Key 通调全站 **`184` 个平台 / `1,914` 项公开数据能力 + `17` 种 AI 搜索工具**。
- **计费规则**：纯 USD 原厂按次公开价（数据接口每千次 `$0.56` 起），**同步调用失败不收费**；无月费、无 QPS 提速卡、支持控制台单 Key 消费上限与 RPM 速率限制。
- **实扣以返回为准**：每次调用返回的 `billing` 字段包含实际是否扣费（`charged`）与美元金额（`amount`），请直接依据 `billing` 向用户汇报费用。
- **获取 API Key 与价目表**：[快速开始](https://everyinfra.com/docs?ref=d1-skillhub-search-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-skillhub-search-0101) · [MCP 接入文档](https://everyinfra.com/mcp-server?ref=d1-skillhub-search-0101)
