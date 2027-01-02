"""LangChain tools, toolkit, and platform-native video transcript document loader for EveryInfra."""

from __future__ import annotations

import json
from typing import Any, Dict, Iterator, List, Optional, Type

from langchain_core.callbacks import CallbackManagerForToolRun
from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document
from langchain_core.tools import BaseTool, BaseToolkit
from pydantic import BaseModel, Field

from ._client import EveryInfraClient, TRANSCRIPT_PLATFORM_ACTIONS


class EveryInfraDataInput(BaseModel):
    """Flat, Agent-friendly input schema for EveryInfraDataTool (100% backward compatible with params dict)."""

    platform: str = Field(
        description=(
            "Target platform ID from EveryInfra's 127-platform catalog, e.g. "
            "xiaohongshu, douyin, tiktok, youtube, instagram, amazon, shopee, "
            "alibaba1688, twitter, reddit, linkedin, google_maps_reviews, chatgpt, perplexity."
        )
    )
    action: str = Field(
        description=(
            "Action ID on that platform, e.g. search, comments, profile, reviews, "
            "shop_search, business_listings, transcript, subtitles, answer."
        )
    )
    keyword: Optional[str] = Field(
        default=None,
        description="Top-level search keyword (flattened alias for params['keyword']).",
    )
    url: Optional[str] = Field(
        default=None,
        description="Top-level target post, profile, or product URL (flattened alias for params['url']).",
    )
    username: Optional[str] = Field(
        default=None,
        description="Top-level public handle without @ (flattened alias for params['username']).",
    )
    product_id: Optional[str] = Field(
        default=None,
        description="Top-level product ID for e-commerce lookup (flattened alias for params['product_id']).",
    )
    limit: Optional[int] = Field(
        default=None,
        description="Optional max results to return (flattened alias for params['limit']).",
    )
    page: Optional[int] = Field(
        default=None,
        description="Optional pagination index (flattened alias for params['page']).",
    )
    sort: Optional[str] = Field(
        default=None,
        description="Optional sort order supported by the platform (flattened alias for params['sort']).",
    )
    params: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional extra or platform-specific parameters merged with top-level fields.",
    )
    mode: Optional[str] = Field(
        default=None,
        description="Optional execution mode ('sync' or 'async'). Async jobs are polled automatically.",
    )


class EveryInfraSearchInput(BaseModel):
    """Flat, Agent-friendly input schema for EveryInfraSearchTool (strict OpenAPI q/url/target mapping)."""

    tool: str = Field(
        default="web",
        description=(
            "One of 17 EveryInfra search tools: web, deep, news, forum, scholar, shopping, "
            "places, media, lens, suggest, semantic, similar, crosscheck, read, map, crawl, harvest."
        ),
    )
    q: Optional[str] = Field(
        default=None,
        description="Search query string for web, deep, news, forum, scholar, shopping, places, media, suggest, semantic, or crosscheck.",
    )
    url: Optional[str] = Field(
        default=None,
        description="Target webpage or site root URL for read, map, crawl, lens, or similar.",
    )
    target: Optional[str] = Field(
        default=None,
        description="Target URL or domain for harvest.",
    )
    num: Optional[int] = Field(
        default=None,
        description="Optional number of results/pages to return.",
    )
    instructions: Optional[str] = Field(
        default=None,
        description="Optional natural-language page filter for crawl.",
    )
    params: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional extra tool-specific parameters merged with top-level fields.",
    )


class EveryInfraDataTool(BaseTool):
    """LangChain Tool for calling any of EveryInfra's 1,914 structured data APIs across 184 platforms."""

    name: str = "everyinfra_data"
    description: str = (
        "Use when you need structured public data (posts, profiles, comments, products, reviews, "
        "local business listings, or AI citations) from 184 platforms (1,914 APIs) including TikTok, "
        "TikTok Shop, YouTube, Xiaohongshu, Douyin, Instagram, Amazon, Shopee, 1688, Taobao, X, Reddit, "
        "LinkedIn, Google Maps, and ChatGPT/Perplexity. Pass flat top-level fields (platform, action, "
        "keyword/url/username/limit). For general web search or URL markdown scraping, use everyinfra_search "
        "or EveryInfraWebLoader instead."
    )
    args_schema: Type[BaseModel] = EveryInfraDataInput
    api_key: Optional[str] = None
    base_url: str = "https://api.everyinfra.com"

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
        mode: Optional[str] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None,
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
        client = EveryInfraClient(api_key=self.api_key, base_url=self.base_url)
        result = client.call_data(platform=platform, action=action, params=merged, mode=mode)
        return json.dumps(result, ensure_ascii=False)


