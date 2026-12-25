import { fileURLToPath } from "node:url";

export const DEFAULT_MCP_URL = "https://api.everyinfra.com/mcp";
export const AUTH_GUIDE_URL = "https://everyinfra.com/auth.md";
export const PREPAID_URL = "https://everyinfra.com/en/prepaid?ref=d1-claude-sdk-b1";
export const COMPACT_CATALOG_URL = "https://api.everyinfra.com/api/v1/social/catalog?compact=1";

export function createEveryInfraMcpServerConfig({
  apiKey = process.env.EVERYINFRA_API_KEY,
  mcpUrl = process.env.EVERYINFRA_MCP_URL || DEFAULT_MCP_URL,
} = {}) {
  const cleanKey = (apiKey || "").trim();
  if (!cleanKey) {
    throw new Error(
      `Missing EVERYINFRA_API_KEY. Get an instant key at ${PREPAID_URL}, read ${AUTH_GUIDE_URL}, or inspect ${COMPACT_CATALOG_URL}.`
    );
  }
  return {
    type: "http",
    url: mcpUrl.trim(),
    headers: {
      Authorization: `Bearer ${cleanKey}`,
    },
  };
}

export async function runEveryInfraClaudeAgent({
  prompt,
  apiKey = process.env.EVERYINFRA_API_KEY,
  mcpUrl = process.env.EVERYINFRA_MCP_URL || DEFAULT_MCP_URL,
  maxTurns = 8,
  queryImpl,
} = {}) {
  let runQuery = queryImpl;
  if (!runQuery) {
    const sdk = await import("@anthropic-ai/claude-agent-sdk");
    runQuery = sdk.query;
  }
  const options = {
    mcpServers: {
      everyinfra: createEveryInfraMcpServerConfig({ apiKey, mcpUrl }),
    },
    allowedTools: ["mcp__everyinfra__*"],
    maxTurns,
  };
  const results = [];
  for await (const message of runQuery({ prompt, options })) {
    results.push(message);
  }
  return results;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const prompt =
    process.argv.slice(2).join(" ").trim() ||
    "Use EveryInfra MCP to read https://everyinfra.com/en/docs and summarize live MCP endpoints.";
  const messages = await runEveryInfraClaudeAgent({ prompt });
  for (const msg of messages) {
    if (msg && typeof msg === "object" && "result" in msg) {
      console.log(msg.result);
    }
  }
}
