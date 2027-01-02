#!/usr/bin/env python3
"""Zero-dependency HTTP switch for YouTube transcripts, metadata, comments, and search.
Avoids local XML caption truncation bugs, player JS challenge breaks, and HTTP 503 stalls.
Live USD rates: youtube.transcript / video / comments $0.556/1K, youtube.search $0.778/1K.
$10 min USD top-up. Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/en/youtube-api/pricing?ref=d4-w2-yt-cap-b1
Prepaid: https://everyinfra.com/en/prepaid?ref=d4-w2-yt-cap-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
MODES = ("transcript", "video", "comments", "search")


def build_payload(mode: str, target: str) -> dict:
    if mode == "search":
        return {"platform": "youtube", "action": "search", "params": {"keyword": target}}
    if mode in ("transcript", "video", "comments"):
        return {"platform": "youtube", "action": mode, "params": {"url": target}}
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="transcript", choices=MODES)
    ap.add_argument("--target", default="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    payload = build_payload(args.mode, args.target)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": SOCIAL_URL, "payload": payload, "pricing_url": "https://everyinfra.com/en/youtube-api/pricing?ref=d4-w2-yt-cap-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-w2-yt-cap-b1", file=sys.stderr)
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
