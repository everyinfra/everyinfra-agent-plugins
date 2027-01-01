"""Official LlamaIndex quickstart using `llama-index-tools-everyinfra`.

Install:
    pip install llama-index-tools-everyinfra

Set `EVERYINFRA_API_KEY` before running. Failed synchronous calls are not charged.
"""

from __future__ import annotations

import os


def main() -> None:
    if not os.getenv("EVERYINFRA_API_KEY"):
        raise SystemExit("Set EVERYINFRA_API_KEY (https://everyinfra.com/app?ref=d1-fw-qs-0102)")

    from llama_index.tools.everyinfra import EveryInfraToolSpec

    spec = EveryInfraToolSpec()
    tools = spec.to_tool_list()
    print(f"Loaded {len(tools)} LlamaIndex tools:", [t.metadata.name for t in tools])


if __name__ == "__main__":
    main()
