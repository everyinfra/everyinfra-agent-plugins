from __future__ import annotations

import json
import unittest

import httpx

from pydantic_ai_everyinfra import (
    AsyncEveryInfraClient,
    EveryInfraError,
    TRANSCRIPT_PLATFORM_ACTIONS,
    everyinfra_tools,
)


class TestPydanticAIEveryInfra(unittest.IsolatedAsyncioTestCase):
    def test_tools_registration_and_trigger_first_descriptions(self) -> None:
        tools = everyinfra_tools(api_key="ei_test_key")
        self.assertEqual(
            [t.name for t in tools],
            [
                "everyinfra_search",
                "everyinfra_web_reader",
                "everyinfra_data",
                "everyinfra_video_transcript",
                "everyinfra_catalog",
            ],
        )
        for t in tools:
            desc = (t.description or "").strip()
            self.assertTrue(desc.startswith("Use when "), f"Expected trigger-first description on {t.name}: {desc}")

    async def test_search_strict_param_routing(self) -> None:
        seen = []

        def handler(request: httpx.Request) -> httpx.Response:
            seen.append((request.url.path, dict(request.headers), json.loads(request.content.decode())))
            return httpx.Response(200, json={"results": [{"title": "PydanticAI", "url": "https://ai.pydantic.dev"}]})

        client = AsyncEveryInfraClient(
            api_key="ei_test_key",
            transport=httpx.MockTransport(handler),
            retry_delays=(),
        )
        tools = {t.name: t for t in everyinfra_tools(client=client)}

        out_web = await tools["everyinfra_search"].function(tool="web", q="pydantic ai", num=5)
        self.assertIn("PydanticAI", out_web)
        await tools["everyinfra_search"].function(tool="read", url="https://everyinfra.com/en/docs")
        await tools["everyinfra_search"].function(tool="harvest", target="https://example.com", num=2)

        self.assertEqual(seen[0][2], {"tool": "web", "params": {"q": "pydantic ai", "num": 5}})
        self.assertEqual(seen[1][2], {"tool": "read", "params": {"url": "https://everyinfra.com/en/docs"}})
        self.assertEqual(seen[2][2], {"tool": "harvest", "params": {"target": "https://example.com", "num": 2}})
        self.assertIn("idempotency-key", {k.lower() for k in seen[0][1]})

    async def test_web_reader_firecrawl_410_drop_in(self) -> None:
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"results": [{"content": "# Docs"}]})

        client = AsyncEveryInfraClient(api_key="ei_test_key", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in everyinfra_tools(client=client)}

        await tools["everyinfra_web_reader"].function(url="https://everyinfra.com/en/docs", mode="scrape")
        await tools["everyinfra_web_reader"].function(
            url="https://everyinfra.com/en/docs", mode="crawl", num=5, instructions="pricing"
        )
        self.assertEqual(bodies[0], {"tool": "read", "params": {"url": "https://everyinfra.com/en/docs"}})
        self.assertEqual(
            bodies[1],
            {"tool": "crawl", "params": {"url": "https://everyinfra.com/en/docs", "num": 5, "instructions": "pricing"}},
        )

    async def test_data_flat_params_503_retry_and_async_polling(self) -> None:
        calls = {"n": 0}
        seen = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls["n"] += 1
            seen.append(request.url.path)
            if calls["n"] == 1:
                return httpx.Response(503, json={"detail": "transient"})
            if calls["n"] == 2:
                body = json.loads(request.content.decode())
                self.assertEqual(
                    body,
                    {"platform": "xiaohongshu", "action": "search", "params": {"keyword": "camping", "limit": 10}},
                )
                return httpx.Response(202, json={"job_id": "job_77", "status": "queued"})
            if request.url.path == "/api/v1/jobs/job_77":
                return httpx.Response(200, json={"job_id": "job_77", "status": "succeeded", "data": [{"title": "ok"}]})
            return httpx.Response(404, json={"detail": "not found"})

        client = AsyncEveryInfraClient(
            api_key="ei_test_key",
            transport=httpx.MockTransport(handler),
            poll_interval=0.01,
            retry_delays=(0.01,),
        )
        tools = {t.name: t for t in everyinfra_tools(client=client)}
        out = await tools["everyinfra_data"].function(
            platform="xiaohongshu", action="search", keyword="camping", limit=10
        )
        self.assertEqual(json.loads(out)["status"], "succeeded")
        self.assertEqual(calls["n"], 3)

    async def test_video_transcript_vertical_mapping(self) -> None:
        self.assertEqual(len(TRANSCRIPT_PLATFORM_ACTIONS), 9)
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"data": {"transcript": "hello"}})

        client = AsyncEveryInfraClient(api_key="ei_test_key", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in everyinfra_tools(client=client)}
        out = await tools["everyinfra_video_transcript"].function(
            platform="bilibili", url="https://www.bilibili.com/video/BV1xx"
        )
        self.assertIn("hello", out)
        self.assertEqual(
            bodies[0],
            {"platform": "bilibili", "action": "subtitles", "params": {"url": "https://www.bilibili.com/video/BV1xx"}},
        )

    async def test_missing_api_key_raises(self) -> None:
        client = AsyncEveryInfraClient(api_key="")
        tools = {t.name: t for t in everyinfra_tools(client=client)}
        with unittest.mock.patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(EveryInfraError):
                await tools["everyinfra_catalog"].function()


if __name__ == "__main__":
    unittest.main()
