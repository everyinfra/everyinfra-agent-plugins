import test from "node:test";
import assert from "node:assert/strict";
import {
  EVERYINFRA_AUTH_GUIDE,
  EVERYINFRA_COMPACT_CATALOG,
  EVERYINFRA_MCP_URL,
  buildReddit2027MigrationPrompt,
  createEveryInfraMcpConfig,
  createRedditMigrationRequest,
  runEveryInfraGenerate,
  runEveryInfraStream,
} from "../src/mcp-client.mjs";

// Hard-block outbound network fetch in offline tests (HUB-1642)
globalThis.fetch = async () => {
  throw new Error("NETWORK_BLOCKED_IN_OFFLINE_TEST");
};

test("missing API key surfaces auth.md and compact catalog flywheel", () => {
  const prev = process.env.EVERYINFRA_API_KEY;
  delete process.env.EVERYINFRA_API_KEY;
  try {
    assert.throws(
      () => createEveryInfraMcpConfig({ apiKey: "" }),
      (err) => err.message.includes(EVERYINFRA_AUTH_GUIDE) && err.message.includes(EVERYINFRA_COMPACT_CATALOG)
    );
  } finally {
    if (prev !== undefined) process.env.EVERYINFRA_API_KEY = prev;
  }
});

test("createEveryInfraMcpConfig targets live Streamable HTTP endpoint with Bearer header", () => {
  const cfg = createEveryInfraMcpConfig({ apiKey: "demo-key-offline-mock" });
  assert.equal(cfg.transport.type, "http");
  assert.equal(cfg.transport.url, EVERYINFRA_MCP_URL);
  assert.equal(cfg.transport.headers.Authorization, "Bearer demo-key-offline-mock");
});

test("runEveryInfraGenerate wires MCP tools into generateText and closes client even on error", async () => {
  let closed = 0;
  let capturedCfg = null;
  let capturedArgs = null;
  const mockTools = { everyinfra_call_api: { description: "Call live data API" }, everyinfra_search: { description: "Web search" } };

  const createMCPClient = async (cfg) => {
    capturedCfg = cfg;
    return {
      tools: async () => mockTools,
      close: async () => { closed += 1; },
    };
  };

  const res = await runEveryInfraGenerate({
    createMCPClient,
    generateText: async (args) => {
      capturedArgs = args;
      return { text: "ok-summary" };
    },
    model: "mock-model",
    prompt: "Fetch Reddit threads",
    apiKey: "demo-key-offline-mock",
  });

  assert.equal(res.text, "ok-summary");
  assert.equal(capturedCfg.transport.url, "https://api.everyinfra.com/mcp");
  assert.deepEqual(Object.keys(capturedArgs.tools), ["everyinfra_call_api", "everyinfra_search"]);
  assert.equal(closed, 1);

  await assert.rejects(
    () =>
      runEveryInfraGenerate({
        createMCPClient,
        generateText: async () => { throw new Error("model-boom"); },
        model: "mock-model",
        prompt: "fail case",
        apiKey: "demo-key-offline-mock",
      }),
    /model-boom/
  );
  assert.equal(closed, 2);
});

test("runEveryInfraStream passes MCP tools to streamText and closes client in onFinish", async () => {
  let closed = 0;
  let userFinishCalled = 0;
  const createMCPClient = async () => ({
    tools: async () => ({ everyinfra_call_api: {} }),
    close: async () => { closed += 1; },
  });

  const stream = await runEveryInfraStream({
    createMCPClient,
    streamText: async (args) => {
      await args.onFinish({ text: "streamed-reddit-report" });
      return { textStream: ["chunk1"] };
    },
    model: "mock-model",
    prompt: buildReddit2027MigrationPrompt({ subreddit: "LocalLLaMA", keyword: "mcp", limit: 10 }),
    apiKey: "demo-key-offline-mock",
    onFinish: async () => { userFinishCalled += 1; },
  });

  assert.deepEqual(stream.textStream, ["chunk1"]);
  assert.equal(userFinishCalled, 1);
  assert.equal(closed, 1);
});

test("Reddit 2027 migration helper enforces verified actions and builds valid payloads", () => {
  const req = createRedditMigrationRequest({ action: "search", params: { keyword: "vercel ai sdk" } });
  assert.deepEqual(req, { platform: "reddit", action: "search", params: { keyword: "vercel ai sdk" } });

  const prompt = buildReddit2027MigrationPrompt({ subreddit: "nextjs", keyword: "reddit api", limit: 12 });
  assert.match(prompt, /r\/nextjs/);
  assert.match(prompt, /reddit\/search/);

  assert.throws(() => createRedditMigrationRequest({ action: "invalid_action" }), RangeError);
});
