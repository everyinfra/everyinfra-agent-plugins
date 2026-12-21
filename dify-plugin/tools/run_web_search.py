from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import request_everyinfra

URL_TOOLS = {"read", "map", "crawl", "similar", "lens"}


class RunWebSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key", "")).strip()
        tool_name = str(tool_parameters.get("tool", "web")).strip()
        val = str(tool_parameters.get("query_or_url", "")).strip()
        params = {"url": val} if tool_name in URL_TOOLS else ({"target": val} if tool_name == "harvest" else {"q": val})
        result = request_everyinfra(
            api_key=api_key,
            method="POST",
            path="/api/v1/search",
            body={"tool": tool_name, "params": params},
            auto_poll=True,
        )
        yield self.create_json_message(result)
        yield self.create_text_message(json.dumps(result, ensure_ascii=False))
