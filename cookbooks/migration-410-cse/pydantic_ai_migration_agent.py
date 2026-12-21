"""PydanticAI async drop-in migration agent tools for TwitterAPI.io (HTTP 410) & Google CSE (Jan 1, 2027 EOL)."""

from __future__ import annotations

import asyncio
import json
import os
import uuid
from dataclasses import dataclass
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import httpx
from pydantic_ai import Agent, RunContext

API_BASE = "https://api.everyinfra.com"
RETRYABLE = {429, 502, 503, 504}
RETRY_DELAYS = (1.5, 4.0, 10.0)


@dataclass
class EveryInfraMigrationDeps:
    api_key: str = ""
    base_url: str = API_BASE
    transport: Optional[httpx.AsyncBaseTransport] = None

    async def post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        key = self.api_key or os.environ.get("EVERYINFRA_API_KEY", "")
        if not key:
            raise ValueError("Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-mig-cook-b1")
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": f"paimig-{uuid.uuid4().hex[:16]}",
            "User-Agent": "everyinfra-pydanticai-migration/0.1.0",
        }
        async with httpx.AsyncClient(base_url=self.base_url.rstrip("/"), timeout=60.0, transport=self.transport) as client:
            for attempt in range(len(RETRY_DELAYS) + 1):
                res = await client.post(path, json=payload, headers=headers)
                if res.status_code in RETRYABLE and attempt < len(RETRY_DELAYS):
                    await asyncio.sleep(RETRY_DELAYS[attempt])
                    continue
                res.raise_for_status()
                return res.json() if res.text.strip() else {}
        raise RuntimeError("EveryInfra request failed after retries")


def create_migration_agent(model: Any = "openai:gpt-4o-mini") -> Agent[EveryInfraMigrationDeps, str]:
    """Create a PydanticAI Agent pre-wired with TwitterAPI.io 410 & Google CSE EOL drop-in tools."""
    agent: Agent[EveryInfraMigrationDeps, str] = Agent(
        model,
        deps_type=EveryInfraMigrationDeps,
        system_prompt="You are a live web & X (Twitter) research assistant backed by EveryInfra APIs.",
    )

    @agent.tool
    async def x_search_dropin(ctx: RunContext[EveryInfraMigrationDeps], keyword: str) -> str:
        """Use when replacing TwitterAPI.io advanced search (HTTP 410) with EveryInfra twitter/search ($0.79/1K)."""
        raw = await ctx.deps.post("/api/v1/social", {"platform": "twitter", "action": "search", "params": {"keyword": keyword}})
        rows = (raw.get("data") or {}).get("results") or raw.get("results") or []
        return json.dumps({"status": "success", "provider": "EveryInfra", "tweets": rows}, ensure_ascii=False)

    @agent.tool
    async def x_user_posts_dropin(ctx: RunContext[EveryInfraMigrationDeps], username: str) -> str:
        """Use when replacing TwitterAPI.io user timeline (HTTP 410) with EveryInfra twitter/user_posts ($0.56/1K)."""
        clean = username.lstrip("@").strip()
        raw = await ctx.deps.post("/api/v1/social", {"platform": "twitter", "action": "user_posts", "params": {"username": clean}})
        rows = (raw.get("data") or {}).get("results") or raw.get("results") or []
        return json.dumps({"status": "success", "username": clean, "tweets": rows}, ensure_ascii=False)

    @agent.tool
    async def google_cse_dropin(ctx: RunContext[EveryInfraMigrationDeps], query: str, num: int = 10) -> str:
        """Use when replacing Google Custom Search JSON API (Jan 1, 2027 EOL) with EveryInfra live web search ($0.69/1K)."""
        raw = await ctx.deps.post("/api/v1/search", {"tool": "web", "params": {"q": query, "num": max(1, min(20, num))}})
        rows = (raw.get("data") or {}).get("results") or raw.get("results") or []
        items = [
            {
                "kind": "customsearch#result",
                "title": r.get("title") or "",
                "link": r.get("url") or r.get("link") or "",
                "displayLink": urlparse(r.get("url") or r.get("link") or "").netloc,
                "snippet": r.get("snippet") or r.get("description") or "",
            }
            for r in rows
        ]
        return json.dumps({"kind": "customsearch#search", "items": items}, ensure_ascii=False)

    return agent
