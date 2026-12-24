"""Drop-in Python migration adapters for Proxycurl and Trigify using EveryInfra's live LinkedIn APIs.

All requests target POST https://api.everyinfra.com/api/v1/social with automatic
Idempotency-Key headers, exponential backoff on 429/502/503/504, and automatic
GET /api/v1/jobs/{job_id} polling for async actions such as linkedin/comments.
"""

from __future__ import annotations

import os
import re
import time
import uuid
from typing import Any, Callable
from urllib.parse import urlparse

import httpx

DEFAULT_BASE_URL = "https://api.everyinfra.com"
AUTH_GUIDE_URL = "https://everyinfra.com/auth.md"
CATALOG_URL = "https://api.everyinfra.com/api/v1/social/catalog?compact=1"
RETRYABLE_STATUSES = {429, 502, 503, 504}
TERMINAL_JOB_STATUSES = {"succeeded", "failed", "cancelled", "canceled", "expired", "refunded"}


def extract_linkedin_slug(value: str, expected_prefix: str) -> str:
    """Convert a full LinkedIn URL (or bare slug) into the exact slug expected by EveryInfra."""
    raw = (value or "").strip()
    if not raw:
        raise ValueError(f"Expected a LinkedIn {expected_prefix} URL or slug, got empty string.")
    if "://" in raw or raw.startswith("linkedin.com") or raw.startswith("www.linkedin.com"):
        parsed = urlparse(raw if "://" in raw else f"https://{raw}")
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0].lower() in {expected_prefix.lower(), "in", "company", "school"}:
            return parts[1].strip()
        if parts:
            return parts[-1].strip()
    return re.sub(r"^/+|/+$", "", raw)


