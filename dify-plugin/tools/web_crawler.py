from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import request_everyinfra

ALLOWED_MODES = {"read", "map", "crawl", "screenshot"}


class WebCrawlerTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key", "")).strip()
        target_url = str(tool_parameters.get("url", "")).strip()
        mode = str(tool_parameters.get("mode", "read")).strip().lower()
        if mode == "scrape":
            mode = "read"
        if mode not in ALLOWED_MODES:
            raise ValueError(f"Unsupported web_crawler mode: {mode}")

        if mode == "screenshot":
            result = request_everyinfra(
                api_key=api_key,
                method="POST",
                path="/api/v1/social",
                body={
                    "platform": "web_reader",
                    "action": "screenshot",
                    "params": {"url": target_url},
                },
                auto_poll=True,
            )
        else:
            params: dict[str, Any] = {"url": target_url}
            raw_num = tool_parameters.get("num")
            if raw_num is not None and str(raw_num).strip() and mode in {"map", "crawl"}:
                params["num"] = int(float(raw_num))
            instructions = str(tool_parameters.get("instructions", "") or "").strip()
            if instructions and mode == "crawl":
                params["instructions"] = instructions

            result = request_everyinfra(
                api_key=api_key,
                method="POST",
                path="/api/v1/search",
                body={"tool": mode, "params": params},
                auto_poll=True,
            )

        yield self.create_json_message(result)
        yield self.create_text_message(json.dumps(result, ensure_ascii=False))
