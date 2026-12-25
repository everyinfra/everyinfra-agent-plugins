"""EveryInfra Remote MCP Server + Anthropic Claude Agent SDK (Python)."""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Any, Dict, List, Optional

DEFAULT_MCP_URL = "https://api.everyinfra.com/mcp"
AUTH_GUIDE_URL = "https://everyinfra.com/auth.md"
PREPAID_URL = "https://everyinfra.com/en/prepaid?ref=d1-claude-sdk-b1"
COMPACT_CATALOG_URL = "https://api.everyinfra.com/api/v1/social/catalog?compact=1"


def build_everyinfra_mcp_server(
    api_key: Optional[str] = None,
    mcp_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Return a Streamable HTTP MCP server entry for ClaudeAgentOptions(mcp_servers=...)."""
    key = (api_key if api_key is not None else os.environ.get("EVERYINFRA_API_KEY", "")).strip()
    if not key:
        raise ValueError(
            "Missing EVERYINFRA_API_KEY. Get a no-signup Bearer key at "
            f"{PREPAID_URL}, read the agent key guide at {AUTH_GUIDE_URL}, "
            f"or browse the free compact catalog at {COMPACT_CATALOG_URL}."
        )
    url = (mcp_url or os.environ.get("EVERYINFRA_MCP_URL") or DEFAULT_MCP_URL).strip()
    return {
        "type": "http",
        "url": url,
        "headers": {
            "Authorization": f"Bearer {key}",
        },
    }


def build_agent_option_dict(
    api_key: Optional[str] = None,
    mcp_url: Optional[str] = None,
    max_turns: int = 8,
    allowed_tools: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Build keyword arguments compatible with claude_agent_sdk.ClaudeAgentOptions."""
    return {
        "mcp_servers": {
            "everyinfra": build_everyinfra_mcp_server(api_key=api_key, mcp_url=mcp_url),
        },
        "allowed_tools": allowed_tools or ["mcp__everyinfra__*"],
        "max_turns": max_turns,
    }


def build_firecrawl_migration_prompt(target_url: str) -> str:
    """Prompt guiding Claude Agent SDK to use EveryInfra read/map/crawl tools ($0.69/1K)."""
    clean_url = target_url.strip()
    if not clean_url.startswith(("http://", "https://")):
        raise ValueError("target_url must start with http:// or https://")
    return (
        f"Use the EveryInfra MCP search tools (`read`, `map`, `crawl`) to inspect {clean_url}. "
        "Return a structured JSON summary of key endpoints, pricing, and authentication steps."
    )


async def run_agent(prompt: str, query_fn: Any = None, options_cls: Any = None) -> List[Any]:
    """Execute a Claude Agent SDK query with EveryInfra MCP tools attached."""
    if query_fn is None or options_cls is None:
        from claude_agent_sdk import ClaudeAgentOptions, query  # type: ignore

        query_fn = query_fn or query
        options_cls = options_cls or ClaudeAgentOptions

    opts = options_cls(**build_agent_option_dict())
    messages: List[Any] = []
    async for msg in query_fn(prompt=prompt, options=opts):
        messages.append(msg)
    return messages


async def _cli() -> int:
    prompt = " ".join(sys.argv[1:]).strip() or (
        "Use EveryInfra MCP to compare top Reddit and Amazon discussions for portable espresso makers."
    )
    messages = await run_agent(prompt)
    for msg in messages:
        result = getattr(msg, "result", None) or (msg.get("result") if isinstance(msg, dict) else None)
        if result:
            print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_cli()))