class EveryInfraLinkedInBase:
    """Shared HTTP client with Idempotency-Key, retry backoff, and async job_id polling."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 45.0,
        max_retries: int = 3,
        poll_interval_secs: float = 2.0,
        poll_timeout_secs: float = 120.0,
        transport: httpx.BaseTransport | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        self.api_key = (api_key or os.getenv("EVERYINFRA_API_KEY", "")).strip()
        if not self.api_key:
            raise ValueError(
                "Missing EVERYINFRA_API_KEY. Get an instant key or auth guide at "
                f"{AUTH_GUIDE_URL} (live catalog: {CATALOG_URL})."
            )
        self.base_url = base_url.rstrip("/")
        self.max_retries = max_retries
        self.poll_interval_secs = poll_interval_secs
        self.poll_timeout_secs = poll_timeout_secs
        self._sleep = sleep_fn
        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            transport=transport,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "everyinfra-cookbook-proxycurl-trigify/1.0",
            },
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> EveryInfraLinkedInBase:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def _request_with_retry(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        delays = (1.0, 2.5, 5.0)
        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                resp = self._client.request(method, path, json=json_body, headers=headers)
                if resp.status_code in RETRYABLE_STATUSES and attempt < self.max_retries:
                    self._sleep(delays[min(attempt, len(delays) - 1)])
                    continue
                resp.raise_for_status()
                return resp.json()
            except httpx.TransportError as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    self._sleep(delays[min(attempt, len(delays) - 1)])
                    continue
                raise
        assert last_exc is not None
        raise last_exc

    def _poll_job(self, job_id: str) -> dict[str, Any]:
        deadline = time.monotonic() + max(5.0, self.poll_timeout_secs)
        while time.monotonic() < deadline:
            self._sleep(self.poll_interval_secs)
            job = self._request_with_retry("GET", f"/api/v1/jobs/{job_id}")
            status = str(job.get("status") or (job.get("data") or {}).get("status") or "").lower()
            if status in TERMINAL_JOB_STATUSES:
                return job
        raise TimeoutError(f"EveryInfra async job {job_id} did not finish within {self.poll_timeout_secs}s")

    def call_linkedin(self, action: str, params: dict[str, Any], *, auto_poll: bool = True) -> dict[str, Any]:
        clean_params = {k: v for k, v in params.items() if v is not None and v != ""}
        idem_key = f"ei-li-{action}-{uuid.uuid4().hex[:16]}"
        resp = self._request_with_retry(
            "POST",
            "/api/v1/social",
            json_body={"platform": "linkedin", "action": action, "params": clean_params},
            headers={"Idempotency-Key": idem_key},
        )
        if auto_poll:
            job_id = resp.get("job_id") or (resp.get("data") or {}).get("job_id")
            status = str(resp.get("status") or (resp.get("data") or {}).get("status") or "").lower()
            if isinstance(job_id, str) and job_id and status not in TERMINAL_JOB_STATUSES:
                return self._poll_job(job_id)
        return resp


class ProxycurlCompatClient(EveryInfraLinkedInBase):
    """Drop-in replacement for discontinued Proxycurl person, company, employee, and job endpoints."""

    def get_person_profile(self, linkedin_profile_url_or_slug: str, *, full_profile: bool = True) -> dict[str, Any]:
        username = extract_linkedin_slug(linkedin_profile_url_or_slug, "in")
        return self.call_linkedin("person_profile", {"username": username, "full_profile": full_profile})

    def get_company_profile(self, linkedin_company_url_or_slug: str) -> dict[str, Any]:
        company = extract_linkedin_slug(linkedin_company_url_or_slug, "company")
        return self.call_linkedin("company_profile", {"company": company})

    def search_people(
        self,
        keyword: str,
        *,
        location: str | None = None,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        return self.call_linkedin(
            "profile_search",
            {"keyword": keyword, "location": location, "page_token": page_token},
        )

    def list_company_employees(
        self,
        linkedin_company_url_or_slug: str,
        *,
        location: str | None = None,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        company = extract_linkedin_slug(linkedin_company_url_or_slug, "company")
        return self.call_linkedin(
            "employees",
            {"company": company, "location": location, "page_token": page_token},
        )

    def search_companies(self, keyword: str) -> dict[str, Any]:
        return self.call_linkedin("company_search", {"keyword": keyword})

    def search_jobs(
        self,
        keyword: str,
        *,
        location: str | None = None,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        return self.call_linkedin(
            "jobs",
            {"keyword": keyword, "location": location, "page_token": page_token},
        )


class TrigifySignalMonitor(EveryInfraLinkedInBase):
    """Drop-in replacement for Trigify LinkedIn social listening, commenter triggers, and ad radar."""

    def watch_keyword_posts(
        self,
        keyword: str,
        *,
        date_range: str = "past_24_hours",
        sort: str = "newest",
        page_token: str | None = None,
    ) -> dict[str, Any]:
        return self.call_linkedin(
            "search",
            {"keyword": keyword, "date_range": date_range, "sort": sort, "page_token": page_token},
        )

    def watch_person_posts(self, profile_url_or_slug: str, *, page_token: str | None = None) -> dict[str, Any]:
        username = extract_linkedin_slug(profile_url_or_slug, "in")
        return self.call_linkedin("person_posts", {"username": username, "page_token": page_token})

    def watch_company_posts(self, company_url_or_slug: str, *, page_token: str | None = None) -> dict[str, Any]:
        company = extract_linkedin_slug(company_url_or_slug, "company")
        return self.call_linkedin("company_posts", {"company": company, "page_token": page_token})

    def get_post_comments(
        self,
        post_url: str,
        *,
        num_comments: int = 50,
        sort: str = "newest",
    ) -> dict[str, Any]:
        return self.call_linkedin(
            "comments",
            {"url": post_url, "num_comments": num_comments, "sort": sort},
            auto_poll=True,
        )

    def watch_linkedin_ads(
        self,
        *,
        keyword: str | None = None,
        advertiser: str | None = None,
        countries: str | None = None,
        date_range: str | None = None,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        return self.call_linkedin(
            "ads",
            {
                "keyword": keyword,
                "advertiser": advertiser,
                "countries": countries,
                "date_range": date_range,
                "page_token": page_token,
            },
        )

    def get_video_transcript(self, post_url: str) -> dict[str, Any]:
        return self.call_linkedin("transcript", {"url": post_url})
