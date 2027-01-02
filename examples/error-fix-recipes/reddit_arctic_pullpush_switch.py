#!/usr/bin/env python3
"""Zero-dependency HTTP migration script for Reddit data when archive mirrors or OAuth break.
No Reddit OAuth app review, no headless browser, 26 synchronous endpoints.
Live USD rates: subreddit_posts / post_detail / user_posts / posts_batch $0.556/1K,
search / comments / profile $0.792/1K. $10 min USD top-up, no monthly subscription.
Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/en/reddit-api/pricing?ref=d4-rd-outage-b1
Docs: https://everyinfra.com/en/reddit-api?ref=d4-rd-outage-b1
Prepaid: https://everyinfra.com/en/prepaid?ref=d4-rd-outage-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
ACTIONS = (
    "subreddit_posts",
    "search",
    "post_detail",
    "comments",
    "user_posts",
    "profile",
    "posts_batch",
)


def build_payload(action: str, target: str) -> dict:
    if action == "subreddit_posts":
        params = {"subreddit": target}
    elif action == "search":
        params = {"keyword": target}
    elif action in ("post_detail", "comments"):
        params = {"url": target}
    elif action in ("user_posts", "profile"):
        params = {"username": target}
    elif action == "posts_batch":
        params = {"urls": [target]}
    else:
        raise ValueError(f"Unsupported action: {action}")
    return {"platform": "reddit", "action": action, "params": params}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--action", default="subreddit_posts", choices=ACTIONS)
    ap.add_argument("--target", default="redditdev")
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
                    "pricing_url": "https://everyinfra.com/en/reddit-api/pricing?ref=d4-rd-outage-b1", "docs_url": "https://everyinfra.com/en/reddit-api?ref=d4-rd-outage-b1",
                },
                ensure_ascii=False,
            )
        )
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print(
            "Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-rd-outage-b1",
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
