"""Unit tests for hermes-skill/everyinfra_migrate.py (zero external deps, zero network)."""

import json
import unittest
from unittest.mock import patch

from everyinfra_migrate import execute_request, translate_request


class _FakeResp:
    def __init__(self, payload: dict):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class HermesMigrateTests(unittest.TestCase):
    def test_translate_twitter_search_410(self):
        path, body = translate_request("twitter-search", query="TwitterAPI.io 410")
        self.assertEqual(path, "/api/v1/social")
        self.assertEqual(body, {"platform": "twitter", "action": "search", "params": {"keyword": "TwitterAPI.io 410"}})

    def test_translate_twitter_user_strips_at(self):
        path, body = translate_request("twitter-user", username="@everyinfra")
        self.assertEqual(path, "/api/v1/social")
        self.assertEqual(body["action"], "user_posts")
        self.assertEqual(body["params"]["username"], "everyinfra")

    def test_translate_google_cse_clamps_num(self):
        path, body = translate_request("google-cse", query="web data API", num=50)
        self.assertEqual(path, "/api/v1/search")
        self.assertEqual(body, {"tool": "web", "params": {"q": "web data API", "num": 20}})

    def test_translate_firecrawl_scrape_and_crawl(self):
        p1, b1 = translate_request("firecrawl-scrape", url="https://everyinfra.com/en/docs")
        self.assertEqual((p1, b1["tool"], b1["params"]["url"]), ("/api/v1/search", "read", "https://everyinfra.com/en/docs"))
        p2, b2 = translate_request("firecrawl-crawl", url="https://everyinfra.com/en/docs", num=5)
        self.assertEqual((p2, b2["tool"], b2["params"]["target"]), ("/api/v1/search", "crawl", "https://everyinfra.com/en/docs"))

    def test_execute_request_sends_bearer_and_idempotency(self):
        captured = {}

        def fake_urlopen(req, timeout=60.0):
            captured["url"] = req.full_url
            captured["auth"] = req.get_header("Authorization")
            captured["idem"] = req.get_header("Idempotency-key")
            return _FakeResp({"ok": True})

        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            out = execute_request("/api/v1/search", {"tool": "web", "params": {"q": "test"}}, api_key="ei_test")
        self.assertTrue(out["ok"])
        self.assertEqual(captured["url"], "https://api.everyinfra.com/api/v1/search")
        self.assertEqual(captured["auth"], "Bearer ei_test")
        self.assertTrue(captured["idem"].startswith("hermes-"))


if __name__ == "__main__":
    unittest.main()
