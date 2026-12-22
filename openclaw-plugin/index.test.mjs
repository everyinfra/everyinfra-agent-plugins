import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import plugin, { EveryInfraOpenClawClient, TRANSCRIPT_ACTIONS, TOOL_NAMES, register } from "./index.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

test("openclaw.plugin.json contracts.tools strictly matches registered tools", () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, "openclaw.plugin.json"), "utf8"));
  assert.equal(manifest.id, plugin.id);
  assert.deepEqual(manifest.contracts.tools, [...TOOL_NAMES]);

  const registered = [];
  register({
    pluginConfig: { apiKey: "ei_test" },
    registerTool(t) {
      registered.push(t);
    },
  });
  assert.deepEqual(
    registered.map((t) => t.name),
    manifest.contracts.tools
  );
  for (const t of registered) {
    assert.ok(t.name && t.label, `Tool ${t.name} must define both name and label`);
    assert.ok(t.description.startsWith("Use when "), `Tool ${t.name} must start with trigger-first 'Use when '`);
  }
});

test("socialData retries 503 reusing the exact same Idempotency-Key", async () => {
  const keys = [];
  let calls = 0;
  const client = new EveryInfraOpenClawClient({
    apiKey: "ei_test",
    retryBaseMs: 5,
    fetchImpl: async (_url, init) => {
      calls++;
      keys.push(init.headers["Idempotency-Key"]);
      if (calls === 1) {
        return new Response(JSON.stringify({ error: "transient" }), { status: 503 });
      }
      return new Response(JSON.stringify({ ok: true, items: [{ id: 1 }] }), { status: 200 });
    },
  });
  const res = await client.socialData({ platform: "xiaohongshu", action: "search", keyword: "camping" });
  assert.equal(calls, 2);
  assert.equal(keys[0], keys[1]);
  assert.ok(keys[0].length > 10);
  assert.equal(res.ok, true);
});

test("socialData automatically polls 202 async job_id to completion", async () => {
  const seen = [];
  const client = new EveryInfraOpenClawClient({
    apiKey: "ei_test",
    pollIntervalMs: 5,
    fetchImpl: async (url) => {
      seen.push(url);
      if (seen.length === 1) {
        return new Response(JSON.stringify({ job_id: "job_99" }), { status: 202 });
      }
      if (seen.length === 2) {
        return new Response(JSON.stringify({ job_id: "job_99", status: "running" }), { status: 200 });
      }
      return new Response(JSON.stringify({ job_id: "job_99", status: "completed", result: { count: 3 } }), { status: 200 });
    },
  });
  const res = await client.socialData({ platform: "chatgpt", action: "answer", query: "best data api" });
  assert.equal(res.status, "completed");
  assert.equal(res.result.count, 3);
  assert.ok(seen[1].endsWith("/api/v1/jobs/job_99"));
});

test("videoTranscript maps all 9 platforms vertically and rejects unknown platform", async () => {
  assert.equal(Object.keys(TRANSCRIPT_ACTIONS).length, 9);
  const paths = [];
  const client = new EveryInfraOpenClawClient({
    apiKey: "ei_test",
    fetchImpl: async (url) => {
      paths.push(new URL(url).pathname);
      return new Response(JSON.stringify({ transcript: "hello" }), { status: 200 });
    },
  });
  await client.videoTranscript({ platform: "bilibili", url: "https://www.bilibili.com/video/BV1xx" });
  await client.videoTranscript({ platform: "twitter", url: "https://x.com/user/status/123" });
  assert.deepEqual(paths, ["/api/v1/data/bilibili/subtitles", "/api/v1/data/twitter/video_transcript"]);
  await assert.rejects(() => client.videoTranscript({ platform: "unknown", url: "https://example.com" }), /Unsupported transcript platform/);
});

test("webSearch, webReader, and xSearch send flat payloads to exact endpoints", async () => {
  const calls = [];
  const client = new EveryInfraOpenClawClient({
    apiKey: "ei_test",
    fetchImpl: async (url, init) => {
      calls.push({ path: new URL(url).pathname, body: JSON.parse(init.body) });
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    },
  });
  await client.webSearch({ query: "everyinfra", tool: "news", num: 5, country: "US" });
  await client.webReader({ url: "https://everyinfra.com/en/docs" });
  await client.xSearch({ query: "ai agents", limit: 15 });
  assert.deepEqual(calls, [
    { path: "/api/v1/search/news", body: { q: "everyinfra", num: 5, country: "US" } },
    { path: "/api/v1/search/read", body: { url: "https://everyinfra.com/en/docs", format: "markdown" } },
    { path: "/api/v1/data/twitter/search", body: { query: "ai agents", limit: 15 } },
  ]);
});

test("registered execute handlers return OpenClaw text content + structured data", async () => {
  const tools = new Map();
  register({
    pluginConfig: {
      apiKey: "ei_test",
      fetchImpl: async () => new Response(JSON.stringify({ items: ["a"] }), { status: 200 }),
    },
    registerTool(t) {
      tools.set(t.name, t);
    },
  });
  const out = await tools.get("everyinfra_web_search").execute("call_1", { query: "test" });
  assert.equal(out.data.items[0], "a");
  assert.equal(out.content[0].type, "text");
  assert.equal(JSON.parse(out.content[0].text).items[0], "a");
});
