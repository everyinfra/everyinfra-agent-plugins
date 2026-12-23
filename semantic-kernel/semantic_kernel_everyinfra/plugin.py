"""Microsoft Semantic Kernel (`@kernel_function`) plugin for EveryInfra.

Provides 5 async kernel functions covering 156 platforms (1,595 structured
public data APIs), 17 live web search & Markdown crawl tools ($0.69/1K; drop-in
replacement for Google Custom Search JSON API), and 9 platform-native video
transcript endpoints ($0.56/1K captions, $2.50/1K min long-video ASR).
"""

from __future__ import annotations

import asyncio
import json
import os
import time
import urllib.parse
import uuid
from typing import Annotated, Any, Dict, Optional

import httpx
from semantic_kernel.functions import kernel_function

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


class EveryInfraPlugin:
    """Semantic Kernel plugin exposing EveryInfra structured data, search & transcript APIs."""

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
                "Missing EVERYINFRA_API_KEY. Create an API key at https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-sk&arm=b1&ui_locales=en"
            )
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "semantic-kernel-everyinfra/0.1.0",
        }
        if idem_key:
            headers["Idempotency-Key"] = idem_key
        return headers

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

    async def _request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        idem = f"sk-{uuid.uuid4().hex[:16]}" if method.upper() == "POST" else None
        async with httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=self._transport,
        ) as client:
            resp = await self._send_with_retry(client, method, path, body, idem)
            job_id = resp.get("job_id") or (
                resp.get("data", {}).get("job_id") if isinstance(resp.get("data"), dict) else None
            )
            status = str(
                resp.get("status")
                or (resp.get("data", {}).get("status") if isinstance(resp.get("data"), dict) else "")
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
                raise TimeoutError(f"EveryInfra async job '{job_id}' timed out")
            return resp

    @kernel_function(
        name="web_search",
        description="Use when you need live web, news, forum, academic, or shopping search results ($0.69/1K; drop-in replacement for Google Custom Search JSON API).",
    )
    async def web_search(
        self,
        query: Annotated[str, "Search query string."],
        tool: Annotated[str, "Search tool: web, news, forum, scholar, shopping, semantic, deep, crosscheck."] = "web",
        num: Annotated[int, "Maximum results to return (1-20)."] = 10,
    ) -> str:
        out = await self._request("POST", "/api/v1/search", {"tool": tool, "params": {"q": query, "num": num}})
        return json.dumps(out, ensure_ascii=False)

    @kernel_function(
        name="web_reader",
        description="Use when you need clean Markdown from a webpage URL ('read'), sitemap discovery ('map'), or multi-page crawling ('crawl').",
    )
    async def web_reader(
        self,
        url: Annotated[str, "Full webpage URL to read, map, or crawl."],
        mode: Annotated[str, "Mode: 'read', 'map', or 'crawl'."] = "read",
    ) -> str:
        param_key = "target" if mode == "crawl" else "url"
        out = await self._request("POST", "/api/v1/search", {"tool": mode, "params": {param_key: url}})
        return json.dumps(out, ensure_ascii=False)

    @kernel_function(
        name="social_data",
        description="Use when you need structured public data across 156 platforms (1,595 APIs incl. TikTok, YouTube, Instagram, Amazon, LinkedIn, Xiaohongshu, Pinduoduo).",
    )
    async def social_data(
        self,
        platform: Annotated[str, "Platform ID (e.g. tiktok, youtube, instagram, amazon, linkedin, xiaohongshu, pinduoduo)."],
        action: Annotated[str, "Action ID (e.g. search, profile, comments, reviews, shop_products)."],
        keyword: Annotated[str, "Optional keyword for search actions."] = "",
        url: Annotated[str, "Optional item or profile URL."] = "",
        extra_params_json: Annotated[str, "Optional JSON object string for extra endpoint parameters."] = "",
    ) -> str:
        params: Dict[str, Any] = {}
        if extra_params_json:
            parsed = json.loads(extra_params_json)
            if isinstance(parsed, dict):
                params.update(parsed)
        if keyword:
            params.setdefault("keyword", keyword)
        if url:
            params.setdefault("url", url)
        out = await self._request("POST", "/api/v1/social", {"platform": platform, "action": action, "params": params})
        return json.dumps(out, ensure_ascii=False)

    @kernel_function(
        name="video_transcript",
        description="Use when you need platform-native video transcripts ($0.56/1K captions; $2.50/1K min ASR) from youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku.",
    )
    async def video_transcript(
        self,
        platform: Annotated[str, "Video platform ID (youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, youku)."],
        url: Annotated[str, "Full public video or post URL."],
    ) -> str:
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_ACTIONS:
            raise ValueError(f"Unsupported transcript platform '{platform}'. Supported: {', '.join(sorted(TRANSCRIPT_ACTIONS))}")
        out = await self._request(
            "POST",
            "/api/v1/social",
            {"platform": plat, "action": TRANSCRIPT_ACTIONS[plat], "params": {"url": url}},
        )
        return json.dumps(out, ensure_ascii=False)

    @kernel_function(
        name="xiaohongshu_search",
        description="Use when you need cookie-free Xiaohongshu (RedNote) public notes, engagement counts, and creator metadata.",
    )
    async def xiaohongshu_search(
        self,
        keyword: Annotated[str, "Search keyword for Xiaohongshu notes or brands."],
        sort: Annotated[str, "Sort order: general, popularity_descending, or time_descending."] = "general",
        page: Annotated[int, "Pagination index starting at 1."] = 1,
    ) -> str:
        out = await self._request(
            "POST",
            "/api/v1/social",
            {"platform": "xiaohongshu", "action": "search", "params": {"keyword": keyword, "sort": sort, "page": page}},
        )
        return json.dumps(out, ensure_ascii=False)
