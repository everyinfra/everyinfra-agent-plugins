"""Unit tests for strands-everyinfra against real AWS strands-agents."""

import json
import unittest
import httpx

from strands_everyinfra import EveryInfraStrandsClient, create_everyinfra_strands_tools


class StrandsEveryInfraTests(unittest.TestCase):
    def test_creates_5_decorated_strands_tools(self):
        client = EveryInfraStrandsClient(api_key="ei_test", transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})))
        tools = create_everyinfra_strands_tools(client=client)
        self.assertEqual(len(tools), 5)
        for t in tools:
            self.assertTrue(hasattr(t, "tool_spec"))
            self.assertTrue(t.tool_spec["description"].startswith("Use when"))

    def test_web_search_sends_bearer_and_idempotency(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["auth"] = request.headers.get("authorization")
            captured["idem"] = request.headers.get("idempotency-key")
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "results": [{"title": "AWS"}]})

        client = EveryInfraStrandsClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.tool_name: t for t in create_everyinfra_strands_tools(client=client)}
        out = json.loads(tools["everyinfra_web_search"](query="bedrock agents", search_tool="web", num=5))
        self.assertTrue(out["ok"])
        self.assertEqual(captured["auth"], "Bearer ei_test")
        self.assertTrue(captured["idem"].startswith("strands-"))
        self.assertEqual(captured["body"], {"tool": "web", "params": {"q": "bedrock agents", "num": 5}})

    def test_x_search_and_user_posts(self):
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraStrandsClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.tool_name: t for t in create_everyinfra_strands_tools(client=client)}
        tools["everyinfra_x_search"](keyword="twitterapi 410")
        tools["everyinfra_x_search"](username="@awscloud")
        self.assertEqual(bodies[0], {"platform": "twitter", "action": "search", "params": {"keyword": "twitterapi 410"}})
        self.assertEqual(bodies[1], {"platform": "twitter", "action": "user_posts", "params": {"username": "awscloud"}})

    def test_web_reader_crawl_target(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraStrandsClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.tool_name: t for t in create_everyinfra_strands_tools(client=client)}
        tools["everyinfra_web_reader"](url="https://example.com", mode="crawl")
        self.assertEqual(captured["body"], {"tool": "crawl", "params": {"target": "https://example.com"}})

    def test_503_retry_and_async_polling(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, str(request.url)))
            if len(calls) == 1:
                return httpx.Response(503, text="busy")
            if len(calls) == 2:
                return httpx.Response(202, json={"status": "running", "job_id": "job_st_1"})
            return httpx.Response(200, json={"status": "completed", "data": {"ok": True}})

        import strands_everyinfra.tools as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            client = EveryInfraStrandsClient(api_key="ei_test", poll_interval=0.01, transport=httpx.MockTransport(handler))
            tools = {t.tool_name: t for t in create_everyinfra_strands_tools(client=client)}
            out = json.loads(tools["everyinfra_social_data"](platform="pinduoduo", action="shop_products", extra_params_json='{"shop_id":"123"}'))
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(out["status"], "completed")
        self.assertEqual(calls[2], ("GET", "https://api.everyinfra.com/api/v1/jobs/job_st_1"))

    def test_video_transcript_and_invalid(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraStrandsClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.tool_name: t for t in create_everyinfra_strands_tools(client=client)}
        tools["everyinfra_video_transcript"](platform="youtube", url="https://youtu.be/k8MffCphXJY")
        self.assertEqual(captured["body"]["action"], "transcript")
        with self.assertRaises(ValueError):
            tools["everyinfra_video_transcript"](platform="vimeo", url="https://vimeo.com/1")


if __name__ == "__main__":
    unittest.main()
