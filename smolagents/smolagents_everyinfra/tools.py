"""HuggingFace `smolagents.Tool` implementations for EveryInfra.

Covers 145 platforms (1,274 structured public data APIs), 17 live web search &
Markdown crawl tools ($0.69/1K; Google Custom Search JSON API Jan 1 EOL drop-in),
31 live X/Twitter endpoints ($0.56-$0.79/1K; TwitterAPI.io HTTP 410 drop-in), and
9 per-platform video transcript endpoints ($0.56/1K captions; $2.50/1K min ASR).
"""

from __future__ import annotations

import json
import os
import time
import urllib.parse
import uuid
from typing import Any, Dict, List, Optional

import httpx
from smolagents import Tool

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


class EveryInfraClient:
    """Synchronous httpx client with Idempotency-Key, retry backoff, and async job polling."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        poll_interval: float = 3.0,
        poll_timeout: float = 240.0,
        transport: Optional[httpx.BaseTransport] = None,
    ) -> None:
        self.api_key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.poll_interval = poll_interval
        self.poll_timeout = poll_timeout
        self._transport = transport

    def _headers(self, idem: Optional[str] = None) -> Dict[str, str]:
        key = self.api_key or os.environ.get("EVERYINFRA_API_KEY", "")
        if not key:
            raise ValueError(
                "Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-smol&arm=b1&ui_locales=en"
            )
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "smolagents-everyinfra/0.1.0",
        }
        if idem:
            headers["Idempotency-Key"] = idem
        return headers

    def _send(
        self,
        client: httpx.Client,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]],
        idem: Optional[str],
    ) -> Dict[str, Any]:
        last_exc: Optional[Exception] = None
        for attempt in range(len(RETRY_DELAYS) + 1):
            try:
                res = client.request(method, path, json=body, headers=self._headers(idem))
                if res.status_code in RETRYABLE_STATUSES and attempt < len(RETRY_DELAYS):
                    time.sleep(RETRY_DELAYS[attempt])
                    continue
                res.raise_for_status()
                return res.json() if res.text.strip() else {}
            except httpx.HTTPStatusError as exc:
                last_exc = exc
                if exc.response.status_code in RETRYABLE_STATUSES and attempt < len(RETRY_DELAYS):
                    time.sleep(RETRY_DELAYS[attempt])
                    continue
                raise RuntimeError(
                    f"EveryInfra HTTP {exc.response.status_code}: {exc.response.text[:300]}"
                ) from exc
            except (httpx.TransportError, TimeoutError) as exc:
                last_exc = exc
                if attempt < len(RETRY_DELAYS):
                    time.sleep(RETRY_DELAYS[attempt])
                    continue
                raise RuntimeError(f"EveryInfra network error: {exc}") from exc
        raise RuntimeError(f"EveryInfra request failed: {last_exc}")

    def request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        auto_poll: bool = True,
    ) -> Dict[str, Any]:
        idem = f"smol-{uuid.uuid4().hex[:16]}" if method.upper() == "POST" else None
        with httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=self._transport,
        ) as client:
            resp = self._send(client, method, path, body, idem)
            if not auto_poll:
                return resp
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
                    time.sleep(self.poll_interval)
                    poll = self._send(client, "GET", f"/api/v1/jobs/{encoded}", None, None)
                    pstatus = str(
                        poll.get("status")
                        or (poll.get("data", {}).get("status") if isinstance(poll.get("data"), dict) else "")
                    ).lower()
                    if pstatus and pstatus not in IN_PROGRESS_STATUSES:
                        return poll
                raise TimeoutError(f"EveryInfra async job '{job_id}' timed out")
            return resp


class EveryInfraWebSearchTool(Tool):
    name = "everyinfra_web_search"
    description = (
        "Use when you need live web, news, forum, academic, or shopping search results "
        "($0.69/1K; drop-in replacement for Google Custom Search JSON API)."
    )
    inputs = {
        "query": {"type": "string", "description": "Search query text."},
        "tool": {"type": "string", "description": "Search tool: web, news, forum, scholar, shopping, semantic, deep, crosscheck.", "nullable": True},
        "num": {"type": "integer", "description": "Maximum results to return (1-20).", "nullable": True},
    }
    output_type = "string"

    def __init__(self, api_key: Optional[str] = None, client: Optional[EveryInfraClient] = None) -> None:
        super().__init__()
        self.client = client or EveryInfraClient(api_key=api_key)

    def forward(self, query: str, tool: Optional[str] = "web", num: Optional[int] = 10) -> str:
        out = self.client.request("POST", "/api/v1/search", {"tool": tool or "web", "params": {"q": query, "num": num or 10}})
        return json.dumps(out, ensure_ascii=False)


class EveryInfraWebReaderTool(Tool):
    name = "everyinfra_web_reader"
    description = (
        "Use when you need clean LLM-ready Markdown from a webpage ('read'), sitemap URL discovery ('map'), "
        "or multi-page crawling ('crawl')."
    )
    inputs = {
        "url": {"type": "string", "description": "Full target URL."},
        "mode": {"type": "string", "description": "Retrieval mode: 'read', 'map', or 'crawl'.", "nullable": True},
    }
    output_type = "string"

    def __init__(self, api_key: Optional[str] = None, client: Optional[EveryInfraClient] = None) -> None:
        super().__init__()
        self.client = client or EveryInfraClient(api_key=api_key)

    def forward(self, url: str, mode: Optional[str] = "read") -> str:
        m = mode or "read"
        param_key = "target" if m == "crawl" else "url"
        out = self.client.request("POST", "/api/v1/search", {"tool": m, "params": {param_key: url}})
        return json.dumps(out, ensure_ascii=False)


class EveryInfraXSearchTool(Tool):
    name = "everyinfra_x_search"
    description = (
        "Use when you need live X (Twitter) search ($0.79/1K) or account timeline posts ($0.56/1K) "
        "as a drop-in replacement for TwitterAPI.io (HTTP 410)."
    )
    inputs = {
        "keyword": {"type": "string", "description": "Keyword to search public X posts.", "nullable": True},
        "username": {"type": "string", "description": "Optional X handle (without @) to fetch recent user posts.", "nullable": True},
    }
    output_type = "string"

    def __init__(self, api_key: Optional[str] = None, client: Optional[EveryInfraClient] = None) -> None:
        super().__init__()
        self.client = client or EveryInfraClient(api_key=api_key)

    def forward(self, keyword: Optional[str] = "", username: Optional[str] = "") -> str:
        if username and username.strip():
            out = self.client.request(
                "POST",
                "/api/v1/social",
                {"platform": "twitter", "action": "user_posts", "params": {"username": username.lstrip("@").strip()}},
            )
        else:
            out = self.client.request(
                "POST",
                "/api/v1/social",
                {"platform": "twitter", "action": "search", "params": {"keyword": keyword or ""}},
            )
        return json.dumps(out, ensure_ascii=False)


class EveryInfraSocialDataTool(Tool):
    name = "everyinfra_social_data"
    description = (
        "Use when you need structured public data across 145 platforms (1,274 APIs incl. TikTok, YouTube, "
        "Instagram, Amazon, LinkedIn, Xiaohongshu, Pinduoduo) without cookies."
    )
    inputs = {
        "platform": {"type": "string", "description": "Platform ID (e.g. xiaohongshu, tiktok, youtube, amazon, pinduoduo)."},
        "action": {"type": "string", "description": "Action ID (e.g. search, profile, comments, reviews, shop_products)."},
        "keyword": {"type": "string", "description": "Optional keyword for search actions.", "nullable": True},
        "url": {"type": "string", "description": "Optional item or profile URL.", "nullable": True},
        "extra_params_json": {"type": "string", "description": "Optional JSON object string with extra parameters.", "nullable": True},
    }
    output_type = "string"

    def __init__(self, api_key: Optional[str] = None, client: Optional[EveryInfraClient] = None) -> None:
        super().__init__()
        self.client = client or EveryInfraClient(api_key=api_key)

    def forward(
        self,
        platform: str,
        action: str,
        keyword: Optional[str] = None,
        url: Optional[str] = None,
        extra_params_json: Optional[str] = None,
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
        out = self.client.request("POST", "/api/v1/social", {"platform": platform, "action": action, "params": params})
        return json.dumps(out, ensure_ascii=False)


class EveryInfraVideoTranscriptTool(Tool):
    name = "everyinfra_video_transcript"
    description = (
        "Use when you need platform-native video captions ($0.56/1K) or long-video ASR ($2.50/1K min) "
        "from youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku."
    )
    inputs = {
        "platform": {"type": "string", "description": "Video platform ID."},
        "url": {"type": "string", "description": "Full public video or post URL."},
    }
    output_type = "string"

    def __init__(self, api_key: Optional[str] = None, client: Optional[EveryInfraClient] = None) -> None:
        super().__init__()
        self.client = client or EveryInfraClient(api_key=api_key)

    def forward(self, platform: str, url: str) -> str:
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_ACTIONS:
            raise ValueError(f"Unsupported transcript platform '{platform}'. Supported: {', '.join(sorted(TRANSCRIPT_ACTIONS))}")
        out = self.client.request(
            "POST",
            "/api/v1/social",
            {"platform": plat, "action": TRANSCRIPT_ACTIONS[plat], "params": {"url": url}},
        )
        return json.dumps(out, ensure_ascii=False)


def create_everyinfra_smolagents_tools(
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> List[Tool]:
    """Return all 5 ready-to-use HuggingFace smolagents Tool instances."""
    ei = client or EveryInfraClient(api_key=api_key)
    return [
        EveryInfraWebSearchTool(client=ei),
        EveryInfraWebReaderTool(client=ei),
        EveryInfraXSearchTool(client=ei),
        EveryInfraSocialDataTool(client=ei),
        EveryInfraVideoTranscriptTool(client=ei),
    ]
