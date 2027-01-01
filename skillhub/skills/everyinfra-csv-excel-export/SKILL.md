---
slug: everyinfra-csv-excel-export
version: 1.0.0
displayName: "社媒与电商数据一键导出 UTF-8 CSV/Excel（防乱码 BOM）"
summary: "把小红书、抖音、淘宝、京东、TikTok 等公开数据批量拉取、去重清洗并导出为 Excel 直接打开不乱码的 CSV/JSON 文件。"
description: "当用户要求把多页搜索结果、评论清单、竞品价格表或账号作品导出为本地 CSV/Excel/JSON 文件时使用。配合 EveryInfra MCP 分页与单 Key 预算控制，清楚汇报导出条数与实扣 USD 金额。"
author: EveryInfra
license: MIT
homepage: "https://everyinfra.com/docs?ref=d1-skillhub-export-0101"
tags:
  - csv
  - excel
  - export
  - data-pipeline
  - everyinfra
  - mcp
---

# EveryInfra 批量数据导出

使用 `everyinfra_list_capabilities` 和 `everyinfra_call_api`。这是会多次付费调用的流程，不是「一直取到没有为止」的许可。

## 调用之前

1. 确认目标条数、需要的字段、输出格式，以及时间或费用上限。
2. 用 `everyinfra_list_capabilities` 确认准确的 platform/action，读必填参数、翻页方式、`page_size` 或 `max_limit` 和当前单价。不要猜接口名或翻页参数名。
3. 按目标条数和单次条数估算最多要调用几次、大约花多少钱，告诉用户并得到同意后再开始；用户已经明确批准过同样范围的花费时可以直接执行。

## 取数与停止

- 每次在上限内取尽量多的条数。
- 只使用能力返回或声明的翻页字段：把 `next_page_token` 作为下一次的 `page_token`。
- 出现以下情况立即停止：返回表明没有下一页、达到目标条数或调用次数、预算用完、翻页不再前进。
- 只对临时性失败（`unavailable`、`timeout`、`rate_limited`）做少量重试；鉴权、参数、余额错误不要重试。
- 用返回里稳定的 ID 去重；没有 ID 时说明用了哪些字段组合作为去重键，不要悄悄丢掉看起来相似的记录。
- 在 WorkBuddy 里保持同步模式，不要用 `mode=async`；单次超时就减小 `limit`。

## 交付与校验

- JSON 保留所选字段和原始类型。
- CSV 使用稳定的表头，只展开导出需要的字段；展开会丢失含义的嵌套内容保留在 JSON 里。
- 校验文件存在、非空、能解析，且去重键没有重复。
- 向用户报告：目标条数和实际条数、调用次数、去掉的重复数、提前停止的原因、文件位置，以及各次返回 `billing` 实扣金额的合计。返回里没有 `billing` 时，说明实际扣费无法从返回中确认，不要用目录单价代替。
- 导出含个人信息的字段（昵称、主页、评论）时只保留任务需要的部分。
## 接入方式与计费口径（原厂直连）

- **远程 MCP 入口**：中国大陆直连 `https://api-cn.everyinfra.com/mcp`（全球通用 `https://api.everyinfra.com/mcp`，同一套 API Key）。
- **覆盖范围**：一把 Key 通调全站 **`184` 个平台 / `1,914` 项公开数据能力 + `17` 种 AI 搜索工具**。
- **计费规则**：纯 USD 原厂按次公开价（数据接口每千次 `$0.56` 起），**同步调用失败不收费**；无月费、无 QPS 提速卡、支持控制台单 Key 消费上限与 RPM 速率限制。
- **实扣以返回为准**：每次调用返回的 `billing` 字段包含实际是否扣费（`charged`）与美元金额（`amount`），请直接依据 `billing` 向用户汇报费用。
- **获取 API Key 与价目表**：[快速开始](https://everyinfra.com/docs?ref=d1-skillhub-export-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-skillhub-export-0101) · [MCP 接入文档](https://everyinfra.com/mcp-server?ref=d1-skillhub-export-0101)
