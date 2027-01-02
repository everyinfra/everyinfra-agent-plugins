#!/usr/bin/env python3
"""Drop-in HTTP fix for Amazon regional (JP/ES/IT/US) & Capterra parser/anti-bot breaking changes.
Live USD rates: Amazon search $2.24/1K, Amazon reviews/profile/bestsellers $1.39/1K,
Capterra reviews/category $1.39/1K. Pure USD pay-as-you-go ($10 min top-up).
Failed synchronous calls are not charged.
Amazon API: https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1
Capterra API: https://everyinfra.com/en/capterra-api?ref=d1-rad-amzcap-b1
Prepaid Key: https://everyinfra.com/en/prepaid?ref=d1-rad-amzcap-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
REF_URL = "https://everyinfra.com/en/prepaid?ref=d1-rad-amzcap-b1"
REVIEW_DOMAINS = (
    "amazon.com", "amazon.co.uk", "amazon.de", "amazon.fr", "amazon.it",
    "amazon.es", "amazon.ca", "amazon.com.au", "amazon.in", "amazon.co.jp", "amazon.sg",
)


def post_json(url: str, payload: dict, api_key: str) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "everyinfra-recipe-amzcap/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_request(mode: str, target: str, domain: str) -> tuple[str, dict, str]:
    if mode == "amazon_search":
        return (
            SOCIAL_URL,
            {"platform": "amazon", "action": "search", "params": {"keyword": target or "wireless earbuds", "domain": domain}},
            "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
        )
    if mode == "amazon_reviews":
        if domain not in REVIEW_DOMAINS:
            raise ValueError(f"amazon.reviews supports 11 stores only: {', '.join(REVIEW_DOMAINS)} (got {domain})")
        return (
            SOCIAL_URL,
            {"platform": "amazon", "action": "reviews", "params": {"url": target or f"https://www.{domain}/dp/B0BSHF7WHW", "domain": domain}},
            "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
        )
    if mode == "amazon_profile":
        return (
            SOCIAL_URL,
            {"platform": "amazon", "action": "profile", "params": {"url": target or f"https://www.{domain}/dp/B0BSHF7WHW"}},
            "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
        )
    if mode == "amazon_bestsellers":
        return (
            SOCIAL_URL,
            {"platform": "amazon", "action": "bestsellers", "params": {"keyword": target or "electronics"}},
            "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
        )
    if mode == "capterra_reviews":
        return (
            SOCIAL_URL,
            {"platform": "capterra", "action": "reviews", "params": {"company": target or "notion"}},
            "https://everyinfra.com/en/capterra-api?ref=d1-rad-amzcap-b1",
        )
    if mode == "capterra_category":
        return (
            SOCIAL_URL,
            {"platform": "capterra", "action": "category", "params": {"category": target or "crm"}},
            "https://everyinfra.com/en/capterra-api?ref=d1-rad-amzcap-b1",
        )
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Amazon regional (JP/ES/IT/US) & Capterra breaking-change drop-in script")
    ap.add_argument(
        "--mode",
        default="amazon_search",
        choices=["amazon_search", "amazon_reviews", "amazon_profile", "amazon_bestsellers", "capterra_reviews", "capterra_category"],
    )
    ap.add_argument("--target", default="", help="Keyword, product URL, company slug, or category slug")
    ap.add_argument("--domain", default="amazon.co.jp", help="Amazon store domain (supported across search & reviews: amazon.co.jp, amazon.es, amazon.it, amazon.com, amazon.co.uk, amazon.de, amazon.fr, amazon.ca, amazon.com.au, amazon.in, amazon.sg)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    url, payload, docs_url = build_request(args.mode, args.target, args.domain)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": url, "payload": payload, "docs_url": docs_url, "prepaid_url": REF_URL}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print(f"Set EVERYINFRA_API_KEY first: {REF_URL}", file=sys.stderr)
        return 2

    data = post_json(url, payload, api_key)
    print(json.dumps(data, ensure_ascii=False)[:2000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
