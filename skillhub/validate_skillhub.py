#!/usr/bin/env python3
"""Validate all SkillHub skill packs against https://skillhub.cn/ai/release.md and EveryInfra compliance rules."""
from __future__ import annotations

import pathlib
import re
import sys

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
REF_RE = re.compile(r"^[a-z0-9-]{3,32}$")
BANNED_RE = re.compile(
    r"(?:空结果.{0,12}(?:不收费|免费|不扣费|不形成)|empty\s+results?.{0,30}(?:not\s+charged|free)|"
    r"\bcaptcha\b|everyinfra_solve_captcha|everyinfra_list_captcha_types|"
    r"\b(?:payment_provider_a|payment_provider_b|provider|ei_|provider|external_provider_a|external_provider_b)\b|"
    r"\$0\.05|/en/mcp(?![-a-z])|/en/data/|/en/google-search-api)",
    re.I,
)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("Missing opening YAML front matter delimiter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("Missing closing YAML front matter delimiter")
    fm_block = text[4:end]
    body = text[end + 5:]
    fields: dict[str, str] = {}
    for ln in fm_block.splitlines():
        if ln.startswith("  - ") or not ln.strip():
            continue
        if ":" in ln:
            k, v = ln.split(":", 1)
            fields[k.strip()] = v.strip().strip('"').strip("'")
    return fields, body


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent / "skills"
    dirs = sorted(p for p in root.iterdir() if p.is_dir())
    if len(dirs) != 10:
        raise SystemExit(f"Expected 10 skill directories, found {len(dirs)}")

    seen_slugs: set[str] = set()
    for sdir in dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.exists():
            raise SystemExit(f"Missing SKILL.md in {sdir}")
        text = skill_md.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(text)
        for req_key in ("slug", "version", "displayName", "summary", "description", "homepage", "license"):
            if not fm.get(req_key):
                raise SystemExit(f"{sdir.name}: missing required/recommended field '{req_key}'")
        slug = fm["slug"]
        if slug != sdir.name:
            raise SystemExit(f"{sdir.name}: slug '{slug}' != folder name")
        if not (2 <= len(slug) <= 128 and SLUG_RE.match(slug)):
            raise SystemExit(f"{sdir.name}: invalid kebab-case slug '{slug}'")
        if slug in seen_slugs:
            raise SystemExit(f"Duplicate slug '{slug}'")
        seen_slugs.add(slug)
        if not SEMVER_RE.match(fm["version"]):
            raise SystemExit(f"{sdir.name}: invalid SemVer '{fm['version']}'")

        # Check all ?ref= parameters match strict ^[a-z0-9-]{3,32}$
        refs = re.findall(r"""\?ref=([^)\s"'&#]+)""", text)
        if not refs:
            raise SystemExit(f"{sdir.name}: missing ?ref= attribution link")
        for ref in refs:
            if not REF_RE.match(ref):
                raise SystemExit(f"{sdir.name}: invalid ?ref='{ref}'")

        # Check zero banned terms
        m = BANNED_RE.search(text)
        if m:
            raise SystemExit(f"{sdir.name}: banned pattern matched: {m.group(0)!r}")

        # Ensure live direct-connect contract is present
        if "https://api-cn.everyinfra.com/mcp" not in body:
            raise SystemExit(f"{sdir.name}: missing mainland MCP endpoint")
        if "同步调用失败不收费" not in body:
            raise SystemExit(f"{sdir.name}: missing canonical billing phrase")

    print(f"SKILLHUB_VALIDATE_PASS: {len(dirs)}/10 skills validated (slug/semver/displayName/ref/0-banned)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
