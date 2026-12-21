"""Async unit tests for google-adk-everyinfra against real google.adk.agents.Agent."""

import json
import unittest
import httpx
from google.adk.agents import Agent

from google_adk_everyinfra import EveryInfraADKClient, create_everyinfra_adk_tools


class GoogleADKEveryInfraTests(unittest.IsolatedAsyncioTestCase):
    async def test_registers_all_5_tools_on_real_adk_agent(self):
        client = EveryInfraADKClient(api_key="ei_test", transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})))
        tools = create_everyinfra_adk_tools(client=client)
        agent = Agent(name="ei_agent", model="gemini-2.5-flash", tools=tools)
        self.assertEqual(len(agent.tools), 5)

    async def test_web_search_sends_bearer_and_idempotency(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["url"] = str(request.url)
            captured["auth"] = request.headers.get("authorization")
            captured["idem"] = request.headers.get("idempotency-key")
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "results": [{"title": "ADK"}]})

        client = EveryInfraADKClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {fn.__name__: fn for fn in create_everyinfra_adk_tools(client=client)}
        out = await tools["everyinfra_web_search"]("google cse sunset", tool="web", num=5)
        self.assertTrue(out["ok"])
        self.assertEqual(captured["auth"], "Bearer ei_test")
        self.assertTrue(captured["idem"].startswith("adk-"))
        self.assertEqual(captured["body"], {"tool": "web", "params": {"q": "google cse sunset", "num": 5}})

    async def test_x_search_and_user_posts_routing(self):
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraADKClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {fn.__name__: fn for fn in create_everyinfra_adk_tools(client=client)}
        await tools["everyinfra_x_search"](keyword="twitterapi 410")
        await tools["everyinfra_x_search"](keyword="", username="@everyinfra")
        self.assertEqual(bodies[0], {"platform": "twitter", "action": "search", "params": {"keyword": "twitterapi 410"}})
        self.assertEqual(bodies[1], {"platform": "twitter", "action": "user_posts", "params": {"username": "everyinfra"}})

    async def test_web_reader_crawl_uses_target(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraADKClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {fn.__name__: fn for fn in create_everyinfra_adk_tools(client=client)}
        await tools["everyinfra_web_reader"]("https://example.com", mode="crawl")
        self.assertEqual(captured["body"], {"tool": "crawl", "params": {"target": "https://example.com"}})

    async def test_async_job_polling_and_503_retry(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, str(request.url)))
            if len(calls) == 1:
                return httpx.Response(503, text="busy")
            if len(calls) == 2:
                return httpx.Response(202, json={"status": "running", "job_id": "job_adk_9"})
            return httpx.Response(200, json={"status": "completed", "data": {"ok": True}})

        import google_adk_everyinfra.tools as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            client = EveryInfraADKClient(api_key="ei_test", poll_interval=0.01, transport=httpx.MockTransport(handler))
            tools = {fn.__name__: fn for fn in create_everyinfra_adk_tools(client=client)}
            out = await tools["everyinfra_social_data"]("xiaohongshu", "search", keyword="tea")
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(out["status"], "completed")
        self.assertEqual(calls[2], ("GET", "https://api.everyinfra.com/api/v1/jobs/job_adk_9"))

    async def test_video_transcript_bilibili_and_invalid_platform(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraADKClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {fn.__name__: fn for fn in create_everyinfra_adk_tools(client=client)}
        await tools["everyinfra_video_transcript"]("bilibili", "https://www.bilibili.com/video/BV1xx411c7mD")
        self.assertEqual(captured["body"]["action"], "subtitles")
        with self.assertRaises(ValueError):
            await tools["everyinfra_video_transcript"]("vimeo", "https://vimeo.com/1")


if __name__ == "__main__":
    unittest.main()
