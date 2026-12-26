/**
 * EveryInfra Hosted Remote MCP helper for Vercel AI SDK (`generateText` / `streamText`).
 *
 * Connects to https://api.everyinfra.com/mcp (Streamable HTTP, 10 unified tools, ~3.5K est. tokens)
 * covering 176 public web data platforms (1,818 structured APIs across 11 categories)
 * plus 17 standalone AI web search / read / map / crawl tools.
 *
 * Docs: https://everyinfra.com/en/docs?ref=d1-vercel-mcp-b1
 * Auth onboarding: https://everyinfra.com/auth.md
 * Compact live catalog (no key): https://api.everyinfra.com/api/v1/social/catalog?compact=1
 */

export const EVERYINFRA_MCP_URL = "https://api.everyinfra.com/mcp";
export const EVERYINFRA_AUTH_GUIDE = "https://everyinfra.com/auth.md";
export const EVERYINFRA_COMPACT_CATALOG = "https://api.everyinfra.com/api/v1/social/catalog?compact=1";

export const REDDIT_VERIFIED_ACTIONS = Object.freeze([
  "search",
  "subreddit_posts",
  "post_detail",
  "comments",
  "user_posts",
]);

export function resolveApiKey(apiKey) {
  const key = String(apiKey ?? process.env.EVERYINFRA_API_KEY ?? "").trim();
  if (!key) {
    throw new Error(
      `Missing EVERYINFRA_API_KEY. Set EVERYINFRA_API_KEY in your environment. ` +
        `Agent onboarding: ${EVERYINFRA_AUTH_GUIDE} | Free compact catalog: ${EVERYINFRA_COMPACT_CATALOG}`
    );
  }
  return key;
}

export function createEveryInfraMcpConfig({ apiKey, url = EVERYINFRA_MCP_URL } = {}) {
  const token = resolveApiKey(apiKey);
  return {
    transport: {
      type: "http",
      url,
      headers: {
        Authorization: `Bearer ${token}`,
      },
    },
  };
}

export async function connectEveryInfraMcp({ createMCPClient, apiKey, url = EVERYINFRA_MCP_URL } = {}) {
  if (typeof createMCPClient !== "function") {
    throw new TypeError("createMCPClient function is required (pass experimental_createMCPClient from 'ai').");
  }
  const config = createEveryInfraMcpConfig({ apiKey, url });
  return createMCPClient(config);
}

export async function runEveryInfraGenerate({
  generateText,
  createMCPClient,
  model,
  prompt,
  apiKey,
  url = EVERYINFRA_MCP_URL,
  maxSteps = 5,
}) {
  if (typeof generateText !== "function") {
    throw new TypeError("generateText function is required.");
  }
  const mcpClient = await connectEveryInfraMcp({ createMCPClient, apiKey, url });
  try {
    const tools = await mcpClient.tools();
    return await generateText({
      model,
      tools,
      maxSteps,
      prompt,
    });
  } finally {
    if (typeof mcpClient?.close === "function") {
      await mcpClient.close();
    }
  }
}

export async function runEveryInfraStream({
  streamText,
  createMCPClient,
  model,
  prompt,
  apiKey,
  url = EVERYINFRA_MCP_URL,
  maxSteps = 5,
  onFinish,
}) {
  if (typeof streamText !== "function") {
    throw new TypeError("streamText function is required.");
  }
  const mcpClient = await connectEveryInfraMcp({ createMCPClient, apiKey, url });
  const tools = await mcpClient.tools();
  return streamText({
    model,
    tools,
    maxSteps,
    prompt,
    onFinish: async (event) => {
      try {
        if (typeof onFinish === "function") {
          await onFinish(event);
        }
      } finally {
        if (typeof mcpClient?.close === "function") {
          await mcpClient.close();
        }
      }
    },
  });
}

export function createRedditMigrationRequest({ action, params = {} } = {}) {
  if (!REDDIT_VERIFIED_ACTIONS.includes(action)) {
    throw new RangeError(
      `Unsupported Reddit migration action "${action}". Allowed: ${REDDIT_VERIFIED_ACTIONS.join(", ")}.`
    );
  }
  return {
    platform: "reddit",
    action,
    params,
  };
}

export function buildReddit2027MigrationPrompt({
  subreddit = "LocalLLaMA",
  keyword = "vercel ai sdk mcp",
  limit = 15,
} = {}) {
  return (
    `Use EveryInfra MCP tools (everyinfra_call_api with platform="reddit") to fetch up to ${limit} ` +
    `recent discussions in r/${subreddit} matching "${keyword}" via reddit/search and reddit/comments, ` +
    `then summarize top developer pain points and feature requests with direct post URLs.`
  );
}
