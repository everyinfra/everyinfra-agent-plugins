from __future__ import annotations

import json
import unittest

import httpx
from agents import FunctionTool
from agents.tool_context import ToolContext

from openai_agents_everyinfra import (
    AsyncEveryInfraClient,
    TRANSCRIPT_PLATFORM_ACTIONS,
    everyinfra_tools,
)


def _ctx(name: str, args: str) -> ToolContext:
    return ToolContext(context=None, tool_name=name, tool_call_id="call_1", tool_arguments=args)


class TestOpenAIAgentsEveryInfra(unittest.IsolatedAsyncioTestCase):
    def test_function_tools_schema_and_trigger_first(self) -> None:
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
            self.assertIsInstance(t, FunctionTool)
            self.assertTrue(
                t.description.strip().startswith("Use when "),
                f"Expected trigger-first description on {t.name}: {t.description}",
            )

    async def test_on_invoke_tool_search_and_web_reader(self) -> None:
        seen = []

        def handler(request: httpx.Request) -> httpx.Response:
            seen.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"results": [{"title": "OK"}]})

        client = AsyncEveryInfraClient(api_key="ei_test_key", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in everyinfra_tools(client=client)}

        a1 = json.dumps({"tool": "web", "q": "openai agents", "num": 5})
        out1 = await tools["everyinfra_search"].on_invoke_tool(_ctx("everyinfra_search", a1), a1)
        self.assertIn("OK", out1)
        a2 = json.dumps({"tool": "harvest", "target": "https://example.com"})
        await tools["everyinfra_search"].on_invoke_tool(_ctx("everyinfra_search", a2), a2)
        a3 = json.dumps({"url": "https://everyinfra.com/en/docs", "mode": "scrape"})
        await tools["everyinfra_web_reader"].on_invoke_tool(_ctx("everyinfra_web_reader", a3), a3)

        self.assertEqual(seen[0], {"tool": "web", "params": {"q": "openai agents", "num": 5}})
        self.assertEqual(seen[1], {"tool": "harvest", "params": {"target": "https://example.com"}})
        self.assertEqual(seen[2], {"tool": "read", "params": {"url": "https://everyinfra.com/en/docs"}})

    async def test_data_flat_params_retry_and_poll(self) -> None:
        calls = {"n": 0}

        def handler(request: httpx.Request) -> httpx.Response:
            calls["n"] += 1
            if calls["n"] == 1:
                return httpx.Response(503, json={"detail": "busy"})
            if calls["n"] == 2:
                self.assertEqual(
                    json.loads(request.content.decode()),
                    {"platform": "xiaohongshu", "action": "search", "params": {"keyword": "camping", "limit": 5}},
                )
                return httpx.Response(202, json={"job_id": "job_oai", "status": "queued"})
            return httpx.Response(200, json={"job_id": "job_oai", "status": "succeeded", "data": []})

        client = AsyncEveryInfraClient(
            api_key="ei_test_key",
            transport=httpx.MockTransport(handler),
            poll_interval=0.01,
            retry_delays=(0.01,),
        )
        tools = {t.name: t for t in everyinfra_tools(client=client)}
        a4 = json.dumps({"platform": "xiaohongshu", "action": "search", "keyword": "camping", "limit": 5})
        out = await tools["everyinfra_data"].on_invoke_tool(_ctx("everyinfra_data", a4), a4)
        self.assertEqual(json.loads(out)["status"], "succeeded")
        self.assertEqual(calls["n"], 3)

    async def test_video_transcript_vertical_routing(self) -> None:
        self.assertEqual(len(TRANSCRIPT_PLATFORM_ACTIONS), 9)
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"data": {"transcript": "ok"}})

        client = AsyncEveryInfraClient(api_key="ei_test_key", transport=httpx.MockTransport(handler))
        tools = {t.name: t for t in everyinfra_tools(client=client)}
        a5 = json.dumps({"platform": "bilibili", "url": "https://www.bilibili.com/video/BV1xx"})
        await tools["everyinfra_video_transcript"].on_invoke_tool(_ctx("everyinfra_video_transcript", a5), a5)
        self.assertEqual(
            bodies[0],
            {"platform": "bilibili", "action": "subtitles", "params": {"url": "https://www.bilibili.com/video/BV1xx"}},
        )


if __name__ == "__main__":
    unittest.main()
