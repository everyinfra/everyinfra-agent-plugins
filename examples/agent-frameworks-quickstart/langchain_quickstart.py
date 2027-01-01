"""Official LangChain quickstart using `langchain-everyinfra`.

Install:
    pip install langchain-everyinfra

Set `EVERYINFRA_API_KEY` before running. Failed synchronous calls are not charged.
"""

from __future__ import annotations

import os


def main() -> None:
    if not os.getenv("EVERYINFRA_API_KEY"):
        raise SystemExit("Set EVERYINFRA_API_KEY (https://everyinfra.com/app?ref=d1-fw-qs-0102)")

    from langchain_everyinfra import (
        EveryInfraDataTool,
        EveryInfraToolkit,
        EveryInfraWebLoader,
    )

    # 1. Load clean Markdown from any public web page ($0.69/1K)
    docs = EveryInfraWebLoader(urls=["https://everyinfra.com/en/docs"]).load()
    print(f"Loaded {len(docs)} markdown doc(s), first len={len(docs[0].page_content)}")

    # 2. Structured public data call across 184 platforms / 1,914 APIs
    data_tool = EveryInfraDataTool()
    sample = data_tool.invoke(
        {"platform": "reddit", "action": "search", "params": {"query": "structured data api", "limit": 5}}
    )
    print("Structured data sample:", str(sample)[:240])

    # 3. Full toolkit ready for LangGraph / LangChain agents
    toolkit = EveryInfraToolkit()
    print("Available LangChain tools:", [t.name for t in toolkit.get_tools()])


if __name__ == "__main__":
    main()
