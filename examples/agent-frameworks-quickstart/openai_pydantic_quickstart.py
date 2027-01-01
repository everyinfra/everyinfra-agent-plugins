"""Official OpenAI Agents SDK & PydanticAI quickstart.

Install:
    pip install openai-agents-everyinfra pydantic-ai-everyinfra

Set `EVERYINFRA_API_KEY` before running. Failed synchronous calls are not charged.
"""

from __future__ import annotations

import os


def inspect_openai_agents() -> list[str]:
    from openai_agents_everyinfra import everyinfra_tools

    tools = everyinfra_tools()
    return [getattr(t, "name", str(t)) for t in tools]


def inspect_pydantic_ai() -> list[str]:
    from pydantic_ai_everyinfra import everyinfra_tools

    tools = everyinfra_tools()
    return [getattr(t, "name", str(t)) for t in tools]


def main() -> None:
    if not os.getenv("EVERYINFRA_API_KEY"):
        raise SystemExit("Set EVERYINFRA_API_KEY (https://everyinfra.com/app?ref=d1-fw-qs-0102)")

    print("OpenAI Agents tools:", inspect_openai_agents())
    print("PydanticAI tools:", inspect_pydantic_ai())


if __name__ == "__main__":
    main()
