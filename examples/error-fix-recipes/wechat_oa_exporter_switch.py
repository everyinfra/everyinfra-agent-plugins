#!/usr/bin/env python3
"""Zero-dependency HTTP migration script for WeChat Official Accounts (wechat_oa).
Replaces discontinued local exporters with hosted JSON endpoints (no WeChat QR login).
Live USD rates: article_detail / article_metrics $5.556/1K, article_comments $6.764/1K,
article_search / account_articles / account_profile $8.00/1K, account_search $16.00/1K.
$10 min USD top-up, no monthly subscription. Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/wechat-oa-api/pricing?ref=d4-wx-exporter-b1
MCP: https://everyinfra.com/mcp-server/wechat-oa?ref=d4-wx-exporter-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
ACTIONS = (
    "article_search",
    "account_search",
    "account_articles",
    "account_profile",
    "article_detail",
    "article_metrics",
    "article_comments",
)


def build_payload(action: str, target: str) -> dict:
    if action in ("article_search", "account_search"):
        params = {"keyword": target}
    elif action in ("account_articles", "account_profile"):
        params = {"account": target}
    elif action in ("article_detail", "article_metrics", "article_comments"):
        params = {"url": target}
    else:
        raise ValueError(f"Unsupported action: {action}")
    return {"platform": "wechat_oa", "action": action, "params": params}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--action", default="article_search", choices=ACTIONS)
    ap.add_argument("--target", default="AI Agent")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    payload = build_payload(args.action, args.target)
    if args.dry_run:
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "url": SOCIAL_URL,
                    "payload": payload,
                    "pricing_url": "https://everyinfra.com/wechat-oa-api/pricing?ref=d4-wx-exporter-b1",
                },
                ensure_ascii=False,
            )
        )
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print(
            "Set EVERYINFRA_API_KEY first: https://everyinfra.com/prepaid?ref=d4-wx-exporter-b1",
            file=sys.stderr,
        )
        return 2

    req = urllib.request.Request(
        SOCIAL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw = resp.read().decode("utf-8")
        print(raw[:2400])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
