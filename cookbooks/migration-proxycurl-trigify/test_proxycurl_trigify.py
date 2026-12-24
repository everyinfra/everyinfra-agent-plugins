"""100% offline mocked unit tests (httpx.MockTransport, zero external network calls)."""

from __future__ import annotations

import json
import httpx
import pytest

from proxycurl_dropin import (
    ProxycurlCompatClient,
    TrigifySignalMonitor,
    extract_linkedin_slug,
)


def test_slug_extraction_handles_urls_and_bare_slugs() -> None:
    assert extract_linkedin_slug("https://www.linkedin.com/in/satyanadella/", "in") == "satyanadella"
    assert extract_linkedin_slug("linkedin.com/company/openai/about", "company") == "openai"
    assert extract_linkedin_slug("stripe", "company") == "stripe"
    with pytest.raises(ValueError):
        extract_linkedin_slug("   ", "in")


def test_missing_api_key_prints_auth_md_flywheel(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EVERYINFRA_API_KEY", raising=False)
    with pytest.raises(ValueError) as exc:
        ProxycurlCompatClient()
    msg = str(exc.value)
    assert "https://everyinfra.com/auth.md" in msg
    assert "catalog?compact=1" in msg


def test_proxycurl_dropin_person_company_search_employees_offline() -> None:
    recorded: list[tuple[str, str, dict, str | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode("utf-8")) if request.content else {}
        recorded.append((request.method, request.url.path, body, request.headers.get("Idempotency-Key")))
        return httpx.Response(200, json={"ok": True, "data": {"action": body.get("action")}})

    transport = httpx.MockTransport(handler)
    with ProxycurlCompatClient("demo-key-offline-mock", transport=transport, sleep_fn=lambda _: None) as pc:
        r1 = pc.get_person_profile("https://www.linkedin.com/in/satyanadella/")
        r2 = pc.get_company_profile("https://www.linkedin.com/company/openai/")
        r3 = pc.search_people("VP of Engineering", location="San Francisco")
        r4 = pc.list_company_employees("https://www.linkedin.com/company/stripe/", location="United States")

    assert [r["data"]["action"] for r in (r1, r2, r3, r4)] == [
        "person_profile",
        "company_profile",
        "profile_search",
        "employees",
    ]
    assert recorded[0][1] == "/api/v1/social"
    assert recorded[0][2] == {
        "platform": "linkedin",
        "action": "person_profile",
        "params": {"username": "satyanadella", "full_profile": True},
    }
    assert recorded[0][3] and recorded[0][3].startswith("ei-li-person_profile-")
    assert recorded[1][2]["params"] == {"company": "openai"}
    assert recorded[2][2]["params"] == {"keyword": "VP of Engineering", "location": "San Francisco"}
    assert recorded[3][2]["params"] == {"company": "stripe", "location": "United States"}


def test_trigify_async_comments_polls_job_id_offline() -> None:
    calls: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path))
        if request.method == "POST":
            return httpx.Response(202, json={"status": "queued", "job_id": "job_li_cmt_001"})
        if len(calls) == 2:
            return httpx.Response(200, json={"status": "running", "job_id": "job_li_cmt_001"})
        return httpx.Response(
            200,
            json={"status": "succeeded", "job_id": "job_li_cmt_001", "data": [{"author": "alice"}]},
        )

    transport = httpx.MockTransport(handler)
    with TrigifySignalMonitor("demo-key-offline-mock", transport=transport, sleep_fn=lambda _: None) as trig:
        res = trig.get_post_comments("https://www.linkedin.com/posts/example-123", num_comments=25)

    assert res["status"] == "succeeded"
    assert res["data"] == [{"author": "alice"}]
    assert calls == [
        ("POST", "/api/v1/social"),
        ("GET", "/api/v1/jobs/job_li_cmt_001"),
        ("GET", "/api/v1/jobs/job_li_cmt_001"),
    ]


def test_trigify_ads_and_transcript_with_503_retry_offline() -> None:
    attempts = {"count": 0}
    seen_idem: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["count"] += 1
        seen_idem.append(request.headers.get("Idempotency-Key", ""))
        if attempts["count"] == 1:
            return httpx.Response(503, json={"error": "temporary gateway timeout"})
        body = json.loads(request.content.decode("utf-8"))
        return httpx.Response(200, json={"ok": True, "action": body["action"], "params": body["params"]})

    transport = httpx.MockTransport(handler)
    with TrigifySignalMonitor("demo-key-offline-mock", transport=transport, sleep_fn=lambda _: None) as trig:
        ads = trig.watch_linkedin_ads(keyword="AI workflow", countries="US")
        tx = trig.get_video_transcript("https://www.linkedin.com/posts/demo-video-456")

    assert ads["action"] == "ads"
    assert ads["params"] == {"keyword": "AI workflow", "countries": "US"}
    assert seen_idem[0] == seen_idem[1]  # retry preserves identical Idempotency-Key
    assert tx["action"] == "transcript"
    assert tx["params"] == {"url": "https://www.linkedin.com/posts/demo-video-456"}
