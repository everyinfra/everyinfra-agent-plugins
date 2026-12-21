"""Unit tests for agno-everyinfra against real agno.tools.Toolkit."""

import json
import unittest
import httpx

from agno_everyinfra import EveryInfraTools


class AgnoEveryInfraTests(unittest.TestCase):
    def test_registers_5_functions_on_real_agno_toolkit(self):
        tk = EveryInfraTools(api_key="ei_test", transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})))
        self.assertEqual(len(tk.functions), 5)

    def test_web_search_sends_bearer_and_idempotency(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["auth"] = request.headers.get("authorization")
            captured["idem"] = request.headers.get("idempotency-key")
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True, "results": [{"title": "Agno"}]})

        tk = EveryInfraTools(api_key="ei_test", transport=httpx.MockTransport(handler))
        out = json.loads(tk.everyinfra_web_search("agno toolkit", tool="web", num=5))
        self.assertTrue(out["ok"])
        self.assertEqual(captured["auth"], "Bearer ei_test")
        self.assertTrue(captured["idem"].startswith("agno-"))
        self.assertEqual(captured["body"], {"tool": "web", "params": {"q": "agno toolkit", "num": 5}})

    def test_x_search_and_user_posts(self):
        bodies = []

        def handler(request: httpx.Request) -> httpx.Response:
            bodies.append(json.loads(request.content.decode()))
            return httpx.Response(200, json={"ok": True})

        tk = EveryInfraTools(api_key="ei_test", transport=httpx.MockTransport(handler))
        tk.everyinfra_x_search(keyword="twitterapi 410")
        tk.everyinfra_x_search(username="@AgnoAgi")
        self.assertEqual(bodies[0], {"platform": "twitter", "action": "search", "params": {"keyword": "twitterapi 410"}})
        self.assertEqual(bodies[1], {"platform": "twitter", "action": "user_posts", "params": {"username": "AgnoAgi"}})

    def test_web_reader_crawl_target(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        tk = EveryInfraTools(api_key="ei_test", transport=httpx.MockTransport(handler))
        tk.everyinfra_web_reader("https://example.com", mode="crawl")
        self.assertEqual(captured["body"], {"tool": "crawl", "params": {"target": "https://example.com"}})

    def test_503_retry_and_async_polling(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, str(request.url)))
            if len(calls) == 1:
                return httpx.Response(503, text="busy")
            if len(calls) == 2:
                return httpx.Response(202, json={"status": "running", "job_id": "job_ag_42"})
            return httpx.Response(200, json={"status": "completed", "data": {"ok": True}})

        import agno_everyinfra.toolkit as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            tk = EveryInfraTools(api_key="ei_test", poll_interval=0.01, transport=httpx.MockTransport(handler))
            out = json.loads(tk.everyinfra_social_data("xiaohongshu", "search", keyword="ai"))
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(out["status"], "completed")
        self.assertEqual(calls[2], ("GET", "https://api.everyinfra.com/api/v1/jobs/job_ag_42"))

    def test_video_transcript_and_invalid_platform(self):
        captured = {}

        def handler(request: httpx.Request) -> httpx.Response:
            captured["body"] = json.loads(request.content.decode())
            return httpx.Response(200, json={"ok": True})

        tk = EveryInfraTools(api_key="ei_test", transport=httpx.MockTransport(handler))
        tk.everyinfra_video_transcript("bilibili", "https://www.bilibili.com/video/BV1xx411c7mD")
        self.assertEqual(captured["body"]["action"], "subtitles")
        with self.assertRaises(ValueError):
            tk.everyinfra_video_transcript("vimeo", "https://vimeo.com/1")


if __name__ == "__main__":
    unittest.main()
