#!/usr/bin/env python3
"""Generate and verify official TRAE (CN & Global) 1-click Remote MCP install links.

Follows official TRAE Schema specification:
  - CN:     https://docs.trae.cn/ide_mcp-server-install-links
  - Global: https://docs.trae.ai/ide/mcp-server-install-links
"""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import sys
import urllib.parse

ENDPOINTS = {
    "cn": ("trae-cn", "https://api-cn.everyinfra.com/mcp"),
    "global": ("trae", "https://api.everyinfra.com/mcp"),
}


def make_install_link(region: str, api_key: str = "YOUR_EVERYINFRA_API_KEY", name: str = "everyinfra") -> str:
    scheme, url = ENDPOINTS[region]
    payload = {
        "url": url,
        "headers": {
            "Authorization": f"Bearer {api_key}",
        },
    }
    raw_json = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    encoded_b64 = base64.b64encode(raw_json.encode("utf-8")).decode("ascii")
    config_param = urllib.parse.quote(encoded_b64, safe="")
    name_param = urllib.parse.quote(name, safe="")
    return f"{scheme}://trae.ai-ide/mcp-import?type=http&name={name_param}&config={config_param}"


def decode_install_link(link: str) -> tuple[str, dict]:
    parsed = urllib.parse.urlparse(link)
    if parsed.scheme not in {"trae-cn", "trae"}:
        raise ValueError(f"Unsupported scheme: {parsed.scheme}")
    if parsed.netloc != "trae.ai-ide" or parsed.path != "/mcp-import":
        raise ValueError(f"Unexpected handler/path: {parsed.netloc}{parsed.path}")
    qs = urllib.parse.parse_qs(parsed.query)
    if qs.get("type") != ["http"]:
        raise ValueError(f"Expected type=http, got {qs.get('type')}")
    raw_cfg = qs["config"][0]
    decoded = base64.b64decode(raw_cfg).decode("utf-8")
    return parsed.scheme, json.loads(decoded)


def verify_bundle() -> int:
    here = pathlib.Path(__file__).resolve().parent
    # 1. Validate JSON files
    expected_files = [
        here / ".trae" / "mcp.json",
        here / "mcp.cn.json",
        here / "mcp.global.json",
    ]
    for fp in expected_files:
        data = json.loads(fp.read_text(encoding="utf-8"))
        srv = data["mcpServers"]["everyinfra"]
        assert srv["type"] == "http", f"{fp}: expected type=http"
        assert srv["url"] in {
            "https://api-cn.everyinfra.com/mcp",
            "https://api.everyinfra.com/mcp",
        }, f"{fp}: unexpected url {srv['url']}"
        assert srv["headers"]["Authorization"].startswith("Bearer "), f"{fp}: missing Bearer auth"

    # 2. Round-trip verify both CN and Global schema install links
    for region in ("cn", "global"):
        link = make_install_link(region)
        scheme, obj = decode_install_link(link)
        exp_scheme, exp_url = ENDPOINTS[region]
        assert scheme == exp_scheme, f"Scheme mismatch: {scheme} != {exp_scheme}"
        assert obj["url"] == exp_url, f"URL mismatch: {obj['url']} != {exp_url}"
        assert obj["headers"]["Authorization"] == "Bearer YOUR_EVERYINFRA_API_KEY"

    # 3. Verify README embeds the exact deterministic links
    readme = (here / "README.md").read_text(encoding="utf-8")
    for region in ("cn", "global"):
        link = make_install_link(region)
        assert link in readme, f"README missing canonical {region} install link"

    print("TRAE_MCP_VERIFY_PASS: 3 JSON configs + 2 schema links (trae-cn:// & trae://) round-trip verified")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate or verify TRAE MCP 1-click install links for EveryInfra.")
    parser.add_argument("--region", choices=["cn", "global", "both"], default="both")
    parser.add_argument("--api-key", default="YOUR_EVERYINFRA_API_KEY", help="Optional EveryInfra API key (kept local only)")
    parser.add_argument("--name", default="everyinfra", help="Custom MCP server name in TRAE")
    parser.add_argument("--verify", action="store_true", help="Run round-trip validation on all configs and links")
    args = parser.parse_args()

    if args.verify:
        return verify_bundle()

    regions = ("cn", "global") if args.region == "both" else (args.region,)
    for r in regions:
        print(f"[{r}] {make_install_link(r, api_key=args.api_key, name=args.name)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
