#!/usr/bin/env python3
"""Drop-in HTTP fix for Weibo & Zhihu anti-bot degradation / latency spikes (zero cookies).
Live USD rates:
  - Weibo (65 sync capabilities): trending/comments/profile $0.56/1K, search/post_detail $0.81/1K
  - Zhihu (33 sync capabilities): content_detail/content_comments/profile $0.56/1K, search $0.79/1K, hot_list $0.81/1K
Pure USD pay-as-you-go ($10 min top-up). Failed synchronous calls are not charged.
Weibo Pricing: https://everyinfra.com/weibo-api/pricing?ref=d1-rad-wbzh-b1
Zhihu Pricing: https://everyinfra.com/zhihu-api/pricing?ref=d1-rad-wbzh-b1
Prepaid Key: https://everyinfra.com/prepaid?ref=d1-rad-wbzh-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
PREPAID_URL = "https://everyinfra.com/prepaid?ref=d1-rad-wbzh-b1"


def post_json(url: str, payload: dict, api_key: str) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "everyinfra-recipe-wbzh/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_request(mode: str, target: str) -> tuple[str, dict, str]:
    wb_pricing = "https://everyinfra.com/weibo-api/pricing?ref=d1-rad-wbzh-b1"
    zh_pricing = "https://everyinfra.com/zhihu-api/pricing?ref=d1-rad-wbzh-b1"
    if mode == "weibo_search":
        return SOCIAL_URL, {"platform": "weibo", "action": "search", "params": {"keyword": target or "人工智能"}}, wb_pricing
    if mode == "weibo_trending":
        return SOCIAL_URL, {"platform": "weibo", "action": "trending", "params": {}}, wb_pricing
    if mode == "weibo_post":
        return SOCIAL_URL, {"platform": "weibo", "action": "post_detail", "params": {"url": target or "https://weibo.com/1642591402/O9x0Example"}}, wb_pricing
    if mode == "weibo_comments":
        return SOCIAL_URL, {"platform": "weibo", "action": "comments", "params": {"url": target or "https://weibo.com/1642591402/O9x0Example"}}, wb_pricing
    if mode == "weibo_profile":
        return SOCIAL_URL, {"platform": "weibo", "action": "profile", "params": {"user_id": target or "1642591402"}}, wb_pricing
    if mode == "zhihu_search":
        return SOCIAL_URL, {"platform": "zhihu", "action": "search", "params": {"keyword": target or "大模型"}}, zh_pricing
    if mode == "zhihu_hot":
        return SOCIAL_URL, {"platform": "zhihu", "action": "hot_list", "params": {}}, zh_pricing
    if mode == "zhihu_detail":
        return SOCIAL_URL, {"platform": "zhihu", "action": "content_detail", "params": {"url": target or "https://www.zhihu.com/question/19550225"}}, zh_pricing
    if mode == "zhihu_comments":
        return SOCIAL_URL, {"platform": "zhihu", "action": "content_comments", "params": {"url": target or "https://www.zhihu.com/question/19550225"}}, zh_pricing
    if mode == "zhihu_profile":
        return SOCIAL_URL, {"platform": "zhihu", "action": "profile", "params": {"url": target or "https://www.zhihu.com/people/zhihuadmin"}}, zh_pricing
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Weibo & Zhihu anti-bot degradation drop-in script")
    ap.add_argument(
        "--mode",
        default="weibo_search",
        choices=[
            "weibo_search", "weibo_trending", "weibo_post", "weibo_comments", "weibo_profile",
            "zhihu_search", "zhihu_hot", "zhihu_detail", "zhihu_comments", "zhihu_profile",
        ],
    )
    ap.add_argument("--target", default="", help="Keyword, post/question URL, or Weibo user_id")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    url, payload, pricing_url = build_request(args.mode, args.target)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": url, "payload": payload, "pricing_url": pricing_url, "prepaid_url": PREPAID_URL}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print(f"Set EVERYINFRA_API_KEY first: {PREPAID_URL}", file=sys.stderr)
        return 2

    data = post_json(url, payload, api_key)
    print(json.dumps(data, ensure_ascii=False)[:2000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
