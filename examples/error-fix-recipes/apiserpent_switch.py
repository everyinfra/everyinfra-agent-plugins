#!/usr/bin/env python3
"""Drop-in HTTP switch for web search, AI Overview/Mode, Maps, and LinkedIn APIs.
Live USD rates: 16 AI search tools (web/news/deep/read/etc.) $0.694/1K (crosscheck $2.778/1K),
Google AI Overview/Mode $1.25/1K, Google Maps Reviews $1.389/1K, LinkedIn company_profile $0.556/1K.
No $5,000 deposit lock ($10 min USD top-up). Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/en/search/web?ref=d4-dh-apiserpent-b1
Prepaid: https://everyinfra.com/en/prepaid?ref=d4-dh-apiserpent-b1
"""
import argparse, json, os, sys, urllib.request

SEARCH_URL = "https://api.everyinfra.com/api/v1/search"
SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"


def post_json(url: str, payload: dict, api_key: str) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_request(mode: str, query: str) -> tuple[str, dict]:
    if mode == "web":
        return SEARCH_URL, {"tool": "web", "params": {"q": query, "num": 10}}
    if mode == "news":
        return SEARCH_URL, {"tool": "news", "params": {"q": query, "num": 10}}
    if mode == "ai_overview":
        return SOCIAL_URL, {"platform": "google_ai_overview", "action": "answer", "params": {"prompts": [query]}}
    if mode == "ai_mode":
        return SOCIAL_URL, {"platform": "google_ai_mode", "action": "answer", "params": {"prompts": [query]}}
    if mode == "maps":
        return SOCIAL_URL, {"platform": "google_maps_reviews", "action": "search", "params": {"keyword": query}}
    if mode == "linkedin_company":
        return SOCIAL_URL, {"platform": "linkedin", "action": "company_profile", "params": {"company": query}}
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="web", choices=["web", "news", "ai_overview", "ai_mode", "maps", "linkedin_company"])
    ap.add_argument("--query", default="web scraping api pricing 2027")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    url, payload = build_request(args.mode, args.query)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": url, "payload": payload, "pricing_url": "https://everyinfra.com/en/search/web?ref=d4-dh-apiserpent-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-dh-apiserpent-b1", file=sys.stderr)
        return 2

    data = post_json(url, payload, api_key)
    print(json.dumps(data, ensure_ascii=False)[:2000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
