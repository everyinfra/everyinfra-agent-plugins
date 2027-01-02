# 1-Click Zero-Signup Live Sandbox Runner (`examples/try-live-sandbox`)

<p align="center">
  <img src="../../assets/d1_xiaohongshu_mcp_readme_demo.gif" alt="EveryInfra MCP live demo: zero-cookie Xiaohongshu & structured JSON in 10 seconds" width="100%">
</p>

Run a real structured EveryInfra API request in under 10 seconds using **Python 3 standard library only** (zero `pip install`, zero signup):

```bash
# English web search demo
python3 examples/try-live-sandbox/try_everyinfra.py --demo search --query "xiaohongshu data api"

# Chinese social data demos (no cookies or platform login required)
python3 examples/try-live-sandbox/try_everyinfra.py --demo xiaohongshu --query "咖啡机" --lang zh
python3 examples/try-live-sandbox/try_everyinfra.py --demo douyin --query "人工智能" --lang zh

# Zero-auth live 184-platform / 1,914-API catalog check
python3 examples/try-live-sandbox/try_everyinfra.py --demo catalog
```

## Ready for Production?

Pure USD pay-as-you-go from `$0.56 / 1,000` calls; **failed synchronous calls are not charged**.

- **Instant `$10` API Key (No Signup)**: [中文预付直达](https://everyinfra.com/prepaid?ref=d1-clone-prepaid-b1) · [English Prepaid](https://everyinfra.com/en/prepaid?ref=d1-clone-prepaid-b1)
- **High-Demand Platform Pricing**: [小红书 API 报价](https://everyinfra.com/xiaohongshu-api/pricing?ref=d1-clone-prepaid-b1) · [抖音 API 报价](https://everyinfra.com/douyin-api/pricing?ref=d1-clone-prepaid-b1) · [小红书 MCP](https://everyinfra.com/mcp-server/xiaohongshu?ref=d1-clone-prepaid-b1) · [Full Pricing](https://everyinfra.com/en/pricing?ref=d1-clone-prepaid-b1)