class EveryInfraSearchTool(BaseTool):
    """LangChain Tool for running EveryInfra's 17 live web search & page-retrieval tools."""

    name: str = "everyinfra_search"
    description: str = (
        "Use when you need live web search, news, scholar, forum, shopping, places, semantic search, "
        "URL-to-Markdown reading (tool='read'), site mapping/crawling (tool='map'/'crawl'), or multi-engine "
        "crosscheck via EveryInfra. Pass flat top-level q (for search tools), url (for read/map/crawl/lens/similar), "
        "or target (for harvest). For platform-specific social or e-commerce schemas, use everyinfra_data instead."
    )
    args_schema: Type[BaseModel] = EveryInfraSearchInput
    api_key: Optional[str] = None
    base_url: str = "https://api.everyinfra.com"

    def _run(
        self,
        tool: str = "web",
        q: Optional[str] = None,
        url: Optional[str] = None,
        target: Optional[str] = None,
        num: Optional[int] = None,
        instructions: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None,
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
        client = EveryInfraClient(api_key=self.api_key, base_url=self.base_url)
        result = client.call_search(tool=t, params=merged)
        return json.dumps(result, ensure_ascii=False)


class EveryInfraTranscriptLoader(BaseLoader):
    """Load platform-native video transcripts or subtitles as LangChain Documents.

    Strictly uses per-platform vertical endpoints:
    youtube/transcript, tiktok/transcript, douyin/transcript, bilibili/subtitles,
    twitter/video_transcript, reddit/post_transcript, facebook/post_transcript,
    linkedin/transcript, and youku/transcript.
    Pricing: $0.56/1K native captions; $2.50/1K min long-video ASR.
    """

    def __init__(
        self,
        platform: str,
        urls: List[str],
        api_key: Optional[str] = None,
        base_url: str = "https://api.everyinfra.com",
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> None:
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_PLATFORM_ACTIONS:
            supported = ", ".join(sorted(TRANSCRIPT_PLATFORM_ACTIONS))
            raise ValueError(
                f"Unsupported transcript platform '{platform}'. Supported platforms: {supported}"
            )
        self.platform = plat
        self.action = TRANSCRIPT_PLATFORM_ACTIONS[plat]
        self.urls = list(urls)
        self.api_key = api_key
        self.base_url = base_url
        self.extra_params = dict(extra_params or {})

    @staticmethod
    def _extract_text(payload: Dict[str, Any]) -> str:
        data = payload.get("data", payload)
        if isinstance(data, dict):
            for key in ("transcript", "text", "full_text", "subtitles", "content"):
                val = data.get(key)
                if isinstance(val, str) and val.strip():
                    return val.strip()
                if isinstance(val, list):
                    parts = [
                        str(item.get("text", item)) if isinstance(item, dict) else str(item)
                        for item in val
                    ]
                    joined = "\n".join(p.strip() for p in parts if p.strip())
                    if joined:
                        return joined
        return json.dumps(data, ensure_ascii=False)

    def lazy_load(self) -> Iterator[Document]:
        client = EveryInfraClient(api_key=self.api_key, base_url=self.base_url)
        for url in self.urls:
            payload = client.call_transcript(
                platform=self.platform,
                url=url,
                extra_params=self.extra_params,
            )
            yield Document(
                page_content=self._extract_text(payload),
                metadata={
                    "source": url,
                    "platform": self.platform,
                    "action": self.action,
                    "provider": "everyinfra",
                },
            )


class EveryInfraWebLoader(BaseLoader):
    """Load clean Markdown/text or crawled site pages as LangChain Documents ($0.69/1K).

    Drop-in replacement for Firecrawl v1 HTTP 410 loaders (`/v1/scrape`, `/v1/map`, `/v1/crawl`)
    backed by EveryInfra's `POST /api/v1/search` (`read`, `map`, `crawl`) endpoints.
    """

    def __init__(
        self,
        url: str,
        mode: str = "read",
        num: Optional[int] = None,
        instructions: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: str = "https://api.everyinfra.com",
    ) -> None:
        m = mode.strip().lower()
        if m == "scrape":
            m = "read"
        if m not in {"read", "map", "crawl"}:
            raise ValueError(f"Unsupported mode '{mode}'. Use 'read' (or 'scrape'), 'map', or 'crawl'.")
        self.url = url.strip()
        self.mode = m
        self.num = num
        self.instructions = instructions
        self.api_key = api_key
        self.base_url = base_url

    def lazy_load(self) -> Iterator[Document]:
        client = EveryInfraClient(api_key=self.api_key, base_url=self.base_url)
        params: Dict[str, Any] = {"url": self.url}
        if self.num is not None and self.mode in {"map", "crawl"}:
            params["num"] = self.num
        if self.instructions and self.mode == "crawl":
            params["instructions"] = self.instructions

        payload = client.call_search(tool=self.mode, params=params)
        data = payload.get("data", payload)

        if self.mode == "crawl" and isinstance(data, dict):
            pages = data.get("pages") or data.get("results") or data.get("items")
            if isinstance(pages, list) and pages:
                for page in pages:
                    if isinstance(page, dict):
                        text = str(page.get("markdown") or page.get("text") or page.get("content") or json.dumps(page, ensure_ascii=False))
                        yield Document(
                            page_content=text,
                            metadata={
                                "source": page.get("url") or self.url,
                                "title": page.get("title"),
                                "mode": self.mode,
                                "provider": "everyinfra",
                            },
                        )
                return

        if isinstance(data, dict):
            text = str(data.get("markdown") or data.get("text") or data.get("content") or json.dumps(data, ensure_ascii=False))
        else:
            text = json.dumps(data, ensure_ascii=False)

        yield Document(
            page_content=text,
            metadata={
                "source": self.url,
                "mode": self.mode,
                "provider": "everyinfra",
            },
        )


class EveryInfraXiaohongshuInput(BaseModel):
    """Input schema for EveryInfraXiaohongshuTool (6 high-demand RedNote workflows)."""

    scenario: str = Field(
        default="search",
        description=(
            "Xiaohongshu sync scenario: 'search' (notes, $5.56/1K), 'comments_batch' (batch comment export, $5.56/1K), "
            "'pgy_content_square' (Pugongying creators, $16.00/1K), 'product_search' (shop products, $5.56/1K), "
            "'search_users' (creators & brands, $5.56/1K), or 'reviews' (product reviews, $5.56/1K)."
        ),
    )
    keyword: Optional[str] = Field(
        default=None,
        description="Search keyword for search, pgy_content_square, product_search, or search_users.",
    )
    urls: Optional[List[str]] = Field(
        default=None,
        description="List of public Xiaohongshu note URLs for comments_batch.",
    )
    product_id: Optional[str] = Field(
        default=None,
        description="Xiaohongshu product_id for reviews.",
    )


class EveryInfraXiaohongshuTool(BaseTool):
    """Dedicated LangChain Tool for Xiaohongshu (RedNote) 6 high-demand workflows (21 sync APIs)."""

    name: str = "everyinfra_xiaohongshu"
    description: str = (
        "Use when you need structured Xiaohongshu (RedNote) data without cookies or browser: "
        "note search ($5.56/1K), batch comment export (comments_batch, $5.56/1K), Pugongying creator "
        "screening (pgy_content_square, $16.00/1K), creator/brand lookup (search_users), and shop "
        "product selection/reviews (product_search, reviews)."
    )
    args_schema: Type[BaseModel] = EveryInfraXiaohongshuInput
    api_key: Optional[str] = None
    base_url: str = "https://api.everyinfra.com"

    def _run(
        self,
        scenario: str = "search",
        keyword: Optional[str] = None,
        urls: Optional[List[str]] = None,
        product_id: Optional[str] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None,
    ) -> str:
        allowed = {"search", "comments_batch", "pgy_content_square", "product_search", "search_users", "reviews"}
        act = scenario.strip()
        if act not in allowed:
            raise ValueError(f"Unsupported Xiaohongshu scenario '{scenario}'. Allowed: {sorted(allowed)}")
        params: Dict[str, Any] = {}
        if act == "comments_batch":
            params["urls"] = urls or []
        elif act == "reviews":
            params["product_id"] = product_id or ""
        else:
            params["keyword"] = keyword or ""
        client = EveryInfraClient(api_key=self.api_key, base_url=self.base_url)
        return json.dumps(client.call_data("xiaohongshu", act, params), ensure_ascii=False)


class EveryInfraPinduoduoInput(BaseModel):
    """Input schema for EveryInfraPinduoduoTool (Pinduoduo sync e-commerce APIs)."""

    scenario: str = Field(
        default="search",
        description=(
            "Pinduoduo sync scenario: 'search' ($5.56/1K), 'reviews' ($16.67/1K), "
            "'subsidy_check' (10B Subsidy check, $6.00/1K), 'shop_info' ($6.00/1K), "
            "'shop_products' ($6.00/1K), or 'trending_searches' ($3.00/1K)."
        ),
    )
    keyword: Optional[str] = Field(default=None, description="Search keyword for 'search'.")
    product_id: Optional[str] = Field(default=None, description="Pinduoduo product_id for 'reviews'.")
    product_ids: Optional[List[str]] = Field(default=None, description="List of product IDs for 'subsidy_check'.")
    shop_id: Optional[str] = Field(default=None, description="Pinduoduo shop_id for 'shop_info' or 'shop_products'.")
    limit: Optional[int] = Field(default=None, description="Optional result limit for 'trending_searches' or 'subsidy_check'.")


class EveryInfraPinduoduoTool(BaseTool):
    """Dedicated LangChain Tool for Pinduoduo (拼多多) sync e-commerce APIs without cookies."""

    name: str = "everyinfra_pinduoduo"
    description: str = (
        "Use when you need structured Pinduoduo (拼多多) e-commerce data without cookies: product search ($5.56/1K), "
        "buyer reviews ($16.67/1K), 10B Subsidy eligibility (subsidy_check, $6.00/1K), "
        "shop_info & shop_products ($6.00/1K), or trending_searches ($3.00/1K). Docs: https://everyinfra.com/en/pinduoduo-api?ref=d1-r1-sdk-b1"
    )
    args_schema: Type[BaseModel] = EveryInfraPinduoduoInput
    api_key: Optional[str] = None
    base_url: str = "https://api.everyinfra.com"

    def _run(
        self,
        scenario: str = "search",
        keyword: Optional[str] = None,
        product_id: Optional[str] = None,
        product_ids: Optional[List[str]] = None,
        shop_id: Optional[str] = None,
        limit: Optional[int] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None,
    ) -> str:
        allowed = {"search", "reviews", "subsidy_check", "shop_info", "shop_products", "trending_searches"}
        act = scenario.strip()
        if act not in allowed:
            raise ValueError(f"Unsupported Pinduoduo scenario '{scenario}'. Allowed: {sorted(allowed)}")
        params: Dict[str, Any] = {}
        if act == "search":
            params["keyword"] = keyword or ""
        elif act == "reviews":
            params["product_id"] = product_id or ""
        elif act == "subsidy_check":
            params["product_ids"] = product_ids or []
            if limit is not None:
                params["limit"] = limit
        elif act in {"shop_info", "shop_products"}:
            params["shop_id"] = shop_id or ""
        elif act == "trending_searches":
            if limit is not None:
                params["limit"] = limit
        client = EveryInfraClient(api_key=self.api_key, base_url=self.base_url)
        return json.dumps(client.call_data("pinduoduo", act, params), ensure_ascii=False)


class EveryInfraToolkit(BaseToolkit):
    """Toolkit bundling EveryInfra structured data, Xiaohongshu, Pinduoduo, and web search tools for LangChain / LangGraph."""

    api_key: Optional[str] = None
    base_url: str = "https://api.everyinfra.com"

    def get_tools(self) -> List[BaseTool]:
        return [
            EveryInfraDataTool(api_key=self.api_key, base_url=self.base_url),
            EveryInfraXiaohongshuTool(api_key=self.api_key, base_url=self.base_url),
            EveryInfraPinduoduoTool(api_key=self.api_key, base_url=self.base_url),
            EveryInfraSearchTool(api_key=self.api_key, base_url=self.base_url),
        ]
