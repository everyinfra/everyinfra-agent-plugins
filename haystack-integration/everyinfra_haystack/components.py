from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from haystack import Document, component, default_from_dict, default_to_dict
from haystack.utils import Secret, deserialize_secrets_inplace

from everyinfra_haystack.client import DEFAULT_BASE_URL, EveryInfraClient

# Strictly per-platform vertical video transcript endpoints (no generic /api/v1/transcript route).
TRANSCRIPT_PLATFORM_ACTIONS: Dict[str, str] = {
    "youtube": "transcript",
    "tiktok": "transcript",
    "douyin": "transcript",
    "bilibili": "subtitles",
    "facebook": "post_transcript",
    "linkedin": "transcript",
    "reddit": "post_transcript",
    "twitter": "video_transcript",
    "youku": "transcript",
}


SEARCH_URL_TOOLS = {"read", "map", "crawl", "lens", "similar"}
SEARCH_TARGET_TOOLS = {"harvest"}


def _extract_items(payload: Dict[str, Any]) -> List[Any]:
    """Normalize common EveryInfra list envelopes into a list of items for Haystack Documents."""
    data = payload.get("data", payload)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("pages", "items", "results", "records", "posts", "videos", "reviews", "comments", "notes", "products", "urls"):
            val = data.get(key)
            if isinstance(val, list):
                return val
        return [data]
    return [data]


def _item_to_content(item: Any) -> str:
    if isinstance(item, str):
        return item
    if isinstance(item, dict):
        parts: List[str] = []
        for field in ("title", "name", "text", "content", "description", "snippet", "transcript", "markdown", "body"):
            val = item.get(field)
            if isinstance(val, str) and val.strip():
                parts.append(val.strip())
        if parts:
            return "\n\n".join(parts)
        return json.dumps(item, ensure_ascii=False)
    return json.dumps(item, ensure_ascii=False)


def _extract_url(item: Any) -> Optional[str]:
    if isinstance(item, dict):
        for field in ("url", "link", "permalink", "web_url", "source_url"):
            val = item.get(field)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return None


@component
class EveryInfraDataFetcher:
    """
    Haystack 2.0 data ingestion component for EveryInfra's 127+ structured platform APIs
    (1,595 capabilities across social, e-commerce, reviews, maps, and B2B platforms).
    """

    def __init__(
        self,
        api_key: Secret = Secret.from_env_var("EVERYINFRA_API_KEY"),
        platform: str = "tiktok",
        action: str = "search",
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        max_items: Optional[int] = None,
    ) -> None:
        self.api_key = api_key
        self.platform = platform
        self.action = action
        self.base_url = base_url
        self.timeout = timeout
        self.max_items = max_items

    def to_dict(self) -> Dict[str, Any]:
        return default_to_dict(
            self,
            api_key=self.api_key.to_dict(),
            platform=self.platform,
            action=self.action,
            base_url=self.base_url,
            timeout=self.timeout,
            max_items=self.max_items,
        )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EveryInfraDataFetcher":
        deserialize_secrets_inplace(data["init_parameters"], keys=["api_key"])
        return default_from_dict(cls, data)

    @component.output_types(documents=List[Document], raw_response=Dict[str, Any])
    def run(
        self,
        params: Optional[Dict[str, Any]] = None,
        platform: Optional[str] = None,
        action: Optional[str] = None,
    ) -> Dict[str, Any]:
        target_platform = platform or self.platform
        target_action = action or self.action
        client = EveryInfraClient(
            api_key=self.api_key.resolve_value() or "",
            base_url=self.base_url,
            timeout=self.timeout,
        )
        raw = client.call_platform(target_platform, target_action, params or {})
        items = _extract_items(raw)
        if self.max_items is not None:
            items = items[: self.max_items]

        documents: List[Document] = []
        for idx, item in enumerate(items):
            meta: Dict[str, Any] = {
                "platform": target_platform,
                "action": target_action,
                "index": idx,
            }
            url = _extract_url(item)
            if url:
                meta["url"] = url
            if isinstance(item, dict):
                if isinstance(item.get("title"), str):
                    meta["title"] = item["title"]
                meta["raw"] = item
            documents.append(Document(content=_item_to_content(item), meta=meta))

        return {"documents": documents, "raw_response": raw}


