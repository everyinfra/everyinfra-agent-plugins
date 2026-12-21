"""Async unit tests for semantic-kernel-everyinfra against real semantic_kernel.Kernel."""

import json
import unittest
import httpx
from semantic_kernel import Kernel

from semantic_kernel_everyinfra import EveryInfraPlugin


class SemanticKernelEveryInfraTests(unittest.IsolatedAsyncioTestCase):
    async def test_kernel_invoke_web_search(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["url"] = str(request.url)
            captured["auth"] = request.headers.get("authorization")
            captured["idem"] = request.headers.get("idempotency-key")
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "results": [{"title": "EveryInfra"}]})

        kernel = Kernel()
        kernel.add_plugin(EveryInfraPlugin(api_key="ei_test", transport=httpx.MockTransport(handler)), plugin_name="everyinfra")
        res = await kernel.invoke(plugin_name="everyinfra", function_name="web_search", query="google cse replacement", num=5)
        parsed = json.loads(str(res))
        self.assertTrue(parsed["ok"])
        self.assertEqual(captured["url"], "https://api.everyinfra.com/api/v1/search")
        self.assertEqual(captured["auth"], "Bearer ei_test")
        self.assertTrue(captured["idem"].startswith("sk-"))
        self.assertEqual(captured["body"], {"tool": "web", "params": {"q": "google cse replacement", "num": 5}})

    async def test_kernel_invoke_web_reader_crawl(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "pages": 2})

        kernel = Kernel()
        kernel.add_plugin(EveryInfraPlugin(api_key="ei_test", transport=httpx.MockTransport(handler)), plugin_name="everyinfra")
        res = await kernel.invoke(plugin_name="everyinfra", function_name="web_reader", url="https://example.com", mode="crawl")
        self.assertEqual(json.loads(str(res))["pages"], 2)
        self.assertEqual(captured["body"], {"tool": "crawl", "params": {"target": "https://example.com"}})

    async def test_kernel_invoke_video_transcript_youtube(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "transcript": "hi"})

        kernel = Kernel()
        kernel.add_plugin(EveryInfraPlugin(api_key="ei_test", transport=httpx.MockTransport(handler)), plugin_name="everyinfra")
        await kernel.invoke(plugin_name="everyinfra", function_name="video_transcript", platform="youtube", url="https://youtu.be/k8MffCphXJY")
        self.assertEqual(captured["body"]["action"], "transcript")

    async def test_kernel_async_job_polling(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, str(request.url)))
            if len(calls) == 1:
                return httpx.Response(202, json={"status": "queued", "job_id": "job_sk_1"})
            return httpx.Response(200, json={"status": "completed", "data": {"notes": 4}})

        kernel = Kernel()
        kernel.add_plugin(
            EveryInfraPlugin(api_key="ei_test", poll_interval=0.01, transport=httpx.MockTransport(handler)),
            plugin_name="everyinfra",
        )
        res = await kernel.invoke(plugin_name="everyinfra", function_name="xiaohongshu_search", keyword="skincare")
        self.assertEqual(json.loads(str(res))["status"], "completed")
        self.assertEqual(calls[1], ("GET", "https://api.everyinfra.com/api/v1/jobs/job_sk_1"))

    async def test_kernel_retry_on_503(self):
        attempts = {"n": 0}

        def handler(request: httpx.Request) -> httpx.Response:
            attempts["n"] += 1
            if attempts["n"] == 1:
                return httpx.Response(503, text="busy")
            return httpx.Response(200, json={"ok": True})

        import semantic_kernel_everyinfra.plugin as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            kernel = Kernel()
            kernel.add_plugin(EveryInfraPlugin(api_key="ei_test", transport=httpx.MockTransport(handler)), plugin_name="everyinfra")
            res = await kernel.invoke(plugin_name="everyinfra", function_name="social_data", platform="pinduoduo", action="shop_products", extra_params_json='{"shop_id":"123"}')
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(attempts["n"], 2)
        self.assertTrue(json.loads(str(res))["ok"])

    async def test_plugin_registers_5_functions(self):
        kernel = Kernel()
        plugin = kernel.add_plugin(EveryInfraPlugin(api_key="ei_test"), plugin_name="everyinfra")
        self.assertEqual(len(plugin.functions), 5)


if __name__ == "__main__":
    unittest.main()
