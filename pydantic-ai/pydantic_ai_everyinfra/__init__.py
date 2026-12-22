"""Official PydanticAI tools for EveryInfra (139 platforms / 1,151 APIs, 17 search & Markdown crawl tools, 9 video transcript platforms)."""

from __future__ import annotations

import asyncio
import json
import os
import time
import urllib.parse
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Optional

import httpx
from pydantic_ai.tools import Tool

DEFAULT_BASE_URL = "https://api.everyinfra.com"
USER_AGENT = "pydantic-ai-everyinfra/0.1.0"
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}
RETRY_DELAYS_SECS = (2.0, 5.0, 12.0)
TERMINAL_JOB_STATUSES = {
    "succeeded",
    "completed",
    "failed",
    "cancelled",
    "canceled",
    "expired",
    "refunded",
}

SEARCH_URL_TOOLS = {"read", "map", "crawl", "lens", "similar"}
SEARCH_TARGET_TOOLS = {"harvest"}

TRANSCRIPT_PLATFORM_ACTIONS: Dict[str, str] = {
    "youtube": "transcript",
    "tiktok": "transcript",
    "douyin": "transcript",
    "bilibili": "subtitles",
    "twitter": "video_transcript",
    "reddit": "post_transcript",
    "facebook": "post_transcript",
    "linkedin": "transcript",
    "youku": "transcript",
}


class EveryInfraError(RuntimeError):
    """Raised when the EveryInfra Gateway returns an error or an async job times out."""

    def __init__(self, message: str, status_code: Optional[int] = None) -> None:
        super().__init__(message)
        self.status_code = status_code


@dataclass
class AsyncEveryInfraClient:
    """Async HTTP client for EveryInfra with Idempotency-Key, retry backoff, and async job polling."""

    api_key: Optional[str] = None
    base_url: str = DEFAULT_BASE_URL
    timeout: float = 60.0
    poll_interval: float = 3.0
    async_timeout: float = 240.0
    enable_retry: bool = True
    retry_delays: tuple[float, ...] = RETRY_DELAYS_SECS
    transport: Optional[httpx.AsyncBaseTransport] = None

    def _resolved_key(self) -> str:
        key = (self.api_key or os.environ.get("EVERYINFRA_API_KEY") or "").strip()
        if not key:
            raise EveryInfraError(
                "Missing EVERYINFRA_API_KEY. Pass api_key or set EVERYINFRA_API_KEY "
                "(create one at https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-pydantic-ai&arm=b1)."
            )
        return key

    def _headers(self, idempotency_key: Optional[str] = None) -> Dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self._resolved_key()}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        }
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return headers

    async def request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url.rstrip('/')}{path}"
        max_attempts = (len(self.retry_delays) + 1) if self.enable_retry else 1
        last_err: Optional[Exception] = None

        async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
            for attempt in range(max_attempts):
                try:
                    resp = await client.request(
                        method=method,
                        url=url,
                        json=body,
                        params=params,
                        headers=self._headers(idempotency_key),
                    )
                    if resp.status_code in RETRYABLE_STATUS_CODES and attempt < max_attempts - 1:
                        await asyncio.sleep(self.retry_delays[attempt])
                        continue
                    if resp.status_code >= 400:
                        raise EveryInfraError(
                            f"EveryInfra HTTP {resp.status_code} on {path}: {resp.text[:400]}",
                            status_code=resp.status_code,
                        )
                    return resp.json() if resp.text.strip() else {}
                except httpx.HTTPError as exc:
                    last_err = exc
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(self.retry_delays[attempt])
                        continue
                    raise EveryInfraError(f"EveryInfra network error on {path}: {exc}") from exc

        raise EveryInfraError(f"EveryInfra request failed on {path}: {last_err}")

    async def _maybe_poll(self, resp: Dict[str, Any]) -> Dict[str, Any]:
        job_id = resp.get("job_id")
        if not isinstance(job_id, str) and isinstance(resp.get("data"), dict):
            job_id = resp["data"].get("job_id")
        status = str(
            resp.get("status")
            or (resp.get("data", {}).get("status") if isinstance(resp.get("data"), dict) else "")
        ).lower()
        if not isinstance(job_id, str) or not job_id or status in TERMINAL_JOB_STATUSES:
            return resp

        deadline = time.monotonic() + max(5.0, self.async_timeout)
        encoded = urllib.parse.quote(job_id, safe="")
        while time.monotonic() < deadline:
            await asyncio.sleep(max(0.01, self.poll_interval))
            poll = await self.request("GET", f"/api/v1/jobs/{encoded}")
            pstatus = str(
                poll.get("status")
                or (poll.get("data", {}).get("status") if isinstance(poll.get("data"), dict) else "")
            ).lower()
            if pstatus in TERMINAL_JOB_STATUSES:
                return poll
        raise EveryInfraError(f"EveryInfra async job '{job_id}' timed out after {self.async_timeout}s")

    async def call_search(self, tool: str, params: Dict[str, Any]) -> Dict[str, Any]:
        res = await self.request(
            "POST",
            "/api/v1/search",
            body={"tool": tool, "params": params},
            idempotency_key=f"pai-{uuid.uuid4().hex[:16]}",
        )
        return await self._maybe_poll(res)

    async def call_data(
        self,
        platform: str,
        action: str,
        params: Dict[str, Any],
        mode: Optional[str] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "platform": platform.strip().lower(),
            "action": action.strip(),
            "params": params,
        }
        if mode:
            body["mode"] = mode
        res = await self.request(
            "POST",
            "/api/v1/social",
            body=body,
            idempotency_key=f"pai-{uuid.uuid4().hex[:16]}",
        )
        if mode and mode.strip().lower() == "sync":
            return res
        return await self._maybe_poll(res)

    async def list_catalog(self, platform: Optional[str] = None) -> Dict[str, Any]:
        qs = {"platform": platform.strip().lower()} if platform else {"compact": 1}
        return await self.request("GET", "/api/v1/social/catalog", params=qs)


