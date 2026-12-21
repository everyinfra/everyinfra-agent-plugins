from __future__ import annotations

import json
import unittest
from unittest.mock import patch

import httpx
from haystack import Pipeline
from haystack.utils import Secret

from everyinfra_haystack import (
    TRANSCRIPT_PLATFORM_ACTIONS,
    EveryInfraClient,
    EveryInfraDataFetcher,
    EveryInfraTranscriptFetcher,
    EveryInfraWebCrawler,
    EveryInfraWebSearch,
)


class TestEveryInfraHaystack(unittest.TestCase):
    def test_client_retry_and_async_poll(self) -> None:
        calls = {"count": 0}

        def handler(request: httpx.Request) -> httpx.Response:
            calls["count"] += 1
            if request.url.path == "/api/v1/social/tiktok/search":
                self.assertIn("Idempotency-Key", request.headers)
                if calls["count"] == 1:
                    return httpx.Response(503, json={"detail": "transient"})
                return httpx.Response(202, json={"job_id": "job_123", "status": "queued"})
            if request.url.path == "/api/v1/social/jobs/job_123":
                return httpx.Response(
                    200,
                    json={
                        "status": "completed",
                        "data": [{"title": "Demo Video", "url": "https://tiktok.com/@a/video/1"}],
                    },
                )
            return httpx.Response(404, json={"detail": "not found"})

        transport = httpx.MockTransport(handler)
        http_client = httpx.Client(transport=transport)
        client = EveryInfraClient(
            api_key="ei_test_key",
            poll_interval=0.01,
            http_client=http_client,
        )
        res = client.call_platform("tiktok", "search", {"keyword": "ai"})
        self.assertEqual(res["status"], "completed")
        self.assertEqual(len(res["data"]), 1)

    def test_data_fetcher_serialization_and_run(self) -> None:
        comp = EveryInfraDataFetcher(
            api_key=Secret.from_env_var("EVERYINFRA_API_KEY"),
            platform="xiaohongshu",
            action="search",
            max_items=2,
        )
        serialized = comp.to_dict()
        restored = EveryInfraDataFetcher.from_dict(serialized)
        self.assertEqual(restored.platform, "xiaohongshu")
        self.assertEqual(restored.action, "search")

        fake_payload = {
            "data": {
                "items": [
                    {"title": "Note 1", "text": "Great serum", "url": "https://xhs.example/1"},
                    {"title": "Note 2", "text": "Review", "url": "https://xhs.example/2"},
                    {"title": "Note 3", "text": "Ignored", "url": "https://xhs.example/3"},
                ]
            }
        }
        with patch.object(EveryInfraClient, "call_platform", return_value=fake_payload):
            with patch.dict("os.environ", {"EVERYINFRA_API_KEY": "ei_test_key"}):
                out = restored.run(params={"keyword": "serum"})
        self.assertEqual(len(out["documents"]), 2)
        self.assertEqual(out["documents"][0].meta["url"], "https://xhs.example/1")

    def test_web_search_in_pipeline(self) -> None:
        pipe = Pipeline()
        pipe.add_component("search", EveryInfraWebSearch(tool="web", top_k=3))
        fake_payload = {
            "results": [
                {"title": "Haystack Docs", "snippet": "Build RAG", "url": "https://docs.haystack.deepset.ai"},
            ]
        }
        with patch.object(EveryInfraClient, "search", return_value=fake_payload) as mock_search:
            with patch.dict("os.environ", {"EVERYINFRA_API_KEY": "ei_test_key"}):
                out = pipe.run({"search": {"query": "haystack"}})
        mock_search.assert_called_once_with("web", {"q": "haystack"})
        self.assertEqual(out["search"]["links"], ["https://docs.haystack.deepset.ai"])
        self.assertIn("Haystack Docs", out["search"]["documents"][0].content)

    def test_web_crawler_firecrawl_410_replacement(self) -> None:
        comp = EveryInfraWebCrawler(mode="scrape")
        restored = EveryInfraWebCrawler.from_dict(comp.to_dict())
        self.assertEqual(restored.mode, "read")

        fake_crawl = {
            "data": {
                "pages": [
                    {"title": "Docs", "markdown": "# EveryInfra Docs", "url": "https://everyinfra.com/en/docs"},
                    {"title": "Pricing", "text": "USD 0.69/1K", "url": "https://everyinfra.com/en/pricing"},
                ]
            }
        }
        with patch.object(EveryInfraClient, "search", return_value=fake_crawl) as mock_search:
            with patch.dict("os.environ", {"EVERYINFRA_API_KEY": "ei_test_key"}):
                out = restored.run(url="https://everyinfra.com/en/docs", mode="crawl", num=2, instructions="pricing")
        mock_search.assert_called_once_with(
            "crawl",
            {"url": "https://everyinfra.com/en/docs", "num": 2, "instructions": "pricing"},
        )
        self.assertEqual(len(out["documents"]), 2)
        self.assertEqual(out["links"], ["https://everyinfra.com/en/docs", "https://everyinfra.com/en/pricing"])

    def test_transcript_fetcher_vertical_routing(self) -> None:
        self.assertEqual(len(TRANSCRIPT_PLATFORM_ACTIONS), 9)
        self.assertEqual(TRANSCRIPT_PLATFORM_ACTIONS["bilibili"], "subtitles")
        comp = EveryInfraTranscriptFetcher(platform="youtube")
        fake_payload = {"data": {"segments": [{"text": "Hello"}, {"text": "world"}]}}
        with patch.object(EveryInfraClient, "call_platform", return_value=fake_payload) as mock_call:
            with patch.dict("os.environ", {"EVERYINFRA_API_KEY": "ei_test_key"}):
                out = comp.run(url="https://www.youtube.com/watch?v=abc")
        mock_call.assert_called_once_with("youtube", "transcript", {"url": "https://www.youtube.com/watch?v=abc"})
        self.assertEqual(out["documents"][0].content, "Hello\nworld")
        with self.assertRaises(ValueError):
            EveryInfraTranscriptFetcher(platform="unsupported_platform")


if __name__ == "__main__":
    unittest.main()
