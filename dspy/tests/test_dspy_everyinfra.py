"""Unit tests for dspy-everyinfra against real Stanford dspy 3.x."""

import json
import unittest
import httpx

from dspy_everyinfra import EveryInfraDSPyClient, EveryInfraRM, create_everyinfra_dspy_tools


class DSPyEveryInfraTests(unittest.TestCase):
    def test_creates_5_valid_dspy_tools(self):
        client = EveryInfraDSPyClient(api_key="ei_test", transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})))
        tools = create_everyinfra_dspy_tools(client=client)
        self.assertEqual(len(tools), 5)
        for t in tools:
            self.assertTrue(t.desc.startswith("Use when"))

    def test_retriever_returns_dspy_passages(self):
        def handler(request: httpx.Request) -> httpx.Response:
            body = json.loads(request.content.decode())
            self.assertEqual(body, {"tool": "web", "params": {"q": "dspy rag", "num": 3}})
            return httpx.Response(200, json={"data": {"results": [{"title": "EveryInfra", "url": "https://everyinfra.com/en/docs", "snippet": "138 platforms"}]}})

        client = EveryInfraDSPyClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        rm = EveryInfraRM(tool="web", k=3, client=client)
        pred = rm("dspy rag")
        self.assertEqual(len(pred.passages), 1)
        self.assertIn("EveryInfra", pred.passages[0])

    def test_x_search_and_user_posts(self):
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraDSPyClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_dspy_tools(client=client)}
        tools["everyinfra_x_search"](keyword="twitterapi 410")
        tools["everyinfra_x_search"](username="@stanfordnlp")
        self.assertEqual(bodies[0], {"platform": "twitter", "action": "search", "params": {"keyword": "twitterapi 410"}})
        self.assertEqual(bodies[1], {"platform": "twitter", "action": "user_posts", "params": {"username": "stanfordnlp"}})

    def test_web_reader_crawl_uses_target(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraDSPyClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_dspy_tools(client=client)}
        tools["everyinfra_web_reader"](url="https://example.com", mode="crawl")
        self.assertEqual(captured["body"], {"tool": "crawl", "params": {"target": "https://example.com"}})

    def test_503_retry_and_async_polling(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, str(request.url)))
            if len(calls) == 1:
                return httpx.Response(503, text="busy")
            if len(calls) == 2:
                return httpx.Response(202, json={"status": "running", "job_id": "job_dspy_1"})
            return httpx.Response(200, json={"status": "completed", "data": {"ok": True}})

        import dspy_everyinfra.tools as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            client = EveryInfraDSPyClient(api_key="ei_test", poll_interval=0.01, transport=httpx.MockTransport(handler))
            tools = {t.name: t for t in create_everyinfra_dspy_tools(client=client)}
            out = json.loads(tools["everyinfra_social_data"](platform="xiaohongshu", action="search", keyword="ai"))
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(out["status"], "completed")
        self.assertEqual(calls[2], ("GET", "https://api.everyinfra.com/api/v1/jobs/job_dspy_1"))

    def test_video_transcript_and_invalid_platform(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraDSPyClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_dspy_tools(client=client)}
        tools["everyinfra_video_transcript"](platform="bilibili", url="https://www.bilibili.com/video/BV1xx411c7mD")
        self.assertEqual(captured["body"]["action"], "subtitles")
        with self.assertRaises(ValueError):
            tools["everyinfra_video_transcript"](platform="vimeo", url="https://vimeo.com/1")


if __name__ == "__main__":
    unittest.main()
