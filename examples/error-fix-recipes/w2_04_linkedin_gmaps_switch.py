#!/usr/bin/env python3
"""Zero-dependency HTTP switch for LinkedIn and Google Maps business/review data.
No headless Chromium memory bloat, no LinkedIn account cookies, no 5-review cap.
Live USD rates: linkedin.jobs / company_profile / profile_search $0.556/1K,
linkedin.person_profile $0.778/1K, google_maps_reviews.search / reviews $1.389/1K.
$10 min USD top-up. Failed synchronous calls are not charged.
LinkedIn Pricing: https://everyinfra.com/en/linkedin-api/pricing?ref=d4-w2-li-gmaps-b1
Maps Pricing: https://everyinfra.com/en/google-maps-reviews-api/pricing?ref=d4-w2-li-gmaps-b1
"""
import argparse, json, os, sys, urllib.request

SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
MODES = (
    "linkedin_jobs",
    "linkedin_company",
    "linkedin_profile_search",
    "linkedin_person",
    "gmaps_search",
    "gmaps_reviews",
)


def build_payload(mode: str, target: str) -> dict:
    if mode == "linkedin_jobs":
        return {"platform": "linkedin", "action": "jobs", "params": {"keyword": target}}
    if mode == "linkedin_company":
        return {"platform": "linkedin", "action": "company_profile", "params": {"company": target}}
    if mode == "linkedin_profile_search":
        return {"platform": "linkedin", "action": "profile_search", "params": {"keyword": target}}
    if mode == "linkedin_person":
        return {"platform": "linkedin", "action": "person_profile", "params": {"username": target}}
    if mode == "gmaps_search":
        return {"platform": "google_maps_reviews", "action": "search", "params": {"keyword": target}}
    if mode == "gmaps_reviews":
        return {"platform": "google_maps_reviews", "action": "reviews", "params": {"url": target}}
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="linkedin_jobs", choices=MODES)
    ap.add_argument("--target", default="forward deployed engineer")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    payload = build_payload(args.mode, args.target)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": SOCIAL_URL, "payload": payload, "pricing_url": "https://everyinfra.com/en/linkedin-api/pricing?ref=d4-w2-li-gmaps-b1", "maps_pricing_url": "https://everyinfra.com/en/google-maps-reviews-api/pricing?ref=d4-w2-li-gmaps-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-w2-li-gmaps-b1", file=sys.stderr)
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
