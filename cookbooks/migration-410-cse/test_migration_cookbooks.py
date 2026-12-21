"""Unit tests covering both LangGraph and PydanticAI migration cookbooks (zero network)."""

import json
import unittest
import httpx
from pydantic_ai.models.test import TestModel

from langgraph_migration_agent import (
    google_cse_dropin,
    x_search_dropin,
    x_user_posts_dropin,
)
from pydantic_ai_migration_agent import EveryInfraMigrationDeps, create_migration_agent


class MigrationCookbookTests(unittest.IsolatedAsyncioTestCase):
    def test_langgraph_x_search_maps_legacy_tweets(self):
        captured = {}

        def fake(url, payload, headers):
            captured.update(url=url, payload=payload, headers=headers)
            return {"data": {"results": [{"id": "19001", "text": "Migrated off TwitterAPI.io", "like_count": 42}]}}

        out = x_search_dropin("TwitterAPI.io 410", api_key="ei_test", transport=fake)
        self.assertEqual(out["status"], "success")
        self.assertEqual(out["tweets"][0]["id"], "19001")
        self.assertEqual(out["tweets"][0]["likeCount"], 42)
        self.assertEqual(captured["payload"], {"platform": "twitter", "action": "search", "params": {"keyword": "TwitterAPI.io 410"}})
        self.assertTrue(captured["headers"]["Idempotency-Key"].startswith("lgmig-"))

    def test_langgraph_x_user_posts_strips_at_sign(self):
        captured = {}

        def fake(url, payload, headers):
            captured["payload"] = payload
            return {"data": {"results": [{"id": "19002", "text": "hello"}]}}

        out = x_user_posts_dropin("@n8n_io", api_key="ei_test", transport=fake)
        self.assertEqual(out["username"], "n8n_io")
        self.assertEqual(captured["payload"]["params"], {"username": "n8n_io"})

    def test_langgraph_google_cse_maps_legacy_items(self):
        def fake(url, payload, headers):
            self.assertEqual(payload, {"tool": "web", "params": {"q": "everyinfra", "num": 5}})
            return {"data": {"results": [{"title": "EveryInfra Docs", "url": "https://everyinfra.com/en/docs", "snippet": "138 platforms"}]}}

        out = google_cse_dropin("everyinfra", num=5, api_key="ei_test", transport=fake)
        self.assertEqual(out["kind"], "customsearch#search")
        self.assertEqual(out["items"][0]["displayLink"], "everyinfra.com")

    async def test_pydantic_ai_agent_runs_all_three_dropin_tools(self):
        seen_paths = []

        def handler(request: httpx.Request) -> httpx.Response:
            body = json.loads(request.content.decode())
            seen_paths.append((request.url.path, body.get("action") or body.get("tool")))
            if request.url.path == "/api/v1/search":
                return httpx.Response(200, json={"data": {"results": [{"title": "CSE Result", "url": "https://everyinfra.com/en/docs", "snippet": "ok"}]}})
            return httpx.Response(200, json={"data": {"results": [{"id": "19009", "text": "live tweet"}]}})

        agent = create_migration_agent(model=TestModel())
        deps = EveryInfraMigrationDeps(api_key="ei_test", transport=httpx.MockTransport(handler))
        res = await agent.run("Search X and web for TwitterAPI.io migration", deps=deps)
        self.assertTrue(isinstance(res.output, str))
        self.assertIn(("/api/v1/social", "search"), seen_paths)
        self.assertIn(("/api/v1/social", "user_posts"), seen_paths)
        self.assertIn(("/api/v1/search", "web"), seen_paths)

    async def test_pydantic_ai_retry_on_503(self):
        attempts = {"n": 0}

        def handler(request: httpx.Request) -> httpx.Response:
            attempts["n"] += 1
            if attempts["n"] == 1:
                return httpx.Response(503, text="busy")
            return httpx.Response(200, json={"data": {"results": []}})

        import pydantic_ai_migration_agent as mod
        orig = mod.RETRY_DELAYS
        mod.RETRY_DELAYS = (0.01, 0.01)
        try:
            deps = EveryInfraMigrationDeps(api_key="ei_test", transport=httpx.MockTransport(handler))
            out = await deps.post("/api/v1/search", {"tool": "web", "params": {"q": "test"}})
        finally:
            mod.RETRY_DELAYS = orig
        self.assertEqual(attempts["n"], 2)
        self.assertEqual(out["data"]["results"], [])


if __name__ == "__main__":
    unittest.main()
