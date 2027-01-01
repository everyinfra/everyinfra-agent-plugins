# EveryInfra for SkillHub（首批 10 枚原厂直连中文 Skill）

[中文说明](#中文说明) · [English](#english)

## 中文说明

本目录包含 **万有引擎 EveryInfra** 为腾讯 **SkillHub（`skillhub.cn`）** 准备的首批 **`10` 枚原厂直连中文 Skill**，严格遵循 [`https://skillhub.cn/ai/release.md`](https://skillhub.cn/ai/release.md) 发布规范，一次发布直通 **WorkBuddy、CodeBuddy、OpenClaw、Hermes、Claude Code、Cursor、Windsurf、Codex、Antigravity、Gemini CLI、QoderWork** 等 11 大客户端。

- **原厂直连**：全部 Skill 指向中国大陆直连 MCP 入口 `https://api-cn.everyinfra.com/mcp`（与 `api.everyinfra.com/mcp` 同源同 Key），覆盖 **`184` 个平台 / `1,914` 项数据能力 + `17` 种 AI 搜索工具**。
- **公开透明计费**：纯 USD 按次计费（`$0.56/1K` 起），**同步调用失败不收费**；无月费、零 QPS 提速卡、单 Key 消费上限与 RPM 限速。
- **状态**：`10/10` 已本地通过严格 front-matter 与合规质检，待配置 `SKILLHUB_KEY` 后执行 [`publish_all.sh`](./publish_all.sh) 上架 `skillhub.cn`。

### 首批 10 枚 Skill 清单

| `slug` | 展示名称（`displayName`） | 版本 | 源码 |
| --- | --- | --- | --- |
| `everyinfra-direct-data` | 万有引擎 EveryInfra 原厂数据 API｜184 平台 1,914 能力直连 | `1.0.0` | [`SKILL.md`](./skills/everyinfra-direct-data/SKILL.md) |
| `everyinfra-ai-search` | 万有引擎全网搜索与网页正文读取｜17 种实时检索直连 | `1.0.0` | [`SKILL.md`](./skills/everyinfra-ai-search/SKILL.md) |
| `everyinfra-xiaohongshu-data` | 小红书公开数据直连｜笔记搜索·评论·博主·热榜导出 Excel | `1.0.0` | [`SKILL.md`](./skills/everyinfra-xiaohongshu-data/SKILL.md) |
| `everyinfra-douyin-data` | 抖音公开数据直连｜作品搜索·博主主页·评论·热榜分析 | `1.0.0` | [`SKILL.md`](./skills/everyinfra-douyin-data/SKILL.md) |
| `everyinfra-ecommerce-cn` | 淘宝·京东·1688·闲鱼商品与评价数据直连｜纯 USD 按次计费 | `1.0.0` | [`SKILL.md`](./skills/everyinfra-ecommerce-cn/SKILL.md) |
| `everyinfra-bilibili-weibo-zhihu` | B站·微博·知乎公开内容与评论数据直连｜舆情与选题研究 | `1.0.0` | [`SKILL.md`](./skills/everyinfra-bilibili-weibo-zhihu/SKILL.md) |
| `everyinfra-tiktok-amazon-global` | TikTok·Amazon 出海社媒与电商数据原厂直连 | `1.0.0` | [`SKILL.md`](./skills/everyinfra-tiktok-amazon-global/SKILL.md) |
| `everyinfra-csv-excel-export` | 社媒与电商数据一键导出 UTF-8 CSV/Excel（防乱码 BOM） | `1.0.0` | [`SKILL.md`](./skills/everyinfra-csv-excel-export/SKILL.md) |
| `everyinfra-kuaishou-data` | 快手公开数据直连｜短视频搜索·达人主页·作品与评论分析 | `1.0.0` | [`SKILL.md`](./skills/everyinfra-kuaishou-data/SKILL.md) |
| `everyinfra-crosscheck-research` | 多来源联网交叉核实与一手信源溯源（防幻觉研究技能） | `1.0.0` | [`SKILL.md`](./skills/everyinfra-crosscheck-research/SKILL.md) |

### 本地校验与一键发布

```bash
# 1. 本地校验全部 10 枚 SKILL.md（front matter / slug / SemVer / 归因链接 / 零违规词）
python3 skillhub/validate_skillhub.py

# 2. 先 dry-run 再正式发布（需本地导出 SKILLHUB_KEY，绝不写入仓库）
SKILLHUB_KEY="<your_skillhub_key>" ./skillhub/publish_all.sh --dry-run
SKILLHUB_KEY="<your_skillhub_key>" ./skillhub/publish_all.sh
```

### 上架后各客户端安装示例

```bash
# 装入 WorkBuddy（免等开放平台审核，直通内置技能目录）
skillhub install everyinfra-direct-data --dir ~/.workbuddy/skills/
skillhub install everyinfra-xiaohongshu-data --dir ~/.workbuddy/skills/

# 装入 CodeBuddy / Cursor / Claude Code
skillhub install everyinfra-direct-data --dir ~/.codebuddy/skills/
skillhub install everyinfra-direct-data --dir ~/.cursor/skills/
skillhub install everyinfra-direct-data --dir ~/.claude/skills/
```

---

## English

This directory stages **10 official Chinese direct-connect EveryInfra skills** packaged for Tencent **SkillHub (`skillhub.cn`)** per [`https://skillhub.cn/ai/release.md`](https://skillhub.cn/ai/release.md). All 10 skills point to EveryInfra's mainland direct MCP endpoint (`https://api-cn.everyinfra.com/mcp`, same key and `184` platforms / `1,914` data APIs + `17` AI search tools as `api.everyinfra.com/mcp`), billed pay-as-you-go in USD from `$0.56/1K` calls where **failed synchronous calls are not charged**.

Run `python3 skillhub/validate_skillhub.py` to verify all 10 skill manifests offline, then publish with `SKILLHUB_KEY=... ./skillhub/publish_all.sh`.
