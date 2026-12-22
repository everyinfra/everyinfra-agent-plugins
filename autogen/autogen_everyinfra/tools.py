"""Microsoft AutoGen (`autogen-core`) async FunctionTools for EveryInfra.

Covers 139 platforms (1,151 structured public data APIs), 17 live web search &
Markdown crawl tools ($0.69/1K, drop-in replacement for Google Custom Search
JSON API), and 9 platform-native video transcript endpoints ($0.56/1K captions,
$2.50/1K min long-video ASR).
"""

from __future__ import annotations

import asyncio
import json
import os
import time
import urllib.parse
import uuid
from typing import Annotated, Any, Dict, List, Optional

import httpx
from autogen_core.tools import FunctionTool

DEFAULT_BASE_URL = "https://api.everyinfra.com"
RETRYABLE_STATUSES = {429, 502, 503, 504}
RETRY_DELAYS = (2.0, 5.0, 12.0)
IN_PROGRESS_STATUSES = {"queued", "pending", "running", "in_progress", "processing"}

TRANSCRIPT_ACTIONS: Dict[str, str] = {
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


class EveryInfraAutoGenClient:
    """Async httpx client with Idempotency-Key, retry backoff, and async job polling."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        poll_interval: float = 3.0,
        poll_timeout: float = 240.0,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        self.api_key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.poll_interval = poll_interval
        self.poll_timeout = poll_timeout
        self._transport = transport

    def _headers(self, idem_key: Optional[str] = None) -> Dict[str, str]:
        key = self.api_key or os.environ.get("EVERYINFRA_API_KEY", "")
        if not key:
            raise ValueError(
                "Missing EVERYINFRA_API_KEY. Create an API key at https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-autogen&arm=b1"
            )
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "autogen-everyinfra/0.1.0",
        }
        if idem_key:
            headers["Idempotency-Key"] = idem_key
        return headers

    async def request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        auto_poll: bool = True,
    ) -> Dict[str, Any]:
        idem = f"ag-{uuid.uuid4().hex[:16]}" if method.upper() == "POST" else None
        async with httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=self._transport,
        ) as client:
            resp_data = await self._send_with_retry(client, method, path, body, idem)
            if not auto_poll:
                return resp_data

            job_id = resp_data.get("job_id") or (
                resp_data.get("data", {}).get("job_id")
                if isinstance(resp_data.get("data"), dict)
                else None
            )
            status = str(
                resp_data.get("status")
                or (
                    resp_data.get("data", {}).get("status")
                    if isinstance(resp_data.get("data"), dict)
                    else ""
                )
            ).lower()
            if isinstance(job_id, str) and job_id and (not status or status in IN_PROGRESS_STATUSES):
                deadline = time.monotonic() + self.poll_timeout
                encoded = urllib.parse.quote(job_id, safe="")
                while time.monotonic() < deadline:
                    await asyncio.sleep(self.poll_interval)
                    poll = await self._send_with_retry(client, "GET", f"/api/v1/jobs/{encoded}", None, None)
                    pstatus = str(
                        poll.get("status")
                        or (poll.get("data", {}).get("status") if isinstance(poll.get("data"), dict) else "")
                    ).lower()
                    if pstatus and pstatus not in IN_PROGRESS_STATUSES:
                        return poll
                raise TimeoutError(f"EveryInfra async job '{job_id}' timed out after {self.poll_timeout}s")
            return resp_data

    async def _send_with_retry(
        self,
        client: httpx.AsyncClient,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]],
        idem: Optional[str],
    ) -> Dict[str, Any]:
        last_exc: Optional[Exception] = None
        for attempt in range(len(RETRY_DELAYS) + 1):
            try:
                res = await client.request(method, path, json=body, headers=self._headers(idem))
                if res.status_code in RETRYABLE_STATUSES and attempt < len(RETRY_DELAYS):
                    await asyncio.sleep(RETRY_DELAYS[attempt])
                    continue
                res.raise_for_status()
                return res.json() if res.text.strip() else {}
            except httpx.HTTPStatusError as exc:
                last_exc = exc
                if exc.response.status_code in RETRYABLE_STATUSES and attempt < len(RETRY_DELAYS):
                    await asyncio.sleep(RETRY_DELAYS[attempt])
                    continue
                raise RuntimeError(
                    f"EveryInfra HTTP {exc.response.status_code}: {exc.response.text[:300]}"
                ) from exc
            except (httpx.TransportError, TimeoutError) as exc:
                last_exc = exc
                if attempt < len(RETRY_DELAYS):
                    await asyncio.sleep(RETRY_DELAYS[attempt])
                    continue
                raise RuntimeError(f"EveryInfra network error: {exc}") from exc
        raise RuntimeError(f"EveryInfra request failed: {last_exc}")


def create_everyinfra_autogen_tools(
    api_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    client: Optional[EveryInfraAutoGenClient] = None,
) -> List[FunctionTool]:
    """Return 5 ready-to-register AutoGen FunctionTools with flat R1 parameters."""
    ei = client or EveryInfraAutoGenClient(api_key=api_key, base_url=base_url)

    async def everyinfra_web_search(
        query: Annotated[str, "Search query string (e.g. 'AI agent pricing benchmarks 2026')."],
        tool: Annotated[str, "Search engine tool: web, news, forum, scholar, shopping, semantic, deep, crosscheck."] = "web",
        num: Annotated[int, "Maximum results to return (1-20)."] = 10,
    ) -> str:
        """Use when an agent needs live web, news, forum, academic, or shopping search results ($0.69/1K; drop-in replacement for Google Custom Search JSON API)."""
        out = await ei.request("POST", "/api/v1/search", {"tool": tool, "params": {"q": query, "num": num}})
        return json.dumps(out, ensure_ascii=False)

    async def everyinfra_web_reader(
        url: Annotated[str, "Full webpage URL to read as clean Markdown, map sitemap links, or crawl."],
        mode: Annotated[str, "Retrieval mode: 'read' (single page Markdown), 'map' (discover URLs), or 'crawl' (multi-page)."] = "read",
    ) -> str:
        """Use when an agent needs clean LLM-ready Markdown from a webpage, sitemap URL discovery, or multi-page crawling."""
        param_key = "target" if mode == "crawl" else "url"
        out = await ei.request("POST", "/api/v1/search", {"tool": mode, "params": {param_key: url}})
        return json.dumps(out, ensure_ascii=False)

    async def everyinfra_social_data(
        platform: Annotated[str, "Platform ID from EveryInfra's 139 platforms (e.g. tiktok, youtube, instagram, amazon, linkedin, reddit, douyin, xiaohongshu, pinduoduo)."],
        action: Annotated[str, "Action ID on that platform (e.g. search, profile, comments, reviews, shop_products)."],
        keyword: Annotated[Optional[str], "Optional keyword for search actions."] = None,
        url: Annotated[Optional[str], "Optional item/post/profile URL."] = None,
        extra_params_json: Annotated[Optional[str], "Optional JSON object string for additional endpoint parameters."] = None,
    ) -> str:
        """Use when an agent needs structured public data from any of 139 platforms (1,151 APIs) without cookies or browser scraping."""
        params: Dict[str, Any] = {}
        if extra_params_json:
            parsed = json.loads(extra_params_json)
            if isinstance(parsed, dict):
                params.update(parsed)
        if keyword is not None:
            params.setdefault("keyword", keyword)
        if url is not None:
            params.setdefault("url", url)
        out = await ei.request("POST", "/api/v1/social", {"platform": platform, "action": action, "params": params})
        return json.dumps(out, ensure_ascii=False)

    async def everyinfra_video_transcript(
        platform: Annotated[str, "Video platform: youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku."],
        url: Annotated[str, "Full public video or post URL to extract native captions or ASR transcript from."],
    ) -> str:
        """Use when an agent needs timestamped video captions ($0.56/1K) or long-video ASR ($2.50/1K min) from a specific video platform."""
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_ACTIONS:
            raise ValueError(f"Unsupported transcript platform '{platform}'. Supported: {', '.join(sorted(TRANSCRIPT_ACTIONS))}")
        out = await ei.request(
            "POST",
            "/api/v1/social",
            {"platform": plat, "action": TRANSCRIPT_ACTIONS[plat], "params": {"url": url}},
        )
        return json.dumps(out, ensure_ascii=False)

    async def everyinfra_xiaohongshu_search(
        keyword: Annotated[str, "Search keyword for Xiaohongshu (RedNote) notes, brands, or creators."],
        sort: Annotated[str, "Sort order: general, popularity_descending, or time_descending."] = "general",
        page: Annotated[int, "Pagination index starting at 1."] = 1,
    ) -> str:
        """Use when an agent needs cookie-free Xiaohongshu (RedNote) public notes, engagement counts, and creator metadata."""
        out = await ei.request(
            "POST",
            "/api/v1/social",
            {"platform": "xiaohongshu", "action": "search", "params": {"keyword": keyword, "sort": sort, "page": page}},
        )
        return json.dumps(out, ensure_ascii=False)

    return [
        FunctionTool(
            everyinfra_web_search,
            description="Use when you need live web, news, forum, academic, or shopping search results ($0.69/1K; Google Custom Search JSON API replacement).",
        ),
        FunctionTool(
            everyinfra_web_reader,
            description="Use when you need clean Markdown from a webpage URL, sitemap URL discovery ('map'), or multi-page crawling ('crawl').",
        ),
        FunctionTool(
            everyinfra_social_data,
            description="Use when you need structured public data across 139 platforms (1,151 APIs incl. TikTok, YouTube, Instagram, Amazon, LinkedIn, Xiaohongshu, Pinduoduo).",
        ),
        FunctionTool(
            everyinfra_video_transcript,
            description="Use when you need platform-native video transcripts from youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku.",
        ),
        FunctionTool(
            everyinfra_xiaohongshu_search,
            description="Use when you need cookie-free Xiaohongshu (RedNote) public note search, engagement counts, and creator metadata.",
        ),
    ]
