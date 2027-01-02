#!/usr/bin/env python3
"""Zero-cookie HTTP wrapper for Xiaohongshu ($5.556/1K) and Douyin ($0.556/1K video/profile, $8.333/1K search).
No browser cookies, no monthly subscription, failed synchronous calls are not charged.
Pricing: https://everyinfra.com/xiaohongshu-api/pricing?ref=d4-dh-okdata-xhs-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--platform", default="xiaohongshu", choices=["xiaohongshu", "douyin"])
    ap.add_argument("--action", default="search")
    ap.add_argument("--keyword", default="AI agent")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    param_key = "keyword" if args.action == "search" else "url"
    payload = {"platform": args.platform, "action": args.action, "params": {param_key: args.keyword}}
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": SOCIAL_URL, "payload": payload, "pricing_url": "https://everyinfra.com/xiaohongshu-api/pricing?ref=d4-dh-okdata-xhs-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/prepaid?ref=d4-dh-okdata-xhs-b1", file=sys.stderr)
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
