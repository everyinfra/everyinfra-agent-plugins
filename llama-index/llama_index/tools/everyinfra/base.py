"""LlamaIndex ToolSpec for EveryInfra structured public data, Xiaohongshu, video transcripts & web search."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, List, Optional

from llama_index.core.tools.tool_spec.base import BaseToolSpec

DEFAULT_BASE_URL = "https://api.everyinfra.com"
USER_AGENT = "llama-index-tools-everyinfra/0.1.3"
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}
RETRY_DELAYS_SECS = (2.0, 5.0, 12.0)
TERMINAL_JOB_STATUSES = {
    "succeeded",
    "failed",
    "cancelled",
    "canceled",
    "expired",
    "refunded",
}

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

XIAOHONGSHU_SCENARIOS = {
    "search",
    "comments_batch",
    "pgy_content_square",
    "product_search",
    "search_users",
    "reviews",
}

PINDUODUO_SCENARIOS = {
    "search",
    "reviews",
    "subsidy_check",
    "shop_info",
    "shop_products",
    "trending_searches",
}


class EveryInfraToolSpec(BaseToolSpec):
    """EveryInfra ToolSpec for LlamaIndex agents and workflows.

    Covers 184 platforms (1,914 structured data APIs), Firecrawl v1 410 drop-in web_crawl (read/map/crawl at $0.69/1K),
    Xiaohongshu & Pinduoduo sync suites, 9 platform-native video transcript endpoints, and 17 live web search tools.
    """

    spec_functions = [
        "call_platform_data",
        "xiaohongshu_workflow",
        "pinduoduo_workflow",
        "extract_video_transcript",
        "web_crawl",
        "web_search",
    ]

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        poll_interval: float = 3.0,
        async_timeout: float = 240.0,
        enable_retry: bool = True,
    ) -> None:
        self.api_key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.poll_interval = poll_interval
        self.async_timeout = async_timeout
        self.enable_retry = enable_retry

    def _request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not self.api_key:
            raise RuntimeError(
                "Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-r1-sdk-b1"
            )
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        }
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        data = json.dumps(body).encode("utf-8") if body is not None else None
        max_attempts = (len(RETRY_DELAYS_SECS) + 1) if self.enable_retry else 1
        last_err: Optional[Exception] = None
        for attempt in range(max_attempts):
            req = urllib.request.Request(
                f"{self.base_url}{path}", data=data, headers=headers, method=method
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                    return json.loads(raw) if raw.strip() else {}
            except urllib.error.HTTPError as exc:
                last_err = exc
                if exc.code in RETRYABLE_STATUS_CODES and attempt < max_attempts - 1:
                    time.sleep(RETRY_DELAYS_SECS[attempt])
                    continue
                detail = exc.read().decode("utf-8", errors="replace")[:400]
                raise RuntimeError(f"EveryInfra HTTP {exc.code} on {path}: {detail}") from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_err = exc
                if attempt < max_attempts - 1:
                    time.sleep(RETRY_DELAYS_SECS[attempt])
                    continue
                raise RuntimeError(f"EveryInfra network error on {path}: {exc}") from exc
        raise RuntimeError(f"EveryInfra request failed: {last_err}")

    def _maybe_poll(self, resp: Dict[str, Any]) -> Dict[str, Any]:
        job_id = resp.get("job_id")
        if not isinstance(job_id, str) and isinstance(resp.get("data"), dict):
            job_id = resp["data"].get("job_id")
        status = str(
            resp.get("status")
            or (resp.get("data", {}).get("status") if isinstance(resp.get("data"), dict) else "")
        ).lower()
        if not isinstance(job_id, str) or not job_id or status in TERMINAL_JOB_STATUSES:
            return resp
        deadline = time.monotonic() + max(10.0, self.async_timeout)
        encoded = urllib.parse.quote(job_id, safe="")
        while time.monotonic() < deadline:
            time.sleep(max(0.5, self.poll_interval))
            poll = self._request("GET", f"/api/v1/jobs/{encoded}")
            pstatus = str(
                poll.get("status")
                or (poll.get("data", {}).get("status") if isinstance(poll.get("data"), dict) else "")
            ).lower()
            if pstatus in TERMINAL_JOB_STATUSES:
                return poll
        raise RuntimeError(f"EveryInfra async job '{job_id}' timed out after {self.async_timeout}s")

    def call_platform_data(
        self,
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
        mode: Optional[str] = None,
    ) -> str:
        """Use when you need structured public data (posts, profiles, comments, products, reviews, or AI citations) from 184 platforms (1,914 APIs) via EveryInfra.

        Pass flat top-level keyword/url/username/product_id/limit (or extra params dict). For general web search or URL Markdown crawling, use web_search or web_crawl instead.

        Args:
            platform: Platform ID (e.g. xiaohongshu, douyin, tiktok, youtube, amazon, shopee, google_maps_reviews, chatgpt).
            action: Action ID (e.g. search, comments_batch, pgy_content_square, shop_search, reviews, answer).
            keyword: Top-level search keyword (flattened alias for params['keyword']).
            url: Top-level target URL (flattened alias for params['url']).
            username: Top-level public handle without @ (flattened alias for params['username']).
            product_id: Top-level product ID (flattened alias for params['product_id']).
            limit: Optional max results.
            page: Optional page index.
            sort: Optional sort order.
            params: Optional extra parameter dict merged with top-level fields.
            mode: Optional 'sync' or 'async'. Async jobs are polled automatically.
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
        body: Dict[str, Any] = {"platform": platform, "action": action, "params": merged}
        if mode:
            body["mode"] = mode
        resp = self._request(
            "POST",
            "/api/v1/social",
            body=body,
            idempotency_key=f"li-{uuid.uuid4().hex[:16]}",
        )
        return json.dumps(self._maybe_poll(resp), ensure_ascii=False)

    def xiaohongshu_workflow(
        self,
        scenario: str = "search",
        keyword: Optional[str] = None,
        urls: Optional[List[str]] = None,
        product_id: Optional[str] = None,
    ) -> str:
        """Use when you need structured Xiaohongshu (RedNote) data without cookies or browser.

        20 sync endpoints at $5.56/1K + Pugongying creator square (pgy_content_square) at $16.00/1K.
        Docs: https://everyinfra.com/en/xiaohongshu-api?ref=d1-r1-sdk-b1

        Args:
            scenario: One of search, comments_batch, pgy_content_square, product_search, search_users, reviews.
            keyword: Search keyword for search, pgy_content_square, product_search, or search_users.
            urls: List of Xiaohongshu note URLs for comments_batch.
            product_id: Xiaohongshu product_id for reviews.
        """
        act = scenario.strip()
        if act not in XIAOHONGSHU_SCENARIOS:
            raise ValueError(f"Unsupported Xiaohongshu scenario '{scenario}'. Allowed: {sorted(XIAOHONGSHU_SCENARIOS)}")
        params: Dict[str, Any] = {}
        if act == "comments_batch":
            params["urls"] = urls or []
        elif act == "reviews":
            params["product_id"] = product_id or ""
        else:
            params["keyword"] = keyword or ""
        return self.call_platform_data("xiaohongshu", act, params=params)

    def pinduoduo_workflow(
        self,
        scenario: str = "search",
        keyword: Optional[str] = None,
        product_id: Optional[str] = None,
        product_ids: Optional[List[str]] = None,
        shop_id: Optional[str] = None,
    ) -> str:
        """Use when you need structured Pinduoduo (拼多多) e-commerce data without cookies.

        Endpoints: search ($5.56/1K), reviews ($16.67/1K), 10B Subsidy check (subsidy_check, $6.00/1K),
        shop_info & shop_products ($6.00/1K), trending_searches ($3.00/1K).
        Docs: https://everyinfra.com/en/pinduoduo-api?ref=d1-r1-sdk-b1
        """
        act = scenario.strip()
        if act not in PINDUODUO_SCENARIOS:
            raise ValueError(f"Unsupported Pinduoduo scenario '{scenario}'. Allowed: {sorted(PINDUODUO_SCENARIOS)}")
        params: Dict[str, Any] = {}
        if act == "search":
            params["keyword"] = keyword or ""
        elif act == "reviews":
            params["product_id"] = product_id or ""
        elif act == "subsidy_check":
            params["product_ids"] = product_ids or []
        elif act in {"shop_info", "shop_products"}:
            params["shop_id"] = shop_id or ""
        return self.call_platform_data("pinduoduo", act, params=params)

    def extract_video_transcript(
        self,
        platform: str,
        url: str,
    ) -> str:
        """Use when you need platform-native video transcripts or subtitles from a public URL across 9 video platforms.

        Pricing: $0.56/1K native captions; $2.50/1K min long-video ASR.
        Supported platforms: youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, youku.
        """
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_PLATFORM_ACTIONS:
            raise ValueError(
                f"Unsupported transcript platform '{platform}'. Supported: {sorted(TRANSCRIPT_PLATFORM_ACTIONS)}"
            )
        return self.call_platform_data(plat, TRANSCRIPT_PLATFORM_ACTIONS[plat], params={"url": url})

    def web_crawl(
        self,
        url: str,
        mode: str = "read",
        num: Optional[int] = None,
        instructions: Optional[str] = None,
    ) -> str:
        """Use when you need clean Markdown from a webpage, a site URL map, or a multi-page docs crawl ($0.69/1K).

        Drop-in replacement for Firecrawl v1 HTTP 410 (/v1/scrape -> read, /v1/map -> map, /v1/crawl -> crawl).
        """
        m = mode.strip().lower()
        if m == "scrape":
            m = "read"
        if m not in {"read", "map", "crawl"}:
            raise ValueError(f"Unsupported web_crawl mode '{mode}'. Use 'read' (or 'scrape'), 'map', or 'crawl'.")
        params: Dict[str, Any] = {"url": url.strip()}
        if num is not None and m in {"map", "crawl"}:
            params["num"] = num
        if instructions and m == "crawl":
            params["instructions"] = instructions
        return self.web_search(tool=m, params=params)

    def web_search(
        self,
        tool: str = "web",
        q: Optional[str] = None,
        url: Optional[str] = None,
        target: Optional[str] = None,
        num: Optional[int] = None,
        instructions: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Use when you need live web search, news, scholar, forum, shopping, places, URL read, site crawl, or crosscheck via EveryInfra's 17 search tools.

        Pass flat top-level q (search), url (read/map/crawl/lens/similar), or target (harvest).

        Args:
            tool: web, deep, news, forum, scholar, shopping, places, semantic, read, map, crawl, harvest, crosscheck, etc.
            q: Search query string for search tools.
            url: Target URL for read, map, crawl, lens, or similar.
            target: Target URL or domain for harvest.
            num: Optional max results/pages.
            instructions: Optional natural-language filter for crawl.
            params: Optional extra parameter dict merged with top-level fields.
        """
        t = tool.strip().lower()
        merged: Dict[str, Any] = dict(params or {})
        if q is not None:
            if t in {"read", "map", "crawl", "lens", "similar"} and "url" not in merged:
                merged["url"] = q
            elif t == "harvest" and "target" not in merged:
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
        resp = self._request(
            "POST",
            "/api/v1/search",
            body={"tool": t, "params": merged},
            idempotency_key=f"li-{uuid.uuid4().hex[:16]}",
        )
        return json.dumps(self._maybe_poll(resp), ensure_ascii=False)
