from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import TRANSCRIPT_ACTIONS, request_everyinfra


class ExtractVideoTranscriptTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key", "")).strip()
        platform = str(tool_parameters.get("platform", "youtube")).strip().lower()
        url = str(tool_parameters.get("url", "")).strip()
        if platform not in TRANSCRIPT_ACTIONS:
            raise ValueError(f"Unsupported transcript platform: {platform}")
        result = request_everyinfra(
            api_key=api_key,
            method="POST",
            path="/api/v1/social",
            body={
                "platform": platform,
                "action": TRANSCRIPT_ACTIONS[platform],
                "params": {"url": url},
            },
            auto_poll=True,
        )
        yield self.create_json_message(result)
        yield self.create_text_message(json.dumps(result, ensure_ascii=False))
