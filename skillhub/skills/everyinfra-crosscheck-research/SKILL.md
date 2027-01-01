---
slug: everyinfra-crosscheck-research
version: 1.0.0
displayName: "多来源联网交叉核实与一手信源溯源（防幻觉研究技能）"
summary: "用 EveryInfra 17 种全网检索工具对价格、版本号、政策日期、竞品事实做交叉核验，强制保留一手原始 URL 并标注证据缺口。"
description: "当用户需要核查事实、竞品调研、行业数据交叉比对并要求每条结论附一手出处链接时使用。结合 EveryInfra 原厂搜索与平台数据能力，明确区分已核与未核信息。"
author: EveryInfra
license: MIT
homepage: "https://everyinfra.com/mcp-server?ref=d1-skillhub-check-0101"
tags:
  - fact-check
  - research
  - web-search
  - everyinfra
  - mcp
---

# EveryInfra 多来源核实

使用 MCP 工具 `everyinfra_search`，`tool` 设为 `crosscheck`，参数以工具输入说明为准。

1. 把用户的问题收敛成一个具体说法或判断问题，保留决定相关性的日期、地区、产品版本或站点范围。
2. 调用 `crosscheck`，让几条检索方式彼此独立；某一条失败时，不要用重复的关键词搜索顶替，也不要把它算作佐证。
3. 查看原始链接、来源发布日期；涉及新闻时同时看事件本身发生的日期。技术、政策、产品和机构类说法优先采用一手来源。
4. 分开列出一致的、矛盾的和缺失的证据。某条检索为空只代表不确定，不代表说法是假的。
5. 结论的强弱与证据相称，并引用原始来源，不引用搜索结果的包装页。
6. 只有返回里有 `billing` 时才报告费用，不要根据单价或调用成功来推断扣费。

查询范围和返回条数与问题规模相称。如果当前工具说明里没有 `crosscheck`，如实说明，并改用最贴近的检索方式，但不要把它说成等价的多来源核实。
## 接入方式与计费口径（原厂直连）

- **远程 MCP 入口**：中国大陆直连 `https://api-cn.everyinfra.com/mcp`（全球通用 `https://api.everyinfra.com/mcp`，同一套 API Key）。
- **覆盖范围**：一把 Key 通调全站 **`184` 个平台 / `1,914` 项公开数据能力 + `17` 种 AI 搜索工具**。
- **计费规则**：纯 USD 原厂按次公开价（数据接口每千次 `$0.56` 起），**同步调用失败不收费**；无月费、无 QPS 提速卡、支持控制台单 Key 消费上限与 RPM 速率限制。
- **实扣以返回为准**：每次调用返回的 `billing` 字段包含实际是否扣费（`charged`）与美元金额（`amount`），请直接依据 `billing` 向用户汇报费用。
- **获取 API Key 与价目表**：[快速开始](https://everyinfra.com/docs?ref=d1-skillhub-check-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-skillhub-check-0101) · [MCP 接入文档](https://everyinfra.com/mcp-server?ref=d1-skillhub-check-0101)
