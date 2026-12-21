# `@everyinfra/anthropic-tools` (Zero-Dep TypeScript / Node Toolkit for Claude Tool Use & Claude Agent SDK)

Zero-dependency TypeScript/Node toolkit connecting Anthropic Claude (`@anthropic-ai/sdk` Messages API & Claude Agent SDK) to [EveryInfra](https://everyinfra.com/en/docs?ref=d1-claude-ts-b1) — **138 platforms (1,142 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`, Google Custom Search JSON API replacement), **31 live X/Twitter endpoints** (`$0.56–$0.79/1K`, TwitterAPI.io HTTP 410 replacement), and **9 per-platform video transcript endpoints** (`$0.56/1K` captions; `$2.50/1K min` ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits.

## Quickstart

```ts
import Anthropic from "@anthropic-ai/sdk";
import {
  EVERYINFRA_ANTHROPIC_TOOLS,
  EveryInfraAnthropicClient,
  executeEveryInfraToolCall,
} from "./src/index.ts";

const anthropic = new Anthropic();
const ei = new EveryInfraAnthropicClient();

const msg = await anthropic.messages.create({
  model: "claude-sonnet-4-5",
  max_tokens: 1024,
  tools: EVERYINFRA_ANTHROPIC_TOOLS,
  messages: [{ role: "user", content: "Search recent X posts and web coverage on MCP servers." }],
});

for (const block of msg.content) {
  if (block.type === "tool_use") {
    const toolResult = await executeEveryInfraToolCall(block, ei);
    console.log(toolResult);
  }
}
```

## Run Tests

```bash
node --test test/index.test.ts
```

## Links

- API Docs: https://everyinfra.com/en/docs?ref=d1-claude-ts-b1
- Console & API Keys: https://everyinfra.com/app?ref=d1-claude-ts-b1
- Official MCP Server: https://everyinfra.com/en/mcp-server?ref=d1-claude-ts-b1
