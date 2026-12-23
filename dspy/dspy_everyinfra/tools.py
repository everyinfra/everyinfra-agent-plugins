"""Stanford DSPy (`dspy.Tool` + `dspy.Retrieve`) integration for EveryInfra.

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

import dspy
import httpx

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


class EveryInfraDSPyClient:
    """Synchronous httpx client with Idempotency-Key, retry backoff, and async polling."""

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
                "Missing EVERYINFRA_API_KEY. Agent key guide: https://everyinfra.com/auth.md | Free compact catalog: https://api.everyinfra.com/api/v1/social/catalog?compact=1 | Console: https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-dspy&arm=b1&ui_locales=en"
            )
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "dspy-everyinfra/0.1.0",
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
                raise RuntimeError(f"EveryInfra HTTP {exc.response.status_code}: {exc.response.text[:300]}") from exc
            except (httpx.TransportError, TimeoutError) as exc:
                last_exc = exc
                if attempt < len(RETRY_DELAYS):
                    time.sleep(RETRY_DELAYS[attempt])
                    continue
                raise RuntimeError(f"EveryInfra network error: {exc}") from exc
        raise RuntimeError(f"EveryInfra request failed: {last_exc}")

    def request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None, auto_poll: bool = True) -> Dict[str, Any]:
        idem = f"dspy-{uuid.uuid4().hex[:16]}" if method.upper() == "POST" else None
        with httpx.Client(base_url=self.base_url, timeout=self.timeout, transport=self._transport) as client:
            resp = self._send(client, method, path, body, idem)
            if not auto_poll:
                return resp
            job_id = resp.get("job_id") or (resp.get("data", {}).get("job_id") if isinstance(resp.get("data"), dict) else None)
            status = str(resp.get("status") or (resp.get("data", {}).get("status") if isinstance(resp.get("data"), dict) else "")).lower()
            if isinstance(job_id, str) and job_id and (not status or status in IN_PROGRESS_STATUSES):
                deadline = time.monotonic() + self.poll_timeout
                encoded = urllib.parse.quote(job_id, safe="")
                while time.monotonic() < deadline:
                    time.sleep(self.poll_interval)
                    poll = self._send(client, "GET", f"/api/v1/jobs/{encoded}", None, None)
                    pstatus = str(poll.get("status") or (poll.get("data", {}).get("status") if isinstance(poll.get("data"), dict) else "")).lower()
                    if pstatus and pstatus not in IN_PROGRESS_STATUSES:
                        return poll
                raise TimeoutError(f"EveryInfra async job '{job_id}' timed out")
            return resp


class EveryInfraRM(dspy.Retrieve):
    """DSPy Retriever module backed by EveryInfra's 17 live web/news/scholar/forum search tools."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        tool: str = "web",
        k: int = 5,
        client: Optional[EveryInfraDSPyClient] = None,
    ) -> None:
        super().__init__(k=k)
        self.tool = tool
        self.client = client or EveryInfraDSPyClient(api_key=api_key)

    def forward(self, query_or_queries: str | List[str], k: Optional[int] = None, **kwargs: Any) -> dspy.Prediction:
        top_k = k or self.k
        queries = [query_or_queries] if isinstance(query_or_queries, str) else list(query_or_queries)
        passages: List[str] = []
        for q in queries:
            resp = self.client.request("POST", "/api/v1/search", {"tool": self.tool, "params": {"q": q, "num": top_k}})
            rows = (resp.get("data") or {}).get("results") or resp.get("results") or []
            for r in rows[:top_k]:
                title = r.get("title") or ""
                url = r.get("url") or r.get("link") or ""
                snippet = r.get("snippet") or r.get("description") or ""
                passages.append(f"{title} ({url}): {snippet}".strip())
        return dspy.Prediction(passages=passages)


def create_everyinfra_dspy_tools(
    api_key: Optional[str] = None,
    client: Optional[EveryInfraDSPyClient] = None,
) -> List[dspy.Tool]:
    """Return 5 native `dspy.Tool` objects ready for `dspy.ReAct(signature, tools=...)`."""
    ei = client or EveryInfraDSPyClient(api_key=api_key)

    def everyinfra_web_search(query: str, tool: str = "web", num: int = 10) -> str:
        """Use when you need live web, news, forum, academic, or shopping search results ($0.69/1K; Google Custom Search JSON API replacement)."""
        return json.dumps(ei.request("POST", "/api/v1/search", {"tool": tool, "params": {"q": query, "num": num}}), ensure_ascii=False)

    def everyinfra_web_reader(url: str, mode: str = "read") -> str:
        """Use when you need clean Markdown from a webpage ('read'), sitemap URL discovery ('map'), or multi-page crawling ('crawl')."""
        param_key = "target" if mode == "crawl" else "url"
        return json.dumps(ei.request("POST", "/api/v1/search", {"tool": mode, "params": {param_key: url}}), ensure_ascii=False)

    def everyinfra_x_search(keyword: str = "", username: str = "") -> str:
        """Use when you need live X (Twitter) search ($0.79/1K) or account timeline posts ($0.56/1K) replacing TwitterAPI.io (HTTP 410)."""
        if username.strip():
            out = ei.request("POST", "/api/v1/social", {"platform": "twitter", "action": "user_posts", "params": {"username": username.lstrip("@").strip()}})
        else:
            out = ei.request("POST", "/api/v1/social", {"platform": "twitter", "action": "search", "params": {"keyword": keyword}})
        return json.dumps(out, ensure_ascii=False)

    def everyinfra_social_data(platform: str, action: str, keyword: str = "", url: str = "", extra_params_json: str = "") -> str:
        """Use when you need structured public data across 145 platforms (1,274 APIs incl. TikTok, YouTube, Instagram, Amazon, LinkedIn, Xiaohongshu, Pinduoduo)."""
        params: Dict[str, Any] = {}
        if extra_params_json:
            parsed = json.loads(extra_params_json)
            if isinstance(parsed, dict):
                params.update(parsed)
        if keyword:
            params.setdefault("keyword", keyword)
        if url:
            params.setdefault("url", url)
        return json.dumps(ei.request("POST", "/api/v1/social", {"platform": platform, "action": action, "params": params}), ensure_ascii=False)

    def everyinfra_video_transcript(platform: str, url: str) -> str:
        """Use when you need platform-native video captions ($0.56/1K) or long-video ASR ($2.50/1K min) from youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku."""
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_ACTIONS:
            raise ValueError(f"Unsupported transcript platform '{platform}'. Supported: {', '.join(sorted(TRANSCRIPT_ACTIONS))}")
        return json.dumps(ei.request("POST", "/api/v1/social", {"platform": plat, "action": TRANSCRIPT_ACTIONS[plat], "params": {"url": url}}), ensure_ascii=False)

    return [
        dspy.Tool(everyinfra_web_search),
        dspy.Tool(everyinfra_web_reader),
        dspy.Tool(everyinfra_x_search),
        dspy.Tool(everyinfra_social_data),
        dspy.Tool(everyinfra_video_transcript),
    ]
