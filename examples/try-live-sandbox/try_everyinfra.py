#!/usr/bin/env python3
"""1-Click Zero-Signup Live Data Runner for EveryInfra (Python 3 stdlib only).

Runs a real API call in under 10 seconds with zero pip installs and zero signup:
  - Uses EVERYINFRA_API_KEY if exported in your environment.
  - Otherwise fetches and caches a 1/day sandbox token via POST /api/v1/sandbox/token.
  - Also supports --demo catalog (zero-auth live 184-platform / 1,914-API check).

Examples:
  python3 examples/try-live-sandbox/try_everyinfra.py --demo search --query "xiaohongshu data api"
  python3 examples/try-live-sandbox/try_everyinfra.py --demo xiaohongshu --query "咖啡机" --lang zh
  python3 examples/try-live-sandbox/try_everyinfra.py --demo douyin --query "人工智能" --lang zh
  python3 examples/try-live-sandbox/try_everyinfra.py --demo catalog
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

API_BASE = os.environ.get("EVERYINFRA_API_BASE", "https://api.everyinfra.com").rstrip("/")
REF_CODE = "d1-clone-prepaid-b1"
CACHE_PATH = os.path.expanduser("~/.cache/everyinfra/sandbox_token.json")


def _http_json(url: str, payload: dict | None = None, token: str | None = None, timeout: int = 25) -> tuple[int, dict]:
    headers = {"User-Agent": "everyinfra-live-runner/1.0", "Accept": "application/json"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        try:
            body = json.loads(raw)
        except ValueError:
            body = {"raw": raw[:400]}
        return exc.code, body


def _load_cached_sandbox() -> str | None:
    try:
        with open(CACHE_PATH, encoding="utf-8") as f:
            cached = json.load(f)
        tok = cached.get("token")
        exp = cached.get("expires_at")
        if not tok or not exp:
            return None
        exp_dt = datetime.fromisoformat(exp.replace("Z", "+00:00"))
        if exp_dt > datetime.now(timezone.utc):
            return tok
    except Exception:
        return None
    return None


def _save_cached_sandbox(resp: dict) -> None:
    try:
        os.makedirs(os.path.dirname(CACHE_PATH), mode=0o700, exist_ok=True)
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump({"token": resp.get("token"), "expires_at": resp.get("expires_at")}, f)
        os.chmod(CACHE_PATH, 0o600)
    except OSError:
        pass


def get_api_key(lang: str) -> tuple[str | None, str]:
    env_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if env_key:
        return env_key, "env:EVERYINFRA_API_KEY"
    cached = _load_cached_sandbox()
    if cached:
        return cached, "cache:sandbox"
    code, resp = _http_json(f"{API_BASE}/api/v1/sandbox/token", {"ref": REF_CODE})
    if code == 200 and resp.get("token"):
        _save_cached_sandbox(resp)
        return resp["token"], f"sandbox(calls_remaining={resp.get('calls_remaining')})"
    if lang == "zh":
        print(f"[提示] 今日免登沙盒额度已领完 (HTTP {code})；以下先展示免认证现网目录校验。")
    else:
        print(f"[Note] Daily zero-signup sandbox quota already used on this network (HTTP {code}); falling back to zero-auth live catalog check.")
    return None, f"sandbox_unavailable({code})"


def print_upgrade_cta(lang: str) -> None:
    print()
    if lang == "zh":
        print("--- 继续批量抓取（纯 USD 按次计费，每千次 $0.56 起，同步调用失败不收费）---")
        print(f"- 免注册 $10 即刻拿 Key（最快）：https://everyinfra.com/prepaid?ref={REF_CODE}")
        print(f"- 小红书 API 透明报价：https://everyinfra.com/xiaohongshu-api/pricing?ref={REF_CODE}")
        print(f"- 抖音 API 透明报价：https://everyinfra.com/douyin-api/pricing?ref={REF_CODE}")
        print(f"- 小红书远程 MCP 直连：https://everyinfra.com/mcp-server/xiaohongshu?ref={REF_CODE}")
    else:
        print("--- Scale up (pure USD from $0.56 / 1,000 calls; failed synchronous calls are not charged) ---")
        print(f"- Instant $10 API key (no signup required): https://everyinfra.com/en/prepaid?ref={REF_CODE}")
        print(f"- Transparent platform pricing: https://everyinfra.com/en/pricing?ref={REF_CODE}")
        print(f"- Xiaohongshu API pricing: https://everyinfra.com/en/xiaohongshu-api/pricing?ref={REF_CODE}")
        print(f"- Douyin API pricing: https://everyinfra.com/en/douyin-api/pricing?ref={REF_CODE}")


def run_catalog() -> int:
    code, data = _http_json(f"{API_BASE}/api/v1/social/catalog?compact=1")
    if code != 200:
        print(f"Catalog check failed (HTTP {code}): {json.dumps(data, ensure_ascii=False)[:300]}")
        return 1
    plats = data.get("platforms") or []
    sample = [p if isinstance(p, str) else (p.get("slug") or p.get("name") or p.get("platform") or p.get("id")) for p in plats[:8]]
    print(json.dumps({
        "status": "ok",
        "http": code,
        "platforms_count": len(plats),
        "sample_platforms": sample,
    }, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="1-Click Zero-Signup EveryInfra Live Data Runner")
    ap.add_argument("--demo", choices=["search", "xiaohongshu", "douyin", "catalog"], default="search")
    ap.add_argument("--query", default="", help="Search keyword")
    ap.add_argument("--lang", choices=["en", "zh"], default="en")
    args = ap.parse_args()

    if args.demo == "catalog":
        rc = run_catalog()
        print_upgrade_cta(args.lang)
        return rc

    token, source = get_api_key(args.lang)
    if not token:
        rc = run_catalog()
        print_upgrade_cta(args.lang)
        return rc

    if args.demo == "search":
        q = args.query or "xiaohongshu data api"
        url = f"{API_BASE}/api/v1/search"
        payload = {"tool": "web", "q": q, "num": 3}
    elif args.demo == "xiaohongshu":
        q = args.query or "咖啡机"
        url = f"{API_BASE}/api/v1/social/xiaohongshu/search"
        payload = {"keyword": q}
    else:
        q = args.query or "人工智能"
        url = f"{API_BASE}/api/v1/social/douyin/search"
        payload = {"keyword": q}

    code, data = _http_json(url, payload, token=token)
    print(f"# source={source} demo={args.demo} http={code}")
    preview = json.dumps(data, ensure_ascii=False, indent=2)
    suffix = "\n... (truncated)" if len(preview) > 1200 else ""
    print(preview[:1200] + suffix)
    print_upgrade_cta(args.lang)
    return 0 if code == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
