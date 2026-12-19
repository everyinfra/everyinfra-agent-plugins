from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import request_everyinfra

ALLOWED_SCENARIOS = {
    "search",
    "comments_batch",
    "pgy_content_square",
    "product_search",
    "search_users",
    "reviews",
}


class XiaohongshuSuiteTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key", "")).strip()
        scenario = str(tool_parameters.get("scenario", "search")).strip()
        raw = str(tool_parameters.get("query_or_urls", "")).strip()
        if scenario not in ALLOWED_SCENARIOS:
            raise ValueError(f"Unsupported Xiaohongshu scenario: {scenario}")
        if scenario == "comments_batch":
            params: dict[str, Any] = {"urls": [u.strip() for u in raw.splitlines() if u.strip()]}
        elif scenario == "reviews":
            params = {"product_id": raw}
        else:
            params = {"keyword": raw}
        result = request_everyinfra(
            api_key=api_key,
            method="POST",
            path="/api/v1/social",
            body={"platform": "xiaohongshu", "action": scenario, "params": params},
            auto_poll=True,
        )
        yield self.create_json_message(result)
        yield self.create_text_message(json.dumps(result, ensure_ascii=False))
