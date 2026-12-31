#!/usr/bin/env python3
"""Validate examples/deepseek-harness-mcp bundle (package.json + cordis.patch.yml) and optionally probe /mcp."""
from __future__ import annotations

import argparse, json, os, re, sys, urllib.request

BASE_DIR = os.path.dirname(__file__)
PATCH_PATH = os.path.join(BASE_DIR, "cordis.patch.yml")
PKG_PATH = os.path.join(BASE_DIR, "package.json")
MCP_URL = "https://api.everyinfra.com/mcp"


def validate_bundle(patch_path: str = PATCH_PATH, pkg_path: str = PKG_PATH) -> dict:
    txt = open(patch_path, encoding="utf-8").read()
    pkg = json.loads(open(pkg_path, encoding="utf-8").read())
    checks = {
        "pkg_has_dsh_bundle_patch": pkg.get("dsh", {}).get("bundle", {}).get("patch") == "./cordis.patch.yml",
        "has_insert_block": bool(re.search(r"^\s*-\s+insert:\s*$", txt, re.M)),
        "has_id": bool(re.search(r"^\s*-\s+id:\s*dsh-everyinfra-mcp\b", txt, re.M)),
        "has_client_pkg": "@deepseek-ai/dsh-mcp-client" in txt,
        "has_streamable_http": bool(re.search(r"transport:\s*streamable-http\b", txt)),
        "has_mcp_url": MCP_URL in txt,
        "has_on_demand": bool(re.search(r"toolLoading:\s*on-demand\b", txt)),
        "has_env_auth_header": "EVERYINFRA_API_KEY" in txt and "!!js" in txt,
        "no_hardcoded_key": not bool(re.search(r"ei_(?:live|sbx)_[A-Za-z0-9]{10,}", txt)),
    }
    return {"ok": all(checks.values()), "checks": checks}


def probe_mcp_discovery() -> dict:
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "everyinfra-dsh-check/1.0"},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        raw = r.read().decode("utf-8", "ignore")
    m = re.search(r"data:\s*(\{.*\})", raw)
    data = json.loads(m.group(1) if m else raw)
    tools = [t.get("name") for t in data.get("result", {}).get("tools", [])]
    return {"http": 200, "tool_count": len(tools), "tools": tools}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--patch", default=PATCH_PATH)
    p.add_argument("--pkg", default=PKG_PATH)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--probe-mcp", action="store_true")
    a = p.parse_args()
    res = validate_bundle(a.patch, a.pkg)
    out = {"patch": os.path.basename(a.patch), "pkg": os.path.basename(a.pkg), "validation": res}
    if a.probe_mcp and not a.dry_run:
        out["mcp_discovery"] = probe_mcp_discovery()
    print(json.dumps(out, indent=2))
    sys.exit(0 if res["ok"] else 1)
