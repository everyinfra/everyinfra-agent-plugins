"""Official CrewAI quickstart using `crewai-everyinfra`.

Install:
    pip install crewai-everyinfra

Set `EVERYINFRA_API_KEY` before running. Failed synchronous calls are not charged.
"""

from __future__ import annotations

import os


def main() -> None:
    if not os.getenv("EVERYINFRA_API_KEY"):
        raise SystemExit("Set EVERYINFRA_API_KEY (https://everyinfra.com/app?ref=d1-fw-qs-0102)")

    from crewai_everyinfra import (
        EveryInfraWebCrawlerTool,
        EveryInfraXiaohongshuTool,
        get_everyinfra_tools,
    )

    tools = get_everyinfra_tools()
    crawler = EveryInfraWebCrawlerTool()
    xhs = EveryInfraXiaohongshuTool()
    print("CrewAI tools ready:", [t.name for t in tools], "| single tools:", crawler.name, xhs.name)


if __name__ == "__main__":
    main()
