"""Unit tests for langchain-everyinfra (mocked HTTP, zero live spend)."""

import io
import json
import unittest
from unittest.mock import patch
import urllib.error

from langchain_everyinfra import (
    EveryInfraClient,
    EveryInfraDataTool,
    EveryInfraPinduoduoTool,
    EveryInfraSearchTool,
    EveryInfraToolkit,
    EveryInfraTranscriptLoader,
    EveryInfraWebLoader,
    TRANSCRIPT_PLATFORM_ACTIONS,
)


class _FakeResp:
    def __init__(self, payload):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestLangChainEveryInfra(unittest.TestCase):
    def test_toolkit_and_schemas(self):
        tk = EveryInfraToolkit(api_key="ei_test_key")
        tools = tk.get_tools()
        self.assertEqual(
            [t.name for t in tools],
            ["everyinfra_data", "everyinfra_xiaohongshu", "everyinfra_pinduoduo", "everyinfra_search"],
        )

    def test_all_9_transcript_platforms_mapped(self):
        self.assertEqual(len(TRANSCRIPT_PLATFORM_ACTIONS), 9)
        self.assertEqual(TRANSCRIPT_PLATFORM_ACTIONS["youtube"], "transcript")
        self.assertEqual(TRANSCRIPT_PLATFORM_ACTIONS["bilibili"], "subtitles")
        self.assertEqual(TRANSCRIPT_PLATFORM_ACTIONS["twitter"], "video_transcript")
        with self.assertRaises(ValueError):
            EveryInfraTranscriptLoader(platform="unknown", urls=["https://example.com"])

    @patch("urllib.request.urlopen")
    def test_async_polling_and_idempotency_key(self, mock_open):
        seen_headers = []

        def fake_open(req, timeout=60):
            seen_headers.append(dict(req.header_items()))
            if req.full_url.endswith("/api/v1/social"):
                return _FakeResp({"job_id": "job_123", "status": "queued"})
            if req.full_url.endswith("/api/v1/jobs/job_123"):
                return _FakeResp({"job_id": "job_123", "status": "succeeded", "data": {"items": [1, 2]}})
            raise AssertionError(f"Unexpected URL: {req.full_url}")

        mock_open.side_effect = fake_open
        client = EveryInfraClient(api_key="ei_test_key", poll_interval=0.01, async_timeout=5.0)
        res = client.call_data("chatgpt", "answer", {"prompts": ["test"]}, mode="async")
        self.assertEqual(res["status"], "succeeded")
        self.assertIn("Idempotency-key", seen_headers[0])

    @patch("time.sleep", return_value=None)
    @patch("urllib.request.urlopen")
    def test_retry_on_503_then_succeed(self, mock_open, _mock_sleep):
        calls = {"n": 0}

        def fake_open(req, timeout=60):
            calls["n"] += 1
            if calls["n"] == 1:
                raise urllib.error.HTTPError(
                    req.full_url, 503, "Service Unavailable", {}, io.BytesIO(b"busy")
                )
            return _FakeResp({"status": "ok", "data": {"transcript": "Hello EveryInfra"}})

        mock_open.side_effect = fake_open
        loader = EveryInfraTranscriptLoader(
            platform="youtube",
            urls=["https://www.youtube.com/watch?v=abc"],
            api_key="ei_test_key",
        )
        docs = loader.load()
        self.assertEqual(calls["n"], 2)
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0].page_content, "Hello EveryInfra")
        self.assertEqual(docs[0].metadata["action"], "transcript")

    @patch("urllib.request.urlopen")
    def test_tool_invoke(self, mock_open):
        mock_open.return_value = _FakeResp({"ok": True, "items": [{"title": "demo"}]})
        out = EveryInfraDataTool(api_key="ei_test_key").invoke(
            {"platform": "xiaohongshu", "action": "search", "params": {"keyword": "露营"}}
        )
        self.assertIn("demo", out)
        out2 = EveryInfraSearchTool(api_key="ei_test_key").invoke(
            {"tool": "web", "params": {"q": "everyinfra"}}
        )
        self.assertIn("demo", out2)

    @patch("urllib.request.urlopen")
    def test_web_loader_firecrawl_410_replacement(self, mock_open):
        def fake_open(req, timeout=60):
            body = json.loads(req.data.decode("utf-8"))
            p = body.get("params", body)
            if body["tool"] == "read":
                return _FakeResp({"ok": True, "data": {"url": p["url"], "markdown": "# EveryInfra Docs"}})
            if body["tool"] == "crawl":
                return _FakeResp({
                    "ok": True,
                    "data": {
                        "pages": [
                            {"url": "https://everyinfra.com/en/docs", "title": "Docs", "text": "Auth guide"},
                            {"url": "https://everyinfra.com/en/pricing", "title": "Pricing", "text": "USD 0.69/1K"},
                        ]
                    },
                })
            raise AssertionError(f"Unexpected tool: {body}")

        mock_open.side_effect = fake_open
        docs = EveryInfraWebLoader(url="https://everyinfra.com/en/docs", mode="scrape", api_key="ei_test").load()
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0].page_content, "# EveryInfra Docs")
        self.assertEqual(docs[0].metadata["mode"], "read")

        crawled = EveryInfraWebLoader(
            url="https://everyinfra.com/en/docs", mode="crawl", num=2, instructions="pricing", api_key="ei_test"
        ).load()
        self.assertEqual(len(crawled), 2)
        self.assertEqual(crawled[1].metadata["title"], "Pricing")

        with self.assertRaises(ValueError):
            EveryInfraWebLoader(url="https://example.com", mode="invalid")

    @patch("urllib.request.urlopen")
    def test_r1_flat_params_and_trigger_first_descriptions(self, mock_open):
        captured = []

        def fake_open(req, timeout=60):
            captured.append((req.full_url, json.loads(req.data.decode("utf-8"))))
            return _FakeResp({"ok": True, "results": [{"title": "flat-ok"}]})

        mock_open.side_effect = fake_open
        tk = EveryInfraToolkit(api_key="ei_test_key")
        for tool in tk.get_tools():
            self.assertTrue(
                tool.description.startswith("Use when "),
                f"Expected trigger-first description on {tool.name}: {tool.description}",
            )

        out_data = EveryInfraDataTool(api_key="ei_test_key").invoke(
            {"platform": "tiktok", "action": "search", "keyword": "coffee", "limit": 5}
        )
        self.assertIn("flat-ok", out_data)
        self.assertEqual(
            captured[0][1]["params"],
            {"keyword": "coffee", "limit": 5},
        )

        out_search = EveryInfraSearchTool(api_key="ei_test_key").invoke(
            {"tool": "web", "q": "everyinfra mcp", "num": 3}
        )
        self.assertIn("flat-ok", out_search)
        self.assertEqual(
            captured[1][1],
            {"tool": "web", "params": {"q": "everyinfra mcp", "num": 3}},
        )

        out_read = EveryInfraSearchTool(api_key="ei_test_key").invoke(
            {"tool": "read", "url": "https://everyinfra.com/en/docs"}
        )
        self.assertIn("flat-ok", out_read)
        self.assertEqual(
            captured[2][1],
            {"tool": "read", "params": {"url": "https://everyinfra.com/en/docs"}},
        )


if __name__ == "__main__":
    unittest.main()
