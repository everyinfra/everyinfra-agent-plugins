# `@everyinfra/ai-sdk` — Official Vercel AI SDK Tools for EveryInfra

[![Official Chrome Extension](https://img.shields.io/badge/Chrome_Extension-Page_Data_to_JSON_%26_MCP-4285F4?style=flat-square&logo=googlechrome&logoColor=white)](https://chromewebstore.google.com/detail/gnmkblkcbedikacekhcbjklafgdifknk)

Official [Vercel AI SDK](https://ai-sdk.dev) (`ai` v5/v6/v7) tools for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-vercel-ai-b1):

- **176 structured public-data platforms (1,820 APIs)**: TikTok, TikTok Shop, YouTube, Xiaohongshu (RedNote), Douyin, Instagram, Amazon, Shopee, Pinduoduo, 1688, X (Twitter), Reddit, LinkedIn, Google Maps, and ChatGPT/Perplexity citations.
- **17 live web search & Markdown crawl tools (`$0.69/1K`)**: `web`, `deep`, `news`, `forum`, `scholar`, `shopping`, `places`, `semantic`, `crosscheck`, plus Firecrawl v1 HTTP 410 drop-in `read`, `map`, and `crawl`.
- **9 platform-native video transcript endpoints**: `youtube/transcript`, `tiktok/transcript`, `douyin/transcript`, `bilibili/subtitles`, `twitter/video_transcript`, `reddit/post_transcript`, `facebook/post_transcript`, `linkedin/transcript`, `youku/transcript` (`$0.56/1K` native captions; `$2.50/1K min` long-video ASR).
- **Production reliability built in**: flat top-level parameters, automatic `Idempotency-Key`, `429/502/503/504` exponential backoff, and automatic async `job_id` polling. Pay-as-you-go USD from `$0.56/1K` with per-key spend caps and RPM limits.

## Installation

> **Zero-install Remote MCP option**: If you want to connect immediately without building local files, use [`examples/vercel-ai-sdk/`](../examples/vercel-ai-sdk/) with `experimental_createMCPClient` against `https://api.everyinfra.com/mcp`.

`@everyinfra/ai-sdk` is maintained in this repository as a TypeScript source module (pending public npm publication). Clone and build locally:

```bash
git clone https://github.com/everyinfra/everyinfra-agent-plugins.git
cd everyinfra-agent-plugins/vercel-ai-sdk
npm install
npm run build
```

Set your API key (create one at [everyinfra.com/app](https://everyinfra.com/app?ref=d1-vercel-ai-b1)):

```bash
export EVERYINFRA_API_KEY="ei_..."
```

## Quick Start

```typescript
import { generateText, isStepCount } from 'ai';
import { everyinfraTools } from './dist/index.js';

const { text } = await generateText({
  model: 'openai/gpt-5-mini',
  prompt: 'Search the web for EveryInfra API pricing and summarize the key tiers.',
  tools: everyinfraTools(),
  stopWhen: isStepCount(5),
});

console.log(text);
```

## Individual Tools

```typescript
import { generateText, isStepCount } from 'ai';
import {
  everyinfraSearch,
  everyinfraWebReader,
  everyinfraData,
  everyinfraVideoTranscript,
  everyinfraCatalog,
} from './dist/index.js';

const { text } = await generateText({
  model: 'anthropic/claude-sonnet-4-5',
  prompt: 'Extract the YouTube transcript from https://www.youtube.com/watch?v=k8MffCphXJY and list the 3 main points.',
  tools: {
    transcript: everyinfraVideoTranscript(),
    webReader: everyinfraWebReader(),
    platformData: everyinfraData(),
    webSearch: everyinfraSearch(),
    catalog: everyinfraCatalog(),
  },
  stopWhen: isStepCount(4),
});
```

## Links

- **Get an API Key**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-vercel-ai-b1)
- **Full API Documentation (156 Platforms / 1,820 APIs)**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-vercel-ai-b1)
- **Transparent USD Pricing**: [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-vercel-ai-b1)
- **Remote MCP Server**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-vercel-ai-b1)
