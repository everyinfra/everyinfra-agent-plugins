---
slug: everyinfra-ecommerce-cn
version: 1.0.0
displayName: "淘宝·京东·1688·闲鱼商品与评价数据直连｜纯 USD 按次计费"
summary: "一把 Key 原厂直连淘宝、京东、1688 批发阶梯价与闲鱼公开商品、店铺、销量与买家评价数据，无月费零提速卡。"
description: "当用户需要做淘宝/天猫、京东、1688 货源比价、闲鱼二手行情、SKU 规格与商品评价洞察时使用。支持跨四大国内电商平台统一查询，纯 USD 原厂价、同步调用失败不收费。"
author: EveryInfra
license: MIT
homepage: "https://everyinfra.com/taobao-api?ref=d1-skillhub-ec-cn-0101"
tags:
  - taobao
  - jd
  - 1688
  - xianyu
  - ecommerce
  - everyinfra
  - mcp
---

# 淘宝·京东·1688·闲鱼商品与评价数据直连｜纯 USD 按次计费

调用任意平台能力前，先用 `everyinfra_list_capabilities` 传对应 `platform` 参数取最新必填参数、单次条数与美元单价，再用 `everyinfra_call_api` 执行。

### 淘宝 / 天猫（taobao）

平台标识 `taobao`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "taobao"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | `max_price`, `min_price`, `sort`, `tmall_only` | limit 最多 20 |
| `product_detail` | 商品详情 | `url` | 无 | 单条 |
| `reviews` | 评价 | `url` | 无 | limit 最多 100 |

### 调用示例

用户：「搜索淘宝上的便携咖啡机，整理价格区间和销量靠前的商品」

```json
{"platform": "taobao", "action": "search", "params": {"keyword": "便携咖啡机"}}
```

### 注意

- 按页返回的能力每次固定一页；要更多就把返回里的 `next_page_token` 作为 `page_token` 再调一次，每页算一次调用。
- 结果在 `results`；`billing` 写明这次是否扣费和实扣美元金额，报告费用以它为准。
- 需要多次付费调用（翻多页、多个链接或关键词）时，先按目录单价估算次数和费用告诉用户，得到同意再执行。
- 在 WorkBuddy 里保持同步模式，不要传 `mode=async`；超时就减小 `limit` 或拆分任务。
- `unauthorized` 或 `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。`quota_exhausted`：提示用户到 everyinfra.com 充值。参数错误：按错误信息里的支持参数和拼写建议改正。`unavailable`：稍后再试，这次不扣费。`rate_limited`：稍等再试。
- 只用于公开数据的正当分析，遵守平台规则和个人信息保护相关法律；导出时只保留任务需要的字段。

### 京东（jd）

平台标识 `jd`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "jd"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | 无 | limit 最多 5 |
| `product_detail` | 商品详情 | `item_id` | 无 | 单条 |
| `skus` | 全部 SKU 与价格 | `item_id` | 无 | limit 最多 100 |
| `description_images` | 商品介绍详情图 | `item_id` | 无 | 列表 |

### 调用示例

用户：「搜索京东上的机械键盘，列出价格和店铺」

```json
{"platform": "jd", "action": "search", "params": {"keyword": "机械键盘"}}
```

### 注意

- 按页返回的能力每次固定一页；要更多就把返回里的 `next_page_token` 作为 `page_token` 再调一次，每页算一次调用。
- 结果在 `results`；`billing` 写明这次是否扣费和实扣美元金额，报告费用以它为准。
- 需要多次付费调用（翻多页、多个链接或关键词）时，先按目录单价估算次数和费用告诉用户，得到同意再执行。
- 在 WorkBuddy 里保持同步模式，不要传 `mode=async`；超时就减小 `limit` 或拆分任务。
- `unauthorized` 或 `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。`quota_exhausted`：提示用户到 everyinfra.com 充值。参数错误：按错误信息里的支持参数和拼写建议改正。`unavailable`：稍后再试，这次不扣费。`rate_limited`：稍等再试。
- 只用于公开数据的正当分析，遵守平台规则和个人信息保护相关法律；导出时只保留任务需要的字段。

### 1688 批发（alibaba1688）

平台标识 `alibaba1688`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "alibaba1688"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | `city`, `max_price`, `min_price`, `sort` | limit 最多 100 |
| `product_detail` | 商品详情 | `url` | 无 | 单条 |
| `image_search` | 平台内商品图搜 | `image_url` | 无 | limit 最多 5 |

### 调用示例

用户：「在 1688 上找帆布袋的货源，整理价格和起批量」

```json
{"platform": "alibaba1688", "action": "search", "params": {"keyword": "帆布袋"}}
```

### 注意

- 按页返回的能力每次固定一页；要更多就把返回里的 `next_page_token` 作为 `page_token` 再调一次，每页算一次调用。
- 结果在 `results`；`billing` 写明这次是否扣费和实扣美元金额，报告费用以它为准。
- 需要多次付费调用（翻多页、多个链接或关键词）时，先按目录单价估算次数和费用告诉用户，得到同意再执行。
- 在 WorkBuddy 里保持同步模式，不要传 `mode=async`；超时就减小 `limit` 或拆分任务。
- `unauthorized` 或 `invalid_key`：请用户在 WorkBuddy 连接器设置里重新填写 EveryInfra API Key。`quota_exhausted`：提示用户到 everyinfra.com 充值。参数错误：按错误信息里的支持参数和拼写建议改正。`unavailable`：稍后再试，这次不扣费。`rate_limited`：稍等再试。
- 只用于公开数据的正当分析，遵守平台规则和个人信息保护相关法律；导出时只保留任务需要的字段。

### 闲鱼（xianyu）

平台标识 `xianyu`。调用前先用 `everyinfra_list_capabilities` 传 `{"platform": "xianyu"}`，取当前的参数、允许值、单次条数、单价和返回字段；能力是否可用以目录和调用返回为准。然后用 `everyinfra_call_api` 调用。

### 常用能力

| action | 用途 | 必填参数 | 可选参数 | 返回条数 |
| --- | --- | --- | --- | --- |
| `search` | 关键词搜索 | `keyword` | 无 | limit 最多 50 |
| `item_detail` | 商品详情 | `urls` | 无 | 列表 |

### 调用示例

用户：「搜索闲鱼上的二手富士相机，整理价格分布」

```json
{"platform": "xianyu", "action": "search", "params": {"keyword": "二手富士相机", "limit": 30}}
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
- **获取 API Key 与价目表**：[快速开始](https://everyinfra.com/docs?ref=d1-skillhub-ec-cn-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-skillhub-ec-cn-0101) · [MCP 接入文档](https://everyinfra.com/mcp-server?ref=d1-skillhub-ec-cn-0101)
