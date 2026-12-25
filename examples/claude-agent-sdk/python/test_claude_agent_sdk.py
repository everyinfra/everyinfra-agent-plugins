"""100% offline mocked unit tests for EveryInfra + Claude Agent SDK (Python)."""

from __future__ import annotations

import asyncio
import os
import pathlib
import socket
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import everyinfra_claude_agent as mod


def _block_network(*_args: object, **_kwargs: object) -> None:
    raise AssertionError("Outbound network call blocked in offline unit test")


class TestClaudeAgentSdkPython(unittest.TestCase):
    def test_missing_key_surfaces_auth_flywheel(self) -> None:
        with patch.object(socket.socket, "connect", side_effect=_block_network), patch.dict(
            os.environ, {"EVERYINFRA_API_KEY": ""}, clear=False
        ):
            with self.assertRaises(ValueError) as ctx:
                mod.build_everyinfra_mcp_server()
            msg = str(ctx.exception)
            self.assertIn("https://everyinfra.com/auth.md", msg)
            self.assertIn("https://api.everyinfra.com/api/v1/social/catalog?compact=1", msg)
            self.assertIn("https://everyinfra.com/en/prepaid?ref=d1-claude-sdk-b1", msg)

    def test_mcp_server_config_targets_live_streamable_http_endpoint(self) -> None:
        with patch.object(socket.socket, "connect", side_effect=_block_network):
            cfg = mod.build_everyinfra_mcp_server(api_key="ei_test_key")
            self.assertEqual(cfg["type"], "http")
            self.assertEqual(cfg["url"], "https://api.everyinfra.com/mcp")
            self.assertEqual(cfg["headers"]["Authorization"], "Bearer ei_test_key")

    def test_firecrawl_migration_prompt_validates_url(self) -> None:
        with patch.object(socket.socket, "connect", side_effect=_block_network):
            prompt = mod.build_firecrawl_migration_prompt("https://everyinfra.com/en/docs")
            self.assertIn("`read`, `map`, `crawl`", prompt)
            with self.assertRaises(ValueError):
                mod.build_firecrawl_migration_prompt("ftp://invalid")

    def test_run_agent_wires_mcp_options_offline(self) -> None:
        captured: dict = {}

        class FakeOptions:
            def __init__(self, **kwargs: object) -> None:
                captured["options"] = kwargs

        async def fake_query(*, prompt: str, options: object):
            captured["prompt"] = prompt
            yield {"result": "structured-json-ok"}

        with patch.object(socket.socket, "connect", side_effect=_block_network), patch.dict(
            os.environ, {"EVERYINFRA_API_KEY": "ei_mock_token"}, clear=False
        ):
            msgs = asyncio.run(mod.run_agent("check reddit", query_fn=fake_query, options_cls=FakeOptions))
            self.assertEqual(msgs, [{"result": "structured-json-ok"}])
            self.assertEqual(captured["prompt"], "check reddit")
            self.assertEqual(
                captured["options"]["mcp_servers"]["everyinfra"]["url"],
                "https://api.everyinfra.com/mcp",
            )
            self.assertEqual(captured["options"]["allowed_tools"], ["mcp__everyinfra__*"])


if __name__ == "__main__":
    unittest.main()