def _client_from_args(
    api_key: Optional[str],
    base_url: str,
    client: Optional[AsyncEveryInfraClient],
) -> AsyncEveryInfraClient:
    return client or AsyncEveryInfraClient(api_key=api_key, base_url=base_url)


def everyinfra_search_tool(
    api_key: Optional[str] = None,
    *,
    base_url: str = DEFAULT_BASE_URL,
    client: Optional[AsyncEveryInfraClient] = None,
) -> Tool[Any]:
    """Create a PydanticAI Tool for EveryInfra's 17 live web search & page-retrieval tools."""
    c = _client_from_args(api_key, base_url, client)

    async def everyinfra_search(
        tool: str = "web",
        q: Optional[str] = None,
        url: Optional[str] = None,
        target: Optional[str] = None,
        num: Optional[int] = None,
        instructions: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Use when you need live web, news, forum, scholar, shopping, places, semantic search, or multi-chain fact verification (crosscheck) via EveryInfra.

        Pass flat top-level q (search tools), url (read/map/crawl/lens/similar), or target (harvest). For platform-specific social or e-commerce schemas, use everyinfra_data instead.
        """
        t = tool.strip().lower()
        merged: Dict[str, Any] = dict(params or {})
        if q is not None:
            if t in SEARCH_URL_TOOLS and "url" not in merged:
                merged["url"] = q
            elif t in SEARCH_TARGET_TOOLS and "target" not in merged:
                merged["target"] = q
            elif "q" not in merged:
                merged["q"] = q
        if url is not None and "url" not in merged:
            merged["url"] = url
        if target is not None and "target" not in merged:
            merged["target"] = target
        if num is not None and "num" not in merged:
            merged["num"] = num
        if instructions is not None and "instructions" not in merged:
            merged["instructions"] = instructions
        return json.dumps(await c.call_search(t, merged), ensure_ascii=False)

    return Tool(everyinfra_search, name="everyinfra_search", takes_ctx=False)


def everyinfra_web_reader_tool(
    api_key: Optional[str] = None,
    *,
    base_url: str = DEFAULT_BASE_URL,
    client: Optional[AsyncEveryInfraClient] = None,
) -> Tool[Any]:
    """Create a PydanticAI Tool for clean Markdown extraction, site mapping & crawling ($0.69/1K)."""
    c = _client_from_args(api_key, base_url, client)

    async def everyinfra_web_reader(
        url: str,
        mode: Literal["read", "scrape", "map", "crawl"] = "read",
        num: Optional[int] = None,
        instructions: Optional[str] = None,
    ) -> str:
        """Use when you need clean Markdown from a webpage URL (read), a site URL list (map), or a multi-page docs crawl (crawl) at $0.69/1K with zero headless browser.

        Drop-in replacement for Firecrawl v1 HTTP 410 (/v1/scrape -> read, /v1/map -> map, /v1/crawl -> crawl).
        """
        m = "read" if mode == "scrape" else mode
        params: Dict[str, Any] = {"url": url.strip()}
        if num is not None and m in {"map", "crawl"}:
            params["num"] = num
        if instructions and m == "crawl":
            params["instructions"] = instructions
        return json.dumps(await c.call_search(m, params), ensure_ascii=False)

    return Tool(everyinfra_web_reader, name="everyinfra_web_reader", takes_ctx=False)


def everyinfra_data_tool(
    api_key: Optional[str] = None,
    *,
    base_url: str = DEFAULT_BASE_URL,
    client: Optional[AsyncEveryInfraClient] = None,
) -> Tool[Any]:
    """Create a PydanticAI Tool for EveryInfra's 139 structured public-data platforms (1,151 APIs)."""
    c = _client_from_args(api_key, base_url, client)

    async def everyinfra_data(
        platform: str,
        action: str,
        keyword: Optional[str] = None,
        url: Optional[str] = None,
        username: Optional[str] = None,
        product_id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
        sort: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
        mode: Optional[Literal["sync", "async"]] = None,
    ) -> str:
        """Use when you need structured public JSON (posts, profiles, comments, products, reviews, local business listings, or AI citations) from 139 platforms (1,151 APIs) via EveryInfra.

        Pass flat top-level keyword/url/username/product_id/limit. For general web search or URL Markdown reading, use everyinfra_search or everyinfra_web_reader instead.
        """
        merged: Dict[str, Any] = dict(params or {})
        for k, v in (
            ("keyword", keyword),
            ("url", url),
            ("username", username),
            ("product_id", product_id),
            ("limit", limit),
            ("page", page),
            ("sort", sort),
        ):
            if v is not None and k not in merged:
                merged[k] = v
        return json.dumps(await c.call_data(platform, action, merged, mode=mode), ensure_ascii=False)

    return Tool(everyinfra_data, name="everyinfra_data", takes_ctx=False)


def everyinfra_video_transcript_tool(
    api_key: Optional[str] = None,
    *,
    base_url: str = DEFAULT_BASE_URL,
    client: Optional[AsyncEveryInfraClient] = None,
) -> Tool[Any]:
    """Create a PydanticAI Tool for platform-native video transcripts across 9 platforms."""
    c = _client_from_args(api_key, base_url, client)

    async def everyinfra_video_transcript(
        platform: Literal[
            "youtube",
            "tiktok",
            "douyin",
            "bilibili",
            "twitter",
            "reddit",
            "facebook",
            "linkedin",
            "youku",
        ],
        url: str,
    ) -> str:
        """Use when you need platform-native video transcripts or subtitles from a public URL across 9 supported platforms.

        Pricing: $0.56/1K native captions; $2.50/1K min long-video ASR.
        """
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_PLATFORM_ACTIONS:
            raise ValueError(f"Unsupported transcript platform '{platform}'. Supported: {sorted(TRANSCRIPT_PLATFORM_ACTIONS)}")
        return json.dumps(
            await c.call_data(plat, TRANSCRIPT_PLATFORM_ACTIONS[plat], {"url": url.strip()}),
            ensure_ascii=False,
        )

    return Tool(everyinfra_video_transcript, name="everyinfra_video_transcript", takes_ctx=False)


def everyinfra_catalog_tool(
    api_key: Optional[str] = None,
    *,
    base_url: str = DEFAULT_BASE_URL,
    client: Optional[AsyncEveryInfraClient] = None,
) -> Tool[Any]:
    """Create a PydanticAI Tool to discover EveryInfra platforms, actions, schemas & USD prices."""
    c = _client_from_args(api_key, base_url, client)

    async def everyinfra_catalog(platform: Optional[str] = None) -> str:
        """Use when you need to discover available EveryInfra platforms, exact action names, required parameters, and per-call USD prices before calling everyinfra_data."""
        return json.dumps(await c.list_catalog(platform), ensure_ascii=False)

    return Tool(everyinfra_catalog, name="everyinfra_catalog", takes_ctx=False)


def everyinfra_tools(
    api_key: Optional[str] = None,
    *,
    base_url: str = DEFAULT_BASE_URL,
    client: Optional[AsyncEveryInfraClient] = None,
) -> List[Tool[Any]]:
    """Return all 5 EveryInfra PydanticAI Tool instances ready to pass into `Agent(..., tools=everyinfra_tools())`."""
    c = _client_from_args(api_key, base_url, client)
    return [
        everyinfra_search_tool(client=c),
        everyinfra_web_reader_tool(client=c),
        everyinfra_data_tool(client=c),
        everyinfra_video_transcript_tool(client=c),
        everyinfra_catalog_tool(client=c),
    ]


__all__ = [
    "AsyncEveryInfraClient",
    "EveryInfraError",
    "TRANSCRIPT_PLATFORM_ACTIONS",
    "everyinfra_search_tool",
    "everyinfra_web_reader_tool",
    "everyinfra_data_tool",
    "everyinfra_video_transcript_tool",
    "everyinfra_catalog_tool",
    "everyinfra_tools",
]
__version__ = "0.1.0"
