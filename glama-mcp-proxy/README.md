# `@everyinfra/mcp-stdio-bridge` — Containerized stdio Bridge for EveryInfra Remote MCP

Zero-dependency Node.js 22 **stdio-to-Streamable-HTTP** bridge connecting local stdio MCP hosts and **Glama container inspection / TDQS** directly to **EveryInfra Remote MCP** (`https://api.everyinfra.com/mcp`) — **138 platforms / 1,142 structured APIs**, **17 live search tools**, and **9-platform vertical video transcripts** from **$0.56 / 1K calls** (per-key USD spend caps & RPM limits).

- Keyless `initialize` and `tools/list` work without an API key so MCP inspectors can read all 10 live tool definitions.
- Set `EVERYINFRA_API_KEY` to execute `tools/call` against production.
- Official MCP Server: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-glama-mcp-b1)
- Official Docs: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-glama-mcp-b1)
- Get API Key: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-glama-mcp-b1)

## Run via Docker / Glama

```bash
docker build -t everyinfra-mcp-bridge ./glama-mcp-proxy
docker run -i --rm -e EVERYINFRA_API_KEY="$EVERYINFRA_API_KEY" everyinfra-mcp-bridge
```

## Local Verification

```bash
node --test test/bridge.test.mjs
```
