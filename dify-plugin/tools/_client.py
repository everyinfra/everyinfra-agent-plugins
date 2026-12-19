"""Shared zero-dependency EveryInfra HTTP client for Dify plugin tools."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, Optional

BASE_URL = "https://api.everyinfra.com"
USER_AGENT = "everyinfra-dify-plugin/0.1.1"
RETRYABLE_CODES = {429, 502, 503, 504}
RETRY_DELAYS = (2.0, 5.0, 12.0)
IN_PROGRESS_STATUSES = {"queued", "pending", "running", "in_progress", "processing"}

TRANSCRIPT_ACTIONS = {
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


def request_everyinfra(
    api_key: str,
    method: str,
    path: str,
    body: Optional[Dict[str, Any]] = None,
    auto_poll: bool = True,
    timeout: float = 60.0,
    async_timeout: float = 240.0,
) -> Dict[str, Any]:
    idem = f"dify-{uuid.uuid4().hex[:16]}"
    resp = _send_with_retry(api_key, method, path, body, idem, timeout)
    if not auto_poll:
        return resp
    job_id = resp.get("job_id")
    if not isinstance(job_id, str) and isinstance(resp.get("data"), dict):
        job_id = resp["data"].get("job_id")
    status = str(
        resp.get("status")
        or (resp.get("data", {}).get("status") if isinstance(resp.get("data"), dict) else "")
    ).lower()
    if isinstance(job_id, str) and job_id and (not status or status in IN_PROGRESS_STATUSES):
        deadline = time.monotonic() + async_timeout
        encoded = urllib.parse.quote(job_id, safe="")
        while time.monotonic() < deadline:
            time.sleep(3.0)
            poll = _send_with_retry(api_key, "GET", f"/api/v1/jobs/{encoded}", None, None, timeout)
            pstatus = str(
                poll.get("status")
                or (poll.get("data", {}).get("status") if isinstance(poll.get("data"), dict) else "")
            ).lower()
            if pstatus and pstatus not in IN_PROGRESS_STATUSES:
                return poll
        raise RuntimeError(f"EveryInfra async job '{job_id}' timed out after {async_timeout}s")
    return resp


def _send_with_retry(
    api_key: str,
    method: str,
    path: str,
    body: Optional[Dict[str, Any]],
    idem_key: Optional[str],
    timeout: float,
) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
    }
    if idem_key:
        headers["Idempotency-Key"] = idem_key
    data = json.dumps(body).encode("utf-8") if body is not None else None
    last_err: Optional[Exception] = None
    for attempt in range(len(RETRY_DELAYS) + 1):
        req = urllib.request.Request(f"{BASE_URL}{path}", data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in RETRYABLE_CODES and attempt < len(RETRY_DELAYS):
                time.sleep(RETRY_DELAYS[attempt])
                continue
            detail = exc.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"EveryInfra HTTP {exc.code} on {path}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            if attempt < len(RETRY_DELAYS):
                time.sleep(RETRY_DELAYS[attempt])
                continue
            raise RuntimeError(f"EveryInfra network error on {path}: {exc}") from exc
    raise RuntimeError(f"EveryInfra request failed: {last_err}")
