"""EveryInfra Dify Tool Provider with live API key validation."""

from __future__ import annotations

import urllib.error
import urllib.request
from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class EveryInfraProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("api_key", "")).strip()
        if not api_key:
            raise ToolProviderCredentialValidationError("EveryInfra API key is required.")
        req = urllib.request.Request(
            "https://api.everyinfra.com/api/v1/account",
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "everyinfra-dify-plugin/0.1.0",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status >= 400:
                    raise ToolProviderCredentialValidationError(
                        f"EveryInfra credential validation returned HTTP {resp.status}"
                    )
        except urllib.error.HTTPError as exc:
            raise ToolProviderCredentialValidationError(
                f"Invalid EveryInfra API key (HTTP {exc.code}). Create one at https://everyinfra.com/app?ref=d1-dify-key-b1"
            ) from exc
        except Exception as exc:
            raise ToolProviderCredentialValidationError(
                f"Unable to reach EveryInfra API: {exc}"
            ) from exc
