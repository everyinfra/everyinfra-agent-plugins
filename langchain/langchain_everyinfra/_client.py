"""Internal HTTP client for EveryInfra Gateway with async job polling & exponential backoff."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, Optional

DEFAULT_BASE_URL = "https://api.everyinfra.com"
USER_AGENT = "langchain-everyinfra/0.1.4"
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


class EveryInfraAPIError(RuntimeError):
    """Raised when the EveryInfra API returns a non-retryable error or times out."""

    def __init__(self, message: str, status_code: Optional[int] = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class EveryInfraClient:
    """Zero-dependency HTTP client for EveryInfra with async polling and backoff."""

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

    def _headers(self, idempotency_key: Optional[str] = None) -> Dict[str, str]:
        if not self.api_key:
            raise EveryInfraAPIError(
                "Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-lc-key-b1"
            )
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        }
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return headers

    def _request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        max_attempts = (len(RETRY_DELAYS_SECS) + 1) if self.enable_retry else 1
        last_err: Optional[Exception] = None

        for attempt in range(max_attempts):
            req = urllib.request.Request(
                url=url,
                data=data,
                headers=self._headers(idempotency_key),
                method=method,
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                    return json.loads(raw) if raw.strip() else {}
            except urllib.error.HTTPError as exc:
                last_err = exc
                err_body = exc.read().decode("utf-8", errors="replace")[:500]
                if exc.code in RETRYABLE_STATUS_CODES and attempt < max_attempts - 1:
                    time.sleep(RETRY_DELAYS_SECS[attempt])
                    continue
                raise EveryInfraAPIError(
                    f"HTTP {exc.code} from {path}: {err_body}", status_code=exc.code
                ) from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_err = exc
                if attempt < max_attempts - 1:
                    time.sleep(RETRY_DELAYS_SECS[attempt])
                    continue
                raise EveryInfraAPIError(f"Network error calling {path}: {exc}") from exc

        raise EveryInfraAPIError(f"Request failed: {last_err}")

    @staticmethod
    def _extract_pending_job_id(payload: Dict[str, Any]) -> Optional[str]:
        job_id = payload.get("job_id")
        if not isinstance(job_id, str) and isinstance(payload.get("data"), dict):
            job_id = payload["data"].get("job_id")
        if not isinstance(job_id, str) or not job_id:
            return None
        status = str(
            payload.get("status")
            or (payload.get("data", {}).get("status") if isinstance(payload.get("data"), dict) else "")
        ).lower()
        if status in TERMINAL_JOB_STATUSES:
            return None
        return job_id

    def _poll_job(self, job_id: str) -> Dict[str, Any]:
        deadline = time.monotonic() + max(10.0, self.async_timeout)
        encoded = urllib.parse.quote(job_id, safe="")
        while time.monotonic() < deadline:
            time.sleep(max(0.5, self.poll_interval))
            resp = self._request("GET", f"/api/v1/jobs/{encoded}")
            status = str(
                resp.get("status")
                or (resp.get("data", {}).get("status") if isinstance(resp.get("data"), dict) else "")
            ).lower()
            if status in TERMINAL_JOB_STATUSES:
                return resp
        raise EveryInfraAPIError(
            f"EveryInfra async job '{job_id}' did not finish within {self.async_timeout}s"
        )

    def call_data(
        self,
        platform: str,
        action: str,
        params: Dict[str, Any],
        mode: Optional[str] = None,
        auto_poll: bool = True,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {"platform": platform, "action": action, "params": params}
        if mode:
            body["mode"] = mode
        resp = self._request(
            "POST",
            "/api/v1/social",
            body=body,
            idempotency_key=f"lc-{uuid.uuid4().hex[:16]}",
        )
        if auto_poll:
            job_id = self._extract_pending_job_id(resp)
            if job_id:
                return self._poll_job(job_id)
        return resp

    def call_search(
        self,
        tool: str,
        params: Dict[str, Any],
        auto_poll: bool = True,
    ) -> Dict[str, Any]:
        resp = self._request(
            "POST",
            "/api/v1/search",
            body={"tool": tool, "params": params},
            idempotency_key=f"lc-{uuid.uuid4().hex[:16]}",
        )
        if auto_poll:
            job_id = self._extract_pending_job_id(resp)
            if job_id:
                return self._poll_job(job_id)
        return resp

    def call_transcript(
        self,
        platform: str,
        url: str,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        plat = platform.strip().lower()
        if plat not in TRANSCRIPT_PLATFORM_ACTIONS:
            supported = ", ".join(sorted(TRANSCRIPT_PLATFORM_ACTIONS))
            raise ValueError(
                f"Unsupported transcript platform '{platform}'. Supported platforms: {supported}"
            )
        params: Dict[str, Any] = dict(extra_params or {})
        params["url"] = url
        return self.call_data(plat, TRANSCRIPT_PLATFORM_ACTIONS[plat], params)
