"""Unit tests for smolagents-everyinfra against real HuggingFace smolagents.Tool."""

import json
import unittest
import httpx

from smolagents_everyinfra import EveryInfraClient, create_everyinfra_smolagents_tools


class SmolagentsEveryInfraTests(unittest.TestCase):
    def test_all_5_tools_pass_smolagents_validation(self):
        client = EveryInfraClient(api_key="ei_test", transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})))
        tools = create_everyinfra_smolagents_tools(client=client)
        self.assertEqual(len(tools), 5)
        for t in tools:
            t.validate_arguments()
            self.assertTrue(t.description.startswith("Use when"))

    def test_web_search_sends_bearer_and_idempotency(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["auth"] = request.headers.get("authorization")
            captured["idem"] = request.headers.get("idempotency-key")
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "results": [{"title": "HF"}]})

        client = EveryInfraClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_smolagents_tools(client=client)}
        out = json.loads(tools["everyinfra_web_search"](query="smolagents", tool="web", num=5))
        self.assertTrue(out["ok"])
        self.assertEqual(captured["auth"], "Bearer ei_test")
        self.assertTrue(captured["idem"].startswith("smol-"))
        self.assertEqual(captured["body"], {"tool": "web", "params": {"q": "smolagents", "num": 5}})

    def test_x_search_and_user_posts(self):
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_smolagents_tools(client=client)}
        tools["everyinfra_x_search"](keyword="twitterapi 410")
        tools["everyinfra_x_search"](username="@huggingface")
        self.assertEqual(bodies[0], {"platform": "twitter", "action": "search", "params": {"keyword": "twitterapi 410"}})
        self.assertEqual(bodies[1], {"platform": "twitter", "action": "user_posts", "params": {"username": "huggingface"}})

    def test_web_reader_crawl_target(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_smolagents_tools(client=client)}
        tools["everyinfra_web_reader"](url="https://example.com", mode="crawl")
        self.assertEqual(captured["body"], {"tool": "crawl", "params": {"target": "https://example.com"}})

    def test_503_retry_and_async_polling(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, str(request.url)))
            if len(calls) == 1:
                return httpx.Response(503, text="busy")
            if len(calls) == 2:
                return httpx.Response(202, json={"status": "running", "job_id": "job_sm_1"})
            return httpx.Response(200, json={"status": "completed", "data": {"ok": True}})

        import smolagents_everyinfra.tools as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            client = EveryInfraClient(api_key="ei_test", poll_interval=0.01, transport=httpx.MockTransport(handler))
            tools = {t.name: t for t in create_everyinfra_smolagents_tools(client=client)}
            out = json.loads(tools["everyinfra_social_data"](platform="xiaohongshu", action="search", keyword="ai"))
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(out["status"], "completed")
        self.assertEqual(calls[2], ("GET", "https://api.everyinfra.com/api/v1/jobs/job_sm_1"))

    def test_video_transcript_bilibili_and_invalid(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_smolagents_tools(client=client)}
        tools["everyinfra_video_transcript"](platform="bilibili", url="https://www.bilibili.com/video/BV1xx411c7mD")
        self.assertEqual(captured["body"]["action"], "subtitles")
        with self.assertRaises(ValueError):
            tools["everyinfra_video_transcript"](platform="vimeo", url="https://vimeo.com/1")


if __name__ == "__main__":
    unittest.main()
