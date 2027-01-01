# EveryInfra Remote MCP for TRAE（国内版 & 国际版原厂直连）

[中文指南](#中文指南) · [English Guide](#english-guide)

## 中文指南

通过官方 Remote MCP（Streamable HTTP）把 **万有引擎 EveryInfra** 直接接入 **TRAE IDE / SOLO / TraeWork**：

- **覆盖范围**：一把 API Key 直连 **`184` 个平台 / `1,914` 项结构化数据能力 + `17` 种 AI 搜索工具**（小红书、抖音、淘宝、京东、1688、B站、微博、知乎、快手、TikTok、Amazon、Instagram 等）。
- **国内直连入口**：`https://api-cn.everyinfra.com/mcp`（与全球入口 `https://api.everyinfra.com/mcp` 同源同 Key，无需本地装 Node/Python 代理）。
- **原厂直连纯 USD 公开价**：按次计费，`$0.56 / 1,000` 次起，**同步调用失败不收费**；无月费门槛、**零 QPS 提速卡**、控制台支持单 Key 消费上限与 RPM 速率限制。
- **获取 API Key**：[快速开始文档](https://everyinfra.com/docs?ref=d1-trae-mcp-cn-0101) · [公开价目表](https://everyinfra.com/pricing?ref=d1-trae-mcp-cn-0101) · [MCP 配置指南](https://everyinfra.com/mcp-server?ref=d1-trae-mcp-cn-0101)

### 方式一：一键 Schema 链接导入（推荐 · 10 秒完成）

按 [TRAE 官方 MCP 安装链接规范](https://docs.trae.cn/ide_mcp-server-install-links)，将下面链接粘贴到浏览器地址栏并回车即可唤起 TRAE 导入弹窗，把 `YOUR_EVERYINFRA_API_KEY` 替换为你的 Key 点确认即可：

- **TRAE 国内版（`trae-cn://`，直连 `api-cn.everyinfra.com/mcp`）**：

```text
trae-cn://trae.ai-ide/mcp-import?type=http&name=everyinfra&config=eyJ1cmwiOiJodHRwczovL2FwaS1jbi5ldmVyeWluZnJhLmNvbS9tY3AiLCJoZWFkZXJzIjp7IkF1dGhvcml6YXRpb24iOiJCZWFyZXIgWU9VUl9FVkVSWUlORlJBX0FQSV9LRVkifX0%3D
```

- **TRAE 国际版（`trae://`，直连 `api.everyinfra.com/mcp`）**：

```text
trae://trae.ai-ide/mcp-import?type=http&name=everyinfra&config=eyJ1cmwiOiJodHRwczovL2FwaS5ldmVyeWluZnJhLmNvbS9tY3AiLCJoZWFkZXJzIjp7IkF1dGhvcml6YXRpb24iOiJCZWFyZXIgWU9VUl9FVkVSWUlORlJBX0FQSV9LRVkifX0%3D
```

也可在本地直接用脚本带入你自己的 Key 生成个人专属链接（Key 仅在本机计算，不会上传）：

```bash
python3 examples/trae-mcp/generate_trae_links.py --region cn --api-key "ei_your_key"
```

### 方式二：在 TRAE 设置面板粘贴 JSON（`手动配置`）

进入 TRAE **设置 > MCP > 添加 > 手动配置（Raw Config JSON）**，粘贴 [`mcp.cn.json`](./mcp.cn.json)：

```json
{
  "mcpServers": {
    "everyinfra": {
      "type": "http",
      "url": "https://api-cn.everyinfra.com/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_EVERYINFRA_API_KEY"
      }
    }
  }
}
```

### 方式三：项目级 `.trae/mcp.json`（团队共享、零明文 Key）

将本目录中的 [`.trae/mcp.json`](./.trae/mcp.json) 复制到你的项目根目录 `.trae/mcp.json`，并在本机环境变量配置 `EVERYINFRA_API_KEY`：

```bash
export EVERYINFRA_API_KEY="ei_your_key"
```

### 3 条实操提示词（接入后直接复制给 TRAE Agent / SOLO）

1. **小红书笔记 + 评论导出 Excel**：
   > 用 EveryInfra 先查 `xiaohongshu` 能力目录，搜关键词「露营折叠椅」前 20 篇高赞笔记和前 3 篇的评论，输出 UTF-8 带 BOM 的 `xhs_camping.csv` 并汇报本次调用的实扣 USD 金额。
2. **抖音竞品账号对标与热点分析**：
   > 用 EveryInfra 查 `douyin` 能力目录，抓取指定抖音博主最近 20 条作品数据并按点赞率排序，总结高频标题模板与发布时段。
3. **1688 + 淘宝同款比价与评价洞察**：
   > 用 EveryInfra 分别查 `alibaba1688` 和 `taobao` 搜索接口，对比「便携咖啡机」在 1688 批发阶梯价与淘宝零售价差，整理成 Markdown 对比表。

### 本地校验

```bash
python3 examples/trae-mcp/generate_trae_links.py --verify
```

---

## English Guide

Connect **EveryInfra** directly to **TRAE IDE / SOLO / TraeWork** over Streamable HTTP Remote MCP (`https://api.everyinfra.com/mcp` globally, or `https://api-cn.everyinfra.com/mcp` in mainland China) with zero local proxy install:

- **Live Catalog**: **`184` platforms / `1,914` structured data capabilities + `17` AI search tools** behind one API key.
- **Direct Transparent USD Pricing**: Pay-as-you-go from `$0.56 / 1,000` calls, **failed synchronous calls are not charged**, `$0/month` minimum, no QPS boost add-on fees, with per-key USD spend caps and RPM limits.
- **Docs & Pricing**: [Quickstart](https://everyinfra.com/en/docs?ref=d1-trae-mcp-en-0101) · [Pricing](https://everyinfra.com/en/pricing?ref=d1-trae-mcp-en-0101) · [Remote MCP](https://everyinfra.com/en/mcp-server?ref=d1-trae-mcp-en-0101)

Paste [`mcp.global.json`](./mcp.global.json) into **TRAE Settings > MCP > Raw Config (JSON)** or open the `trae://` schema link above (generated per [TRAE MCP install links docs](https://docs.trae.ai/ide/mcp-server-install-links)), then replace `YOUR_EVERYINFRA_API_KEY` with your EveryInfra API key.