@component
class EveryInfraWebSearch:
    """
    Haystack 2.0 search component wrapping EveryInfra's 17 web search & extraction tools
    (web, read, news, scholar, forum, shopping, places, deep, crosscheck, etc.).
    """

    def __init__(
        self,
        api_key: Secret = Secret.from_env_var("EVERYINFRA_API_KEY"),
        tool: str = "web",
        top_k: int = 10,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
    ) -> None:
        self.api_key = api_key
        self.tool = tool
        self.top_k = top_k
        self.base_url = base_url
        self.timeout = timeout

    def to_dict(self) -> Dict[str, Any]:
        return default_to_dict(
            self,
            api_key=self.api_key.to_dict(),
            tool=self.tool,
            top_k=self.top_k,
            base_url=self.base_url,
            timeout=self.timeout,
        )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EveryInfraWebSearch":
        deserialize_secrets_inplace(data["init_parameters"], keys=["api_key"])
        return default_from_dict(cls, data)

    @component.output_types(documents=List[Document], links=List[str])
    def run(
        self,
        query: str,
        tool: Optional[str] = None,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        selected_tool = (tool or self.tool).strip().lower()
        if selected_tool in SEARCH_URL_TOOLS:
            req_params: Dict[str, Any] = {"url": query}
        elif selected_tool in SEARCH_TARGET_TOOLS:
            req_params = {"target": query}
        else:
            req_params = {"q": query}
        if extra_params:
            req_params.update(extra_params)

        client = EveryInfraClient(
            api_key=self.api_key.resolve_value() or "",
            base_url=self.base_url,
            timeout=self.timeout,
        )
        raw = client.search(selected_tool, req_params)
        items = _extract_items(raw)[: self.top_k]

        documents: List[Document] = []
        links: List[str] = []
        for idx, item in enumerate(items):
            url = _extract_url(item)
            if url:
                links.append(url)
            meta: Dict[str, Any] = {"tool": selected_tool, "index": idx}
            if url:
                meta["url"] = url
            if isinstance(item, dict) and isinstance(item.get("title"), str):
                meta["title"] = item["title"]
            documents.append(Document(content=_item_to_content(item), meta=meta))

        return {"documents": documents, "links": links}


@component
class EveryInfraWebCrawler:
    """
    Haystack 2.0 web reader & crawler component ($0.69/1K) — drop-in replacement for Firecrawl v1 HTTP 410
    (/v1/scrape -> read, /v1/map -> map, /v1/crawl -> crawl) backed by EveryInfra's POST /api/v1/search.
    """

    def __init__(
        self,
        api_key: Secret = Secret.from_env_var("EVERYINFRA_API_KEY"),
        mode: str = "read",
        num: Optional[int] = None,
        instructions: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
    ) -> None:
        m = mode.strip().lower()
        if m == "scrape":
            m = "read"
        if m not in {"read", "map", "crawl"}:
            raise ValueError(f"Unsupported mode '{mode}'. Use 'read' (or 'scrape'), 'map', or 'crawl'.")
        self.api_key = api_key
        self.mode = m
        self.num = num
        self.instructions = instructions
        self.base_url = base_url
        self.timeout = timeout

    def to_dict(self) -> Dict[str, Any]:
        return default_to_dict(
            self,
            api_key=self.api_key.to_dict(),
            mode=self.mode,
            num=self.num,
            instructions=self.instructions,
            base_url=self.base_url,
            timeout=self.timeout,
        )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EveryInfraWebCrawler":
        deserialize_secrets_inplace(data["init_parameters"], keys=["api_key"])
        return default_from_dict(cls, data)

    @component.output_types(documents=List[Document], links=List[str])
    def run(
        self,
        url: str,
        mode: Optional[str] = None,
        num: Optional[int] = None,
        instructions: Optional[str] = None,
    ) -> Dict[str, Any]:
        m = (mode or self.mode).strip().lower()
        if m == "scrape":
            m = "read"
        if m not in {"read", "map", "crawl"}:
            raise ValueError(f"Unsupported mode '{m}'. Use 'read' (or 'scrape'), 'map', or 'crawl'.")
        req_params: Dict[str, Any] = {"url": url.strip()}
        eff_num = num if num is not None else self.num
        eff_instr = instructions if instructions is not None else self.instructions
        if eff_num is not None and m in {"map", "crawl"}:
            req_params["num"] = eff_num
        if eff_instr and m == "crawl":
            req_params["instructions"] = eff_instr

        client = EveryInfraClient(
            api_key=self.api_key.resolve_value() or "",
            base_url=self.base_url,
            timeout=self.timeout,
        )
        raw = client.search(m, req_params)
        items = _extract_items(raw)

        documents: List[Document] = []
        links: List[str] = []
        for idx, item in enumerate(items):
            item_url = _extract_url(item) or (item if isinstance(item, str) and item.startswith("http") else url)
            if item_url and item_url not in links:
                links.append(item_url)
            meta: Dict[str, Any] = {"mode": m, "url": item_url, "index": idx}
            if isinstance(item, dict) and isinstance(item.get("title"), str):
                meta["title"] = item["title"]
            documents.append(Document(content=_item_to_content(item), meta=meta))

        return {"documents": documents, "links": links}


@component
class EveryInfraTranscriptFetcher:
    """
    Haystack 2.0 component for per-platform vertical video transcripts across 9 supported platforms:
    youtube, tiktok, douyin, bilibili, facebook, linkedin, reddit, twitter, and youku.
    """

    def __init__(
        self,
        api_key: Secret = Secret.from_env_var("EVERYINFRA_API_KEY"),
        platform: str = "youtube",
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 90.0,
    ) -> None:
        normalized = platform.strip().lower()
        if normalized not in TRANSCRIPT_PLATFORM_ACTIONS:
            supported = ", ".join(sorted(TRANSCRIPT_PLATFORM_ACTIONS))
            raise ValueError(f"Unsupported transcript platform '{platform}'. Supported: {supported}")
        self.api_key = api_key
        self.platform = normalized
        self.base_url = base_url
        self.timeout = timeout

    def to_dict(self) -> Dict[str, Any]:
        return default_to_dict(
            self,
            api_key=self.api_key.to_dict(),
            platform=self.platform,
            base_url=self.base_url,
            timeout=self.timeout,
        )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EveryInfraTranscriptFetcher":
        deserialize_secrets_inplace(data["init_parameters"], keys=["api_key"])
        return default_from_dict(cls, data)

    @component.output_types(documents=List[Document], raw_response=Dict[str, Any])
    def run(
        self,
        url: str,
        platform: Optional[str] = None,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        target_platform = (platform or self.platform).strip().lower()
        if target_platform not in TRANSCRIPT_PLATFORM_ACTIONS:
            supported = ", ".join(sorted(TRANSCRIPT_PLATFORM_ACTIONS))
            raise ValueError(f"Unsupported transcript platform '{target_platform}'. Supported: {supported}")

        action = TRANSCRIPT_PLATFORM_ACTIONS[target_platform]
        params: Dict[str, Any] = {"url": url}
        if extra_params:
            params.update(extra_params)

        client = EveryInfraClient(
            api_key=self.api_key.resolve_value() or "",
            base_url=self.base_url,
            timeout=self.timeout,
        )
        raw = client.call_platform(target_platform, action, params)
        data = raw.get("data", raw)

        text_content = ""
        if isinstance(data, dict):
            if isinstance(data.get("transcript"), str):
                text_content = data["transcript"]
            elif isinstance(data.get("segments"), list):
                text_content = "\n".join(
                    str(seg.get("text", "")).strip()
                    for seg in data["segments"]
                    if isinstance(seg, dict) and seg.get("text")
                )
            elif isinstance(data.get("text"), str):
                text_content = data["text"]
            else:
                text_content = json.dumps(data, ensure_ascii=False)
        else:
            text_content = _item_to_content(data)

        doc = Document(
            content=text_content,
            meta={
                "platform": target_platform,
                "action": action,
                "url": url,
            },
        )
        return {"documents": [doc], "raw_response": raw}
