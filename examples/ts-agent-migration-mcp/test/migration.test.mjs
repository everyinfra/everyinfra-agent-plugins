import test from "node:test";
import assert from "node:assert/strict";

import {
  CHINA_DIRECT_BASE_URL,
  EVERYINFRA_MCP_TOOLS_10,
  createEveryInfraMcpClient,
} from "../src/mcp-client.mjs";
import {
  buildOpenAiAgentTools,
  buildSerpApiPayload,
  buildTwitter410Payload,
  buildVercelAiTools,
  buildXiaohongshuPayload,
  migrateSerpApiQuery,
  migrateTwitterApi410,
  xiaohongshuAgentPipeline,
} from "../src/migrations.mjs";

function mockFetch(handler) {
  const calls = [];
  const fn = async (url, init) => {
    const parsed = init?.body ? JSON.parse(init.body) : null;
    calls.push({ url, headers: init?.headers || {}, body: parsed });
    const result = handler(url, parsed, init);
    return {
      ok: true,
      status: 200,
      async json() {
        return result;
      },
      async text() {
        return JSON.stringify(result);
      },
    };
  };
  return { fn, calls };
}

test("EVERYINFRA_MCP_TOOLS_10 matches live 10-tool public roster with zero legacy captcha tools", () => {
  assert.equal(EVERYINFRA_MCP_TOOLS_10.length, 10);
  assert.ok(EVERYINFRA_MCP_TOOLS_10.includes("everyinfra_list_capabilities"));
  assert.ok(EVERYINFRA_MCP_TOOLS_10.includes("everyinfra_call_api"));
  assert.ok(EVERYINFRA_MCP_TOOLS_10.includes("everyinfra_search"));
  assert.equal(EVERYINFRA_MCP_TOOLS_10.filter((t) => /captcha/i.test(t)).length, 0);
});

test("Remote MCP client sends JSON-RPC tools/list and tools/call with China Direct support", async () => {
  const { fn, calls } = mockFetch((_url, body) => {
    if (body.method === "tools/list") {
      return { jsonrpc: "2.0", id: body.id, result: { tools: EVERYINFRA_MCP_TOOLS_10.map((name) => ({ name })) } };
    }
    return { jsonrpc: "2.0", id: body.id, result: { content: [{ type: "text", text: "{\"ok\":true}" }] } };
  });

  const mcp = createEveryInfraMcpClient({
    apiKey: "test-token-placeholder",
    baseUrl: CHINA_DIRECT_BASE_URL,
    fetch: fn,
  });

  const tools = await mcp.listTools();
  assert.equal(tools.length, 10);
  await mcp.callTool("everyinfra_call_api", {
    platform: "xiaohongshu",
    action: "search",
    params: { keyword: "MCP" },
    max_cost_usd: 0.05,
  });
  assert.equal(calls[0].url, "https://api-cn.everyinfra.com/mcp");
  assert.equal(calls[1].body.method, "tools/call");
  assert.equal(calls[1].body.params.arguments.max_cost_usd, 0.05);
});

test("SerpApi migration maps engines cleanly to /api/v1/search", async () => {
  assert.deepEqual(
    buildSerpApiPayload({ q: "agent mcp", engine: "google_scholar", num: 5, gl: "us" }),
    { tool: "scholar", params: { query: "agent mcp", num: 5, gl: "us" } }
  );

  const { fn, calls } = mockFetch(() => ({ ok: true, results: [] }));
  await migrateSerpApiQuery({ q: "structured data api", engine: "google_news", hl: "en" }, {
    apiKey: "test-token-placeholder",
    fetch: fn,
  });
  assert.equal(calls[0].url, "https://api.everyinfra.com/api/v1/search");
  assert.equal(calls[0].body.tool, "news");
  assert.equal(calls[0].body.params.query, "structured data api");
});

test("TwitterAPI.io HTTP 410 migration normalizes camelCase fields and top-level budget guards", async () => {
  const payload = buildTwitter410Payload(
    "/twitter/user/last_tweets",
    { userName: "vercel", limit: 10 },
    { maxCostUsd: 0.02, preferLatencyUnderMs: 4000 }
  );
  assert.equal(payload.platform, "twitter");
  assert.equal(payload.action, "user_tweets");
  assert.equal(payload.params.username, "vercel");
  assert.equal(payload.params.userName, undefined);
  assert.equal(payload.max_cost_usd, 0.02);
  assert.equal(payload.preferLatencyUnderMs, 4000);

  const { fn, calls } = mockFetch(() => ({ ok: true, data: [] }));
  await migrateTwitterApi410("/twitter/tweet/advanced_search", { query: "everyinfra" }, {
    apiKey: "test-token-placeholder",
    fetch: fn,
  });
  assert.equal(calls[0].url, "https://api.everyinfra.com/api/v1/social");
  assert.equal(calls[0].body.action, "search");
});

test("Xiaohongshu pipeline lifts max_cost_usd outside params and attaches Idempotency-Key", async () => {
  const payload = buildXiaohongshuPayload("comments_batch", { note_ids: ["n1"] }, { maxCostUsd: 0.05 });
  assert.equal(payload.platform, "xiaohongshu");
  assert.equal(payload.action, "comments_batch");
  assert.equal(payload.max_cost_usd, 0.05);
  assert.equal(payload.params.max_cost_usd, undefined);

  const { fn, calls } = mockFetch(() => ({ ok: true, notes: [] }));
  await xiaohongshuAgentPipeline("search", { keyword: "出海 SaaS" }, {
    apiKey: "test-token-placeholder",
    fetch: fn,
    maxCostUsd: 0.05,
  });
  assert.ok(calls[0].headers["Idempotency-Key"]);
  assert.equal(calls[0].body.max_cost_usd, 0.05);
});

test("Vercel AI SDK & OpenAI Agents SDK tool bundles execute cleanly", async () => {
  const { fn, calls } = mockFetch(() => ({ ok: true }));
  const opts = { apiKey: "test-token-placeholder", fetch: fn };

  const vercelTools = buildVercelAiTools(opts);
  assert.equal(Object.keys(vercelTools).length, 3);
  await vercelTools.everyinfra_serp_search.execute({ q: "serpapi alternative", engine: "google" });
  assert.equal(calls[0].url, "https://api.everyinfra.com/api/v1/search");

  const openaiTools = buildOpenAiAgentTools(opts);
  assert.equal(openaiTools.length, 3);
  assert.equal(openaiTools[1].type, "function");
  await openaiTools[1].execute({
    route: "/twitter/tweet/replies",
    params: { tweetId: "123456" },
    max_cost_usd: 0.03,
  });
  assert.equal(calls[1].body.action, "tweet_replies");
  assert.equal(calls[1].body.params.tweet_id, "123456");
  assert.equal(calls[1].body.max_cost_usd, 0.03);
});
