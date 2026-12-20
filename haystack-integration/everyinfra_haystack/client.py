from __future__ import annotations

import time
import uuid
from typing import Any, Dict, Optional

import httpx

DEFAULT_BASE_URL = "https://api.everyinfra.com"
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}


class EveryInfraError(RuntimeError):
    """Raised when the EveryInfra API returns an error or an async job fails."""

    def __init__(self, message: str, status_code: Optional[int] = None, payload: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class EveryInfraClient:
    """Thin HTTP client for the EveryInfra Gateway with retries, idempotency, and async polling."""

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        max_retries: int = 3,
        poll_interval: float = 2.0,
        max_poll_seconds: float = 120.0,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError(
                "EveryInfra API key is required. Set EVERYINFRA_API_KEY or create a key at "
                "https://everyinfra.com/app?ref=d1-haystack-b1"
            )
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.poll_interval = poll_interval
        self.max_poll_seconds = max_poll_seconds
        self._external_client = http_client

    def _headers(self, idempotency_key: Optional[str] = None) -> Dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "everyinfra-haystack/0.1.0",
        }
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return headers

    def _request_json(
        self,
        method: str,
        path: str,
        json_body: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        owns_client = self._external_client is None
        client = self._external_client or httpx.Client(timeout=self.timeout)
        last_exc: Optional[Exception] = None
        try:
            for attempt in range(self.max_retries + 1):
                try:
                    resp = client.request(
                        method,
                        url,
                        headers=self._headers(idempotency_key),
                        json=json_body,
                    )
                except (httpx.TimeoutException, httpx.NetworkError) as exc:
                    last_exc = exc
                    if attempt < self.max_retries:
                        time.sleep(min(2**attempt, 8))
                        continue
                    raise EveryInfraError(f"Network error calling {path}: {exc}") from exc

                if resp.status_code in RETRYABLE_STATUS_CODES and attempt < self.max_retries:
                    retry_after = resp.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else min(2**attempt, 8)
                    time.sleep(delay)
                    continue

                try:
                    data = resp.json()
                except Exception:
                    data = {"raw_text": resp.text}

                if resp.status_code >= 400:
                    detail = data.get("detail") if isinstance(data, dict) else str(data)
                    raise EveryInfraError(
                        f"EveryInfra API error ({resp.status_code}) on {path}: {detail}",
                        status_code=resp.status_code,
                        payload=data,
                    )

                if resp.status_code == 202 and isinstance(data, dict) and data.get("job_id"):
                    return self._poll_job(client, str(data["job_id"]))

                return data if isinstance(data, dict) else {"data": data}
        finally:
            if owns_client:
                client.close()

        raise EveryInfraError(f"Request to {path} failed: {last_exc}")

    def _poll_job(self, client: httpx.Client, job_id: str) -> Dict[str, Any]:
        deadline = time.monotonic() + self.max_poll_seconds
        poll_path = f"/api/v1/social/jobs/{job_id}"
        while time.monotonic() < deadline:
            resp = client.get(f"{self.base_url}{poll_path}", headers=self._headers())
            data = resp.json() if resp.content else {}
            if resp.status_code >= 400:
                raise EveryInfraError(
                    f"Async job {job_id} failed ({resp.status_code}): {data}",
                    status_code=resp.status_code,
                    payload=data,
                )
            status = str(data.get("status", "")).lower()
            if status in {"completed", "succeeded", "done"} or (
                "data" in data and status not in {"pending", "queued", "running", "processing"}
            ):
                return data
            if status in {"failed", "error", "cancelled"}:
                raise EveryInfraError(f"Async job {job_id} ended with status '{status}'", payload=data)
            time.sleep(self.poll_interval)
        raise EveryInfraError(f"Async job {job_id} timed out after {self.max_poll_seconds}s")

    def call_platform(
        self,
        platform: str,
        action: str,
        params: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        platform_clean = platform.strip().strip("/")
        action_clean = action.strip().strip("/")
        if not platform_clean or not action_clean:
            raise ValueError("Both 'platform' and 'action' must be non-empty strings.")
        key = idempotency_key or str(uuid.uuid4())
        return self._request_json(
            "POST",
            f"/api/v1/social/{platform_clean}/{action_clean}",
            json_body=params or {},
            idempotency_key=key,
        )

    def search(
        self,
        tool: str,
        params: Dict[str, Any],
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        payload = {"tool": tool.strip(), **params}
        key = idempotency_key or str(uuid.uuid4())
        return self._request_json(
            "POST",
            "/api/v1/search",
            json_body=payload,
            idempotency_key=key,
        )
