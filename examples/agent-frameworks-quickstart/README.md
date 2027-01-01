# EveryInfra Official Python AI Agent Frameworks Quickstart

> **One API key, one USD balance across 184 platforms (1,914 structured Data & SEO/GEO APIs: Data APIs 164/1,842 + SEO/GEO 20/72) + 17 live AI search tools.** Pay-as-you-go USD from `$0.56 / 1K` calls. **Failed synchronous calls are not charged.** Operated by **EveryInfra LLC**.

This directory provides copy-paste quickstarts for the **Top 5 official PyPI framework integrations** published by EveryInfra (alongside Remote MCP `https://api.everyinfra.com/mcp` and China mainland direct `https://api-cn.everyinfra.com/mcp`):

| Framework | Official PyPI Package | Install Command | Starter Script |
| --- | --- | --- | --- |
| **LangChain** | [`langchain-everyinfra`](https://pypi.org/project/langchain-everyinfra/) | `pip install langchain-everyinfra` | [`langchain_quickstart.py`](./langchain_quickstart.py) |
| **LlamaIndex** | [`llama-index-tools-everyinfra`](https://pypi.org/project/llama-index-tools-everyinfra/) | `pip install llama-index-tools-everyinfra` | [`llamaindex_quickstart.py`](./llamaindex_quickstart.py) |
| **CrewAI** | [`crewai-everyinfra`](https://pypi.org/project/crewai-everyinfra/) | `pip install crewai-everyinfra` | [`crewai_quickstart.py`](./crewai_quickstart.py) |
| **OpenAI Agents SDK** | [`openai-agents-everyinfra`](https://pypi.org/project/openai-agents-everyinfra/) | `pip install openai-agents-everyinfra` | [`openai_pydantic_quickstart.py`](./openai_pydantic_quickstart.py) |
| **PydanticAI** | [`pydantic-ai-everyinfra`](https://pypi.org/project/pydantic-ai-everyinfra/) | `pip install pydantic-ai-everyinfra` | [`openai_pydantic_quickstart.py`](./openai_pydantic_quickstart.py) |

## Prerequisites

1. Get an API key at [everyinfra.com/app](https://everyinfra.com/app?ref=d1-fw-qs-0102) (or start with [Docs](https://everyinfra.com/en/docs?ref=d1-fw-qs-0102) · [Pricing](https://everyinfra.com/en/pricing?ref=d1-fw-qs-0102) · [Remote MCP](https://everyinfra.com/en/mcp-server?ref=d1-fw-qs-0102)).
2. Export your key:

```bash
export EVERYINFRA_API_KEY="<your-everyinfra-api-key>"
# Optional: China mainland direct endpoint
# export EVERYINFRA_BASE_URL="https://api-cn.everyinfra.com"
```

## Quick Run

```bash
# LangChain: structured social data, web markdown loader, and per-platform video transcripts
python3 examples/agent-frameworks-quickstart/langchain_quickstart.py

# LlamaIndex: EveryInfraToolSpec for RAG & structured platform queries
python3 examples/agent-frameworks-quickstart/llamaindex_quickstart.py

# CrewAI: multi-agent research crew with EveryInfra tools
python3 examples/agent-frameworks-quickstart/crewai_quickstart.py

# OpenAI Agents SDK & PydanticAI: flat top-level tools with async httpx
python3 examples/agent-frameworks-quickstart/openai_pydantic_quickstart.py
```

## Prefer Zero-SDK Remote MCP?

Point any MCP-compatible host (Claude Code, Cursor, Codex, Windsurf, TRAE, DeepSeek Harness) straight at:

- **Global**: `https://api.everyinfra.com/mcp` (`10` live tools, free unauthenticated catalog discovery)
- **China Mainland Direct**: `https://api-cn.everyinfra.com/mcp`
