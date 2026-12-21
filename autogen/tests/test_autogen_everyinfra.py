"""Async unit tests for autogen-everyinfra against real autogen_core.tools.FunctionTool."""

import json
import unittest
import httpx
from autogen_core import CancellationToken

from autogen_everyinfra import EveryInfraAutoGenClient, create_everyinfra_autogen_tools


class AutoGenEveryInfraTests(unittest.IsolatedAsyncioTestCase):
    async def test_web_search_tool_sends_bearer_and_idempotency(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["url"] = str(request.url)
            captured["auth"] = request.headers.get("authorization")
            captured["idem"] = request.headers.get("idempotency-key")
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "results": [{"title": "EveryInfra"}]})

        client = EveryInfraAutoGenClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_autogen_tools(client=client)}
        self.assertEqual(len(tools), 5)

        out = await tools["everyinfra_web_search"].run_json({"query": "n8n MCP", "tool": "web", "num": 5}, CancellationToken())
        parsed = json.loads(out)
        self.assertTrue(parsed["ok"])
        self.assertEqual(captured["url"], "https://api.everyinfra.com/api/v1/search")
        self.assertEqual(captured["auth"], "Bearer ei_test")
        self.assertTrue(captured["idem"].startswith("ag-"))
        self.assertEqual(captured["body"], {"tool": "web", "params": {"q": "n8n MCP", "num": 5}})

    async def test_web_reader_crawl_uses_target_param(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "pages": 3})

        client = EveryInfraAutoGenClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_autogen_tools(client=client)}
        out = await tools["everyinfra_web_reader"].run_json({"url": "https://example.com", "mode": "crawl"}, CancellationToken())
        self.assertEqual(json.loads(out)["pages"], 3)
        self.assertEqual(captured["body"], {"tool": "crawl", "params": {"target": "https://example.com"}})

    async def test_video_transcript_routes_bilibili_to_subtitles(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "text": "hello"})

        client = EveryInfraAutoGenClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_autogen_tools(client=client)}
        await tools["everyinfra_video_transcript"].run_json(
            {"platform": "bilibili", "url": "https://www.bilibili.com/video/BV1xx411c7mD"}, CancellationToken()
        )
        self.assertEqual(captured["body"]["action"], "subtitles")

    async def test_async_job_polling(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, str(request.url)))
            if len(calls) == 1:
                return httpx.Response(202, json={"status": "running", "job_id": "job_ag_1"})
            return httpx.Response(200, json={"status": "completed", "data": {"items": [1]}})

        client = EveryInfraAutoGenClient(api_key="ei_test", poll_interval=0.01, transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_autogen_tools(client=client)}
        out = json.loads(await tools["everyinfra_xiaohongshu_search"].run_json({"keyword": "coffee"}, CancellationToken()))
        self.assertEqual(out["status"], "completed")
        self.assertEqual(calls[1], ("GET", "https://api.everyinfra.com/api/v1/jobs/job_ag_1"))

    async def test_retry_on_503(self):
        attempts = {"n": 0}

        def handler(request: httpx.Request) -> httpx.Response:
            attempts["n"] += 1
            if attempts["n"] == 1:
                return httpx.Response(503, text="busy")
            return httpx.Response(200, json={"ok": True})

        client = EveryInfraAutoGenClient(api_key="ei_test", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in create_everyinfra_autogen_tools(client=client)}
        # Monkeypatch fast retry delays for test
        import autogen_everyinfra.tools as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            out = json.loads(await tools["everyinfra_social_data"].run_json(
                {"platform": "tiktok", "action": "search", "keyword": "ai"}, CancellationToken()
            ))
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(attempts["n"], 2)
        self.assertTrue(out["ok"])

    async def test_unsupported_transcript_platform_raises(self):
        client = EveryInfraAutoGenClient(api_key="ei_test", transport=httpx.MockTransport(lambda r: httpx.Response(200)))
        tools = {t.name: t for t in create_everyinfra_autogen_tools(client=client)}
        with self.assertRaises(ValueError):
            await tools["everyinfra_video_transcript"].run_json({"platform": "vimeo", "url": "https://vimeo.com/1"}, CancellationToken())


if __name__ == "__main__":
    unittest.main()
