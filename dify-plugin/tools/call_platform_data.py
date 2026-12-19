from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import request_everyinfra


class CallPlatformDataTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key", "")).strip()
        platform = str(tool_parameters.get("platform", "")).strip()
        action = str(tool_parameters.get("action", "")).strip()
        raw_params = tool_parameters.get("params_json", "{}")
        params = json.loads(raw_params) if isinstance(raw_params, str) else dict(raw_params or {})
        if not isinstance(params, dict):
            raise ValueError("params_json must decode to a JSON object.")
        result = request_everyinfra(
            api_key=api_key,
            method="POST",
            path="/api/v1/social",
            body={"platform": platform, "action": action, "params": params},
            auto_poll=True,
        )
        yield self.create_json_message(result)
        yield self.create_text_message(json.dumps(result, ensure_ascii=False))
