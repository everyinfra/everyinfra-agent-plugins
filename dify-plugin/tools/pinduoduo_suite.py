from __future__ import annotations

import json
import re
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import request_everyinfra

ALLOWED_SCENARIOS = {
    "search",
    "reviews",
    "subsidy_check",
    "shop_info",
    "shop_products",
    "trending_searches",
}


class PinduoduoSuiteTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key", "")).strip()
        scenario = str(tool_parameters.get("scenario", "search")).strip()
        raw = str(tool_parameters.get("input_value", "") or "").strip()
        if scenario not in ALLOWED_SCENARIOS:
            raise ValueError(f"Unsupported Pinduoduo scenario: {scenario}")

        params: dict[str, Any] = {}
        if scenario == "search":
            params["keyword"] = raw
        elif scenario == "reviews":
            params["product_id"] = raw
        elif scenario == "subsidy_check":
            params["product_ids"] = [x.strip() for x in re.split(r"[\n,]+", raw) if x.strip()]
        elif scenario in {"shop_info", "shop_products"}:
            params["shop_id"] = raw

        result = request_everyinfra(
            api_key=api_key,
            method="POST",
            path="/api/v1/social",
            body={"platform": "pinduoduo", "action": scenario, "params": params},
            auto_poll=True,
        )
        yield self.create_json_message(result)
        yield self.create_text_message(json.dumps(result, ensure_ascii=False))
