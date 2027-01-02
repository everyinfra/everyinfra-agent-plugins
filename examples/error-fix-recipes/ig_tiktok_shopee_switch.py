#!/usr/bin/env python3
"""Zero-dependency HTTP switch for Instagram, TikTok, and Shopee endpoints.
Live USD rates: Instagram hashtag/post/profile $0.556/1K, TikTok search/video/profile $0.556/1K,
Shopee shop_info $0.556/1K / product_detail $1.389/1K. No per-run minimum fee.
Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/en/instagram-api/pricing?ref=d4-dh-ig-tiktok-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"


def build_payload(platform: str, action: str, target: str) -> dict:
    if platform == "instagram":
        if action == "hashtag":
            return {"platform": "instagram", "action": action, "params": {"hashtag": target}}
        if action == "profile":
            return {"platform": "instagram", "action": action, "params": {"username": target}}
        return {"platform": "instagram", "action": action, "params": {"urls": [target]}}
    if platform == "tiktok":
        key = "keyword" if action == "search" else ("username" if action == "profile" else "url")
        return {"platform": "tiktok", "action": action, "params": {key: target}}
    if platform == "shopee":
        key = "keyword" if action == "search" else ("shop" if action == "shop_info" else "url")
        return {"platform": "shopee", "action": action, "params": {key: target}}
    raise ValueError(f"Unsupported platform: {platform}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--platform", default="instagram", choices=["instagram", "tiktok", "shopee"])
    ap.add_argument("--action", default="hashtag")
    ap.add_argument("--target", default="coffee")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    payload = build_payload(args.platform, args.action, args.target)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": SOCIAL_URL, "payload": payload, "pricing_url": "https://everyinfra.com/en/tiktok-api/pricing?ref=d4-dh-ig-tiktok-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-dh-ig-tiktok-b1", file=sys.stderr)
        return 2

    req = urllib.request.Request(
        SOCIAL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(resp.read().decode("utf-8")[:2000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
