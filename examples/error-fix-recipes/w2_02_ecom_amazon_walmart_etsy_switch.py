#!/usr/bin/env python3
"""Zero-dependency HTTP switch for Amazon.com, Walmart, Etsy, and eBay structured data.
Eliminates curl-cffi bot-gate retry loops and monthly SERP subscriptions.
Live USD rates: amazon.search $2.236/1K (amazon.com), amazon.profile/reviews $1.389/1K,
walmart.search/product_detail $1.389/1K, etsy.search $1.389/1K, ebay.search $1.389/1K.
$10 min USD top-up. Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/en/amazon-api/pricing?ref=d4-w2-ecom-b1
Docs: https://everyinfra.com/en/amazon-api?ref=d4-w2-ecom-b1
Prepaid: https://everyinfra.com/en/prepaid?ref=d4-w2-ecom-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
MODES = (
    "amazon_search",
    "amazon_profile",
    "amazon_reviews",
    "walmart_search",
    "walmart_product",
    "etsy_search",
    "ebay_search",
)


def build_payload(mode: str, target: str) -> dict:
    if mode == "amazon_search":
        return {"platform": "amazon", "action": "search", "params": {"keyword": target, "domain": "amazon.com"}}
    if mode == "amazon_profile":
        return {"platform": "amazon", "action": "profile", "params": {"url": target}}
    if mode == "amazon_reviews":
        return {"platform": "amazon", "action": "reviews", "params": {"url": target, "domain": "amazon.com"}}
    if mode == "walmart_search":
        return {"platform": "walmart", "action": "search", "params": {"keyword": target}}
    if mode == "walmart_product":
        return {"platform": "walmart", "action": "product_detail", "params": {"url": target}}
    if mode == "etsy_search":
        return {"platform": "etsy", "action": "search", "params": {"keyword": target}}
    if mode == "ebay_search":
        return {"platform": "ebay", "action": "search", "params": {"keyword": target}}
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="amazon_search", choices=MODES)
    ap.add_argument("--target", default="wireless keyboard")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    payload = build_payload(args.mode, args.target)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": SOCIAL_URL, "payload": payload, "pricing_url": "https://everyinfra.com/en/amazon-api/pricing?ref=d4-w2-ecom-b1", "docs_url": "https://everyinfra.com/en/amazon-api?ref=d4-w2-ecom-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-w2-ecom-b1", file=sys.stderr)
        return 2

    req = urllib.request.Request(
        SOCIAL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        print(resp.read().decode("utf-8")[:2400])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
