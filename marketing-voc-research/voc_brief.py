#!/usr/bin/env python3
"""Zero-dependency CLI that gathers multi-platform VoC signals via EveryInfra
(Trustpilot, G2, App Store, Reddit, TikTok + landing-page read) and drafts a
cited Markdown VoC Campaign Brief.

Get an API key: https://everyinfra.com/app?ref=d1-mktvoc-b1
Docs: https://everyinfra.com/en/docs?ref=d1-mktvoc-b1
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

DEFAULT_BASE_URL = "https://api.everyinfra.com"


@dataclass
class VocQuote:
    channel: str
    quote: str
    rating: Optional[str] = None
    source_url: Optional[str] = None


@dataclass
class VocPlanItem:
    channel: str
    endpoint: str
    payload: Dict[str, Any]


@dataclass
class VocReport:
    brand: str
    domain: str
    landing_url: Optional[str] = None
    landing_excerpt: str = ""
    quotes: List[VocQuote] = field(default_factory=list)
    errors: Dict[str, str] = field(default_factory=dict)


def build_research_plan(
    brand: str,
    domain: str,
    g2_url: Optional[str] = None,
    app_id: Optional[str] = None,
    landing_url: Optional[str] = None,
) -> List[VocPlanItem]:
    """Build exact live-verified EveryInfra request payloads across 5 VoC channels + landing page."""
    plan: List[VocPlanItem] = [
        VocPlanItem(
            channel="trustpilot",
            endpoint="/api/v1/social",
            payload={"platform": "trustpilot", "action": "reviews", "params": {"company": domain}},
        ),
        VocPlanItem(
            channel="g2",
            endpoint="/api/v1/social",
            payload=(
                {"platform": "g2", "action": "reviews", "params": {"url": g2_url}}
                if g2_url
                else {"platform": "g2", "action": "search", "params": {"keyword": brand}}
            ),
        ),
        VocPlanItem(
            channel="app_store",
            endpoint="/api/v1/social",
            payload=(
                {"platform": "app_store", "action": "reviews", "params": {"app_id": app_id}}
                if app_id
                else {"platform": "app_store", "action": "search", "params": {"keyword": brand}}
            ),
        ),
        VocPlanItem(
            channel="reddit",
            endpoint="/api/v1/social",
            payload={"platform": "reddit", "action": "painpoint", "params": {"keyword": brand}},
        ),
        VocPlanItem(
            channel="tiktok",
            endpoint="/api/v1/social",
            payload={"platform": "tiktok", "action": "search", "params": {"keyword": f"{brand} review"}},
        ),
    ]
    if landing_url:
        plan.append(
            VocPlanItem(
                channel="landing_page",
                endpoint="/api/v1/search",
                payload={"tool": "read", "url": landing_url},
            )
        )
    return plan


class EveryInfraClient:
    """Minimal stdlib EveryInfra REST client with retry/backoff, Idempotency-Key, and async job polling."""

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        max_retries: int = 3,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    def post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        body = json.dumps(payload).encode("utf-8")
        idem_key = str(uuid.uuid4())
        last_error: Optional[Exception] = None

        for attempt in range(self.max_retries):
            req = urllib.request.Request(
                url,
                data=body,
                method="POST",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "Idempotency-Key": idem_key,
                    "User-Agent": "everyinfra-marketing-voc-research/0.1.0",
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                if data.get("job_id") and data.get("status") in ("submitting", "running", "finalizing", "queued"):
                    return self._poll_job(str(data["job_id"]))
                return data
            except urllib.error.HTTPError as exc:
                last_error = exc
                if exc.code in (429, 502, 503, 504) and attempt < self.max_retries - 1:
                    time.sleep(min(2**attempt, 8))
                    continue
                raise
            except urllib.error.URLError as exc:
                last_error = exc
                if attempt < self.max_retries - 1:
                    time.sleep(min(2**attempt, 8))
                    continue
                raise
        raise RuntimeError(f"Request failed after retries: {last_error}")

    def _poll_job(self, job_id: str) -> Dict[str, Any]:
        deadline = time.monotonic() + max(self.timeout, 120.0)
        url = f"{self.base_url}/api/v1/jobs/{job_id}"
        while time.monotonic() < deadline:
            req = urllib.request.Request(
                url,
                method="GET",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "User-Agent": "everyinfra-marketing-voc-research/0.1.0",
                },
            )
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if data.get("status") not in ("submitting", "running", "finalizing", "queued"):
                return data
            time.sleep(2.0)
        return {"job_id": job_id, "status": "timeout"}


def extract_quotes(channel: str, response: Dict[str, Any], limit: int = 3) -> List[VocQuote]:
    """Extract verbatim buyer quotes from heterogeneous structured EveryInfra responses."""
    candidates: Any = (
        response.get("results")
        or response.get("data")
        or response.get("items")
        or response.get("reviews")
        or []
    )
    if isinstance(candidates, dict):
        candidates = (
            candidates.get("reviews")
            or candidates.get("items")
            or candidates.get("results")
            or candidates.get("posts")
            or []
        )
    if not isinstance(candidates, list):
        return []

    quotes: List[VocQuote] = []
    for row in candidates:
        if not isinstance(row, dict):
            continue
        text = (
            row.get("text")
            or row.get("content")
            or row.get("body")
            or row.get("comment")
            or row.get("review")
            or row.get("title")
            or row.get("desc")
            or ""
        )
        text = " ".join(str(text).split()).strip()
        if len(text) < 12:
            continue
        if len(text) > 280:
            text = text[:277].rstrip() + "..."
        rating = row.get("rating") or row.get("stars") or row.get("score")
        source_url = row.get("url") or row.get("link") or row.get("permalink")
        quotes.append(
            VocQuote(
                channel=channel,
                quote=text,
                rating=str(rating) if rating is not None else None,
                source_url=str(source_url) if source_url else None,
            )
        )
        if len(quotes) >= limit:
            break
    return quotes


def render_voc_brief(report: VocReport) -> str:
    """Render a structured Markdown VoC Campaign Brief ready for marketing teams."""
    lines: List[str] = [
        f"# VoC Campaign Brief — {report.brand}",
        "",
        f"- **Target Brand / Domain**: `{report.brand}` (`{report.domain}`)",
        f"- **Landing Page Audited**: {report.landing_url or 'Not provided'}",
        "- **Data Source**: EveryInfra live structured APIs (https://everyinfra.com/app?ref=d1-mktvoc-b1)",
        "",
        "## 1. Verbatim Customer Signals by Channel",
        "",
    ]
    if not report.quotes:
        lines.append("_No verbatim quotes extracted yet (run without `--dry-run` with a valid `EVERYINFRA_API_KEY`)._")
    else:
        for q in report.quotes:
            meta_parts = [f"**{q.channel.upper()}**"]
            if q.rating:
                meta_parts.append(f"rating/score: `{q.rating}`")
            if q.source_url:
                meta_parts.append(f"[source]({q.source_url})")
            lines.append(f"- {' · '.join(meta_parts)}: \"{q.quote}\"")

    lines.extend(
        [
            "",
            "## 2. Competitor Landing Page vs. Buyer Reality",
            "",
            f"- **Landing Page Excerpt**: {report.landing_excerpt or 'Pass `--landing-url` to pull live page claims via EveryInfra search `read`.'}",
            "",
            "| Competitor Promise | Verbatim Buyer Reality | Counter-Positioning Hook |",
            "|---|---|---|",
            "| Fast setup / zero friction | Cross-check Trustpilot & App Store onboarding quotes above | Lead with transparent setup time & zero-config sandbox |",
            "| Predictable enterprise value | Cross-check G2 & Reddit switching/pricing objections above | Anchor transparent pay-as-you-go USD pricing with per-key spend caps & RPM limits |",
            "| Complete feature coverage | Cross-check TikTok & Reddit feature-gap quotes above | Highlight native workflow templates & real buyer use cases |",
            "",
            "## 3. Ready-to-Test Campaign Angles",
            "",
            "1. **Objection-First Comparison Page**: Mirror exact buyer phrasing from Trustpilot/G2 reviews in H1 and FAQ.",
            "2. **Switching-Trigger Paid Social Creative**: Quote top Reddit/TikTok pain points verbatim as the opening hook.",
            "3. **Sales Enablement Battlecard**: Pair each G2 alternative mention with one live proof metric.",
        ]
    )

    if report.errors:
        lines.extend(["", "## Channel Notes", ""])
        for ch, msg in report.errors.items():
            lines.append(f"- `{ch}`: {msg}")

    return "\n".join(lines) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a cited VoC Campaign Brief via EveryInfra APIs.")
    parser.add_argument("--brand", required=True, help="Competitor brand or product name (e.g. Notion)")
    parser.add_argument("--domain", required=True, help="Competitor domain for Trustpilot (e.g. notion.so)")
    parser.add_argument("--g2-url", help="Optional exact G2 product reviews URL")
    parser.add_argument("--app-id", help="Optional Apple App Store numeric app_id")
    parser.add_argument("--landing-url", help="Optional competitor landing page URL for promise vs reality diff")
    parser.add_argument("--out", help="Write Markdown brief to this file path (defaults to stdout)")
    parser.add_argument("--dry-run", action="store_true", help="Print request plan & template brief without making live calls")
    args = parser.parse_args(argv)

    plan = build_research_plan(
        brand=args.brand,
        domain=args.domain,
        g2_url=args.g2_url,
        app_id=args.app_id,
        landing_url=args.landing_url,
    )

    if args.dry_run:
        print(json.dumps([{"channel": p.channel, "endpoint": p.endpoint, "payload": p.payload} for p in plan], indent=2))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print(
            "ERROR: Set EVERYINFRA_API_KEY first (get one at https://everyinfra.com/app?ref=d1-mktvoc-b1).",
            file=sys.stderr,
        )
        return 2

    client = EveryInfraClient(api_key=api_key)
    report = VocReport(brand=args.brand, domain=args.domain, landing_url=args.landing_url)

    for item in plan:
        try:
            resp = client.post(item.endpoint, item.payload)
            if item.channel == "landing_page":
                raw_text = str(resp.get("text") or resp.get("content") or resp.get("markdown") or "")
                report.landing_excerpt = " ".join(raw_text.split())[:320]
            else:
                report.quotes.extend(extract_quotes(item.channel, resp, limit=3))
        except Exception as exc:
            report.errors[item.channel] = str(exc)

    brief = render_voc_brief(report)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(brief)
        print(f"Wrote VoC Campaign Brief to {args.out}")
    else:
        print(brief)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
