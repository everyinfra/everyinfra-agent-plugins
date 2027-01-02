"""Official CrewAI tools for EveryInfra (184 platforms / 1,914 APIs, Xiaohongshu & Pinduoduo sync suites, Firecrawl v1 410 drop-in web crawler, 9 video transcript platforms, 17 web search tools)."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, List, Optional, Type

from pydantic import BaseModel, Field

try:
    from crewai.tools import BaseTool as _CrewAIBaseTool
except ImportError:
    class _CrewAIBaseTool(BaseModel):  # type: ignore[no-redef]
        """Lightweight BaseTool fallback when crewai is not yet installed."""

        name: str = ""
        description: str = ""
        args_schema: Type[BaseModel] = BaseModel

        def run(self, *args: Any, **kwargs: Any) -> Any:
            return self._run(*args, **kwargs)

        def _run(self, *args: Any, **kwargs: Any) -> Any:
            raise NotImplementedError

DEFAULT_BASE_URL = "https://api.everyinfra.com"
USER_AGENT = "crewai-everyinfra/0.1.4"
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}
RETRY_DELAYS_SECS = (2.0, 5.0, 12.0)
TERMINAL_JOB_STATUSES = {"succeeded", "failed", "cancelled", "canceled", "expired", "refunded"}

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


def _call_gateway(
    method: str,
    path: str,
    body: Optional[Dict[str, Any]] = None,
    api_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    auto_poll: bool = True,
) -> Dict[str, Any]:
    key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
    if not key:
        raise RuntimeError(
            "Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-r1-sdk-b1"
        )
    idem = f"crew-{uuid.uuid4().hex[:16]}"
    resp = _send_retry(key, base_url.rstrip("/"), method, path, body, idem)
    if not auto_poll:
        return resp
    job_id = resp.get("job_id")
    if not isinstance(job_id, str) and isinstance(resp.get("data"), dict):
        job_id = resp["data"].get("job_id")
    status = str(
        resp.get("status")
        or (resp.get("data", {}).get("status") if isinstance(resp.get("data"), dict) else "")
    ).lower()
    if isinstance(job_id, str) and job_id and status not in TERMINAL_JOB_STATUSES:
        deadline = time.monotonic() + 240.0
        encoded = urllib.parse.quote(job_id, safe="")
        while time.monotonic() < deadline:
            time.sleep(3.0)
            poll = _send_retry(key, base_url.rstrip("/"), "GET", f"/api/v1/jobs/{encoded}", None, None)
            pstatus = str(
                poll.get("status")
                or (poll.get("data", {}).get("status") if isinstance(poll.get("data"), dict) else "")
            ).lower()
            if pstatus in TERMINAL_JOB_STATUSES:
                return poll
        raise RuntimeError(f"EveryInfra async job '{job_id}' timed out")
    return resp


def _send_retry(
    api_key: str,
    base_url: str,
    method: str,
    path: str,
    body: Optional[Dict[str, Any]],
    idem: Optional[str],
) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
    }
    if idem:
        headers["Idempotency-Key"] = idem
    data = json.dumps(body).encode("utf-8") if body is not None else None
    last_err: Optional[Exception] = None
    for attempt in range(len(RETRY_DELAYS_SECS) + 1):
        req = urllib.request.Request(f"{base_url}{path}", data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60.0) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in RETRYABLE_STATUS_CODES and attempt < len(RETRY_DELAYS_SECS):
                time.sleep(RETRY_DELAYS_SECS[attempt])
                continue
            detail = exc.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"EveryInfra HTTP {exc.code} on {path}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            if attempt < len(RETRY_DELAYS_SECS):
                time.sleep(RETRY_DELAYS_SECS[attempt])
                continue
            raise RuntimeError(f"EveryInfra network error on {path}: {exc}") from exc
    raise RuntimeError(f"EveryInfra request failed: {last_err}")


class EveryInfraDataArgs(BaseModel):
    platform: str = Field(description="Platform ID from EveryInfra's 127-platform catalog.")
    action: str = Field(description="Action ID on that platform (e.g. search, comments_batch, shop_search).")
    keyword: Optional[str] = Field(default=None, description="Top-level search keyword (flattened alias for params['keyword']).")
    url: Optional[str] = Field(default=None, description="Top-level target URL (flattened alias for params['url']).")
    username: Optional[str] = Field(default=None, description="Top-level public handle without @ (flattened alias for params['username']).")
    product_id: Optional[str] = Field(default=None, description="Top-level product ID (flattened alias for params['product_id']).")
    limit: Optional[int] = Field(default=None, description="Optional max results (flattened alias for params['limit']).")
    page: Optional[int] = Field(default=None, description="Optional page index (flattened alias for params['page']).")
    sort: Optional[str] = Field(default=None, description="Optional sort order (flattened alias for params['sort']).")
    params: Optional[Dict[str, Any]] = Field(default=None, description="Optional extra parameters merged with top-level fields.")


class EveryInfraXiaohongshuArgs(BaseModel):
    scenario: str = Field(
        default="search",
        description="Xiaohongshu sync scenario: search, comments_batch, pgy_content_square, product_search, search_users, or reviews.",
    )
    keyword: Optional[str] = Field(default=None, description="Keyword for search/pgy_content_square/product_search/search_users.")
    urls: Optional[List[str]] = Field(default=None, description="Note URLs for comments_batch.")
    product_id: Optional[str] = Field(default=None, description="Product ID for reviews.")


class EveryInfraTranscriptArgs(BaseModel):
    platform: str = Field(
        default="youtube",
        description="Video platform: youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku.",
    )
    url: str = Field(description="Full public video or post URL.")


class EveryInfraSearchArgs(BaseModel):
    tool: str = Field(default="web", description="One of 17 EveryInfra search tools (web, deep, news, forum, scholar, read, map, crawl, harvest, etc.).")
    q: Optional[str] = Field(default=None, description="Search query string for web, deep, news, forum, scholar, shopping, places, media, suggest, semantic, or crosscheck.")
    url: Optional[str] = Field(default=None, description="Target URL for read, map, crawl, lens, or similar.")
    target: Optional[str] = Field(default=None, description="Target URL or domain for harvest.")
    num: Optional[int] = Field(default=None, description="Optional max results/pages.")
    instructions: Optional[str] = Field(default=None, description="Optional natural-language page filter for crawl.")
    params: Optional[Dict[str, Any]] = Field(default=None, description="Optional extra parameters merged with top-level fields.")


class EveryInfraDataTool(_CrewAIBaseTool):
    name: str = "EveryInfra Platform Data"
    description: str = (
        "Use when you need structured public data (posts, profiles, comments, products, reviews, or AI citations) "
        "from 184 platforms (1,914 APIs) via EveryInfra. Pass flat top-level keyword/url/username/limit. "
        "For general web search or URL Markdown crawling, use EveryInfra Web Search or EveryInfra Web Reader & Crawler instead."
    )
    args_schema: Type[BaseModel] = EveryInfraDataArgs
    api_key: Optional[str] = None
    base_url: str = DEFAULT_BASE_URL

    def _run(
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
    ) -> str:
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
        res = _call_gateway(
            "POST",
            "/api/v1/social",
            {"platform": platform, "action": action, "params": merged},
            api_key=self.api_key,
            base_url=self.base_url,
        )
        return json.dumps(res, ensure_ascii=False)


class EveryInfraXiaohongshuTool(_CrewAIBaseTool):
    name: str = "EveryInfra Xiaohongshu Suite"
    description: str = (
        "Use when you need structured Xiaohongshu (RedNote) data without cookies: note search ($5.56/1K), "
        "comments_batch ($5.56/1K), Pugongying pgy_content_square ($16.00/1K), search_users, product_search, or reviews."
    )
    args_schema: Type[BaseModel] = EveryInfraXiaohongshuArgs
    api_key: Optional[str] = None
    base_url: str = DEFAULT_BASE_URL

    def _run(
        self,
        scenario: str = "search",
        keyword: Optional[str] = None,
        urls: Optional[List[str]] = None,
        product_id: Optional[str] = None,
    ) -> str:
        allowed = {"search", "comments_batch", "pgy_content_square", "product_search", "search_users", "reviews"}
        act = scenario.strip()
        if act not in allowed:
            raise ValueError(f"Unsupported Xiaohongshu scenario '{scenario}'. Allowed: {sorted(allowed)}")
        if act == "comments_batch":
            params: Dict[str, Any] = {"urls": urls or []}
        elif act == "reviews":
            params = {"product_id": product_id or ""}
        else:
            params = {"keyword": keyword or ""}
        res = _call_gateway(
            "POST",
            "/api/v1/social",
            {"platform": "xiaohongshu", "action": act, "params": params},
            api_key=self.api_key,
            base_url=self.base_url,
        )
        return json.dumps(res, ensure_ascii=False)


class EveryInfraVideoTranscriptTool(_CrewAIBaseTool):
    name: str = "EveryInfra Video Transcript"
    description: str = (
        "Use when you need platform-native video transcripts or subtitles from a public URL across 9 platforms "
        "(youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, youku). $0.56/1K native captions; $2.50/1K min long-video ASR."
    )
    args_schema: Type[BaseModel] = EveryInfraTranscriptArgs
    api_key: Optional[str] = None
    base_url: str = DEFAULT_BASE_URL

    def _run(self, platform: str, url: str) -> str:
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_PLATFORM_ACTIONS:
            raise ValueError(f"Unsupported transcript platform '{platform}'. Supported: {sorted(TRANSCRIPT_PLATFORM_ACTIONS)}")
        res = _call_gateway(
            "POST",
            "/api/v1/social",
            {"platform": plat, "action": TRANSCRIPT_PLATFORM_ACTIONS[plat], "params": {"url": url}},
            api_key=self.api_key,
            base_url=self.base_url,
        )
        return json.dumps(res, ensure_ascii=False)


class EveryInfraSearchTool(_CrewAIBaseTool):
    name: str = "EveryInfra Web Search"
    description: str = (
        "Use when you need live web search, news, forum, scholar, shopping, places, URL read, site crawl, or crosscheck "
        "via EveryInfra's 17 search tools. Pass flat top-level q (search), url (read/map/crawl/lens/similar), or target (harvest)."
    )
    args_schema: Type[BaseModel] = EveryInfraSearchArgs
    api_key: Optional[str] = None
    base_url: str = DEFAULT_BASE_URL

    def _run(
        self,
        tool: str = "web",
        q: Optional[str] = None,
        url: Optional[str] = None,
        target: Optional[str] = None,
        num: Optional[int] = None,
        instructions: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> str:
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
        res = _call_gateway(
            "POST",
            "/api/v1/search",
            {"tool": t, "params": merged},
            api_key=self.api_key,
            base_url=self.base_url,
        )
        return json.dumps(res, ensure_ascii=False)


class EveryInfraWebCrawlerArgs(BaseModel):
    url: str = Field(description="Target webpage or site root URL.")
    mode: str = Field(
        default="read",
        description="Extraction mode: 'read' (or 'scrape' — clean Markdown), 'map' (site URL tree), or 'crawl' (multi-page crawl). $0.69/1K.",
    )
    num: Optional[int] = Field(default=None, description="Max URLs/pages for 'map' or 'crawl'.")
    instructions: Optional[str] = Field(default=None, description="Natural-language page filter for 'crawl'.")


class EveryInfraWebCrawlerTool(_CrewAIBaseTool):
    name: str = "EveryInfra Web Reader & Crawler"
    description: str = (
        "Use when you need clean Markdown from a webpage, a site URL map, or a multi-page docs crawl ($0.69/1K) "
        "without a headless browser. Drop-in replacement for Firecrawl v1 HTTP 410 (/v1/scrape -> read, /v1/map -> map, /v1/crawl -> crawl)."
    )
    args_schema: Type[BaseModel] = EveryInfraWebCrawlerArgs
    api_key: Optional[str] = None
    base_url: str = DEFAULT_BASE_URL

    def _run(
        self,
        url: str,
        mode: str = "read",
        num: Optional[int] = None,
        instructions: Optional[str] = None,
    ) -> str:
        m = mode.strip().lower()
        if m == "scrape":
            m = "read"
        if m not in {"read", "map", "crawl"}:
            raise ValueError(f"Unsupported crawler mode '{mode}'. Allowed: ['crawl', 'map', 'read', 'scrape']")
        params: Dict[str, Any] = {"url": url.strip()}
        if num is not None and m in {"map", "crawl"}:
            params["num"] = num
        if instructions and m == "crawl":
            params["instructions"] = instructions
        res = _call_gateway(
            "POST",
            "/api/v1/search",
            {"tool": m, "params": params},
            api_key=self.api_key,
            base_url=self.base_url,
        )
        return json.dumps(res, ensure_ascii=False)


class EveryInfraPinduoduoArgs(BaseModel):
    scenario: str = Field(
        default="search",
        description="Pinduoduo sync scenario: search, reviews, subsidy_check, shop_info, shop_products, or trending_searches.",
    )
    keyword: Optional[str] = Field(default=None, description="Keyword for search.")
    product_id: Optional[str] = Field(default=None, description="Product ID for reviews.")
    product_ids: Optional[List[str]] = Field(default=None, description="Product IDs for subsidy_check.")
    shop_id: Optional[str] = Field(default=None, description="Shop ID for shop_info or shop_products.")


class EveryInfraPinduoduoTool(_CrewAIBaseTool):
    name: str = "EveryInfra Pinduoduo Suite"
    description: str = (
        "Use when you need structured Pinduoduo (拼多多) e-commerce data without cookies: product search ($5.56/1K), "
        "buyer reviews ($16.67/1K), 10B subsidy_check ($6.00/1K), shop_info & shop_products ($6.00/1K), or trending_searches ($3.00/1K)."
    )
    args_schema: Type[BaseModel] = EveryInfraPinduoduoArgs
    api_key: Optional[str] = None
    base_url: str = DEFAULT_BASE_URL

    def _run(
        self,
        scenario: str = "search",
        keyword: Optional[str] = None,
        product_id: Optional[str] = None,
        product_ids: Optional[List[str]] = None,
        shop_id: Optional[str] = None,
    ) -> str:
        allowed = {"search", "reviews", "subsidy_check", "shop_info", "shop_products", "trending_searches"}
        act = scenario.strip()
        if act not in allowed:
            raise ValueError(f"Unsupported Pinduoduo scenario '{scenario}'. Allowed: {sorted(allowed)}")
        if act == "search":
            params: Dict[str, Any] = {"keyword": keyword or ""}
        elif act == "reviews":
            params = {"product_id": product_id or ""}
        elif act == "subsidy_check":
            params = {"product_ids": product_ids or []}
        elif act in {"shop_info", "shop_products"}:
            params = {"shop_id": shop_id or ""}
        else:
            params = {}
        res = _call_gateway(
            "POST",
            "/api/v1/social",
            {"platform": "pinduoduo", "action": act, "params": params},
            api_key=self.api_key,
            base_url=self.base_url,
        )
        return json.dumps(res, ensure_ascii=False)


def get_everyinfra_tools(
    api_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
) -> List[_CrewAIBaseTool]:
    """Return all 6 EveryInfra CrewAI tools ready to attach to any CrewAI Agent."""
    return [
        EveryInfraDataTool(api_key=api_key, base_url=base_url),
        EveryInfraXiaohongshuTool(api_key=api_key, base_url=base_url),
        EveryInfraPinduoduoTool(api_key=api_key, base_url=base_url),
        EveryInfraVideoTranscriptTool(api_key=api_key, base_url=base_url),
        EveryInfraWebCrawlerTool(api_key=api_key, base_url=base_url),
        EveryInfraSearchTool(api_key=api_key, base_url=base_url),
    ]


__all__ = [
    "EveryInfraDataTool",
    "EveryInfraXiaohongshuTool",
    "EveryInfraPinduoduoTool",
    "EveryInfraVideoTranscriptTool",
    "EveryInfraWebCrawlerTool",
    "EveryInfraSearchTool",
    "get_everyinfra_tools",
    "TRANSCRIPT_PLATFORM_ACTIONS",
]
__version__ = "0.1.10"
