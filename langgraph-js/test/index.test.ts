import test from "node:test";
import assert from "node:assert/strict";
import { createEveryInfraLangGraphTools, createEveryInfraToolNode } from "../src/index.ts";

test("creates 5 trigger-first LangGraph/LangChain.js compatible tools", () => {
  const tools = createEveryInfraLangGraphTools({ apiKey: "ei_test_lg" });
  assert.equal(tools.length, 5);
  for (const t of tools) {
    assert.ok(t.description.startsWith("Use when "), `Expected trigger-first description for ${t.name}`);
    assert.equal(t.schema.type, "object");
    assert.equal(typeof t.invoke, "function");
    assert.equal(typeof t.call, "function");
  }
});

test("everyinfra_web_search sends Bearer auth and Idempotency-Key", async () => {
  const seen: Array<{ headers: Record<string, string>; body: Record<string, unknown> }> = [];
  const tools = createEveryInfraLangGraphTools({
    apiKey: "ei_test_lg",
    fetchImpl: async (_input, init) => {
      seen.push({
        headers: (init?.headers ?? {}) as Record<string, string>,
        body: JSON.parse(String(init?.body ?? "{}")),
      });
      return new Response(JSON.stringify({ ok: true, results: [{ title: "LangGraph" }] }), { status: 200 });
    },
  });

  const webSearch = tools.find((t) => t.name === "everyinfra_web_search")!;
  const raw = await webSearch.invoke({ query: "LangGraph TypeScript tools", num: 5 });
  assert.deepEqual(JSON.parse(raw), { ok: true, results: [{ title: "LangGraph" }] });
  assert.equal(seen[0].headers.Authorization, "Bearer ei_test_lg");
  assert.ok(seen[0].headers["Idempotency-Key"].startsWith("lgjs-"));
  assert.deepEqual(seen[0].body, { tool: "web", params: { q: "LangGraph TypeScript tools", num: 5 } });
});

test("everyinfra_x_search routes keyword vs @username", async () => {
  const bodies: Array<Record<string, unknown>> = [];
  const tools = createEveryInfraLangGraphTools({
    apiKey: "ei_test_lg",
    fetchImpl: async (_input, init) => {
      bodies.push(JSON.parse(String(init?.body ?? "{}")));
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    },
  });

  const xTool = tools.find((t) => t.name === "everyinfra_x_search")!;
  await xTool.invoke({ keyword: "langgraphjs" });
  await xTool.call({ username: "@langchainai" });
  assert.deepEqual(bodies[0], { platform: "twitter", action: "search", params: { keyword: "langgraphjs" } });
  assert.deepEqual(bodies[1], { platform: "twitter", action: "user_posts", params: { username: "langchainai" } });
});

test("everyinfra_web_reader crawl maps url to target", async () => {
  let body: Record<string, unknown> = {};
  const tools = createEveryInfraLangGraphTools({
    apiKey: "ei_test_lg",
    fetchImpl: async (_input, init) => {
      body = JSON.parse(String(init?.body ?? "{}"));
      return new Response(JSON.stringify({ ok: true, pages: 3 }), { status: 200 });
    },
  });

  const reader = tools.find((t) => t.name === "everyinfra_web_reader")!;
  await reader.invoke({ url: "https://example.com/docs", mode: "crawl" });
  assert.deepEqual(body, { tool: "crawl", params: { target: "https://example.com/docs" } });
});

test("tool node retries 503 and polls async job_id", async () => {
  let calls = 0;
  const node = createEveryInfraToolNode({
    apiKey: "ei_test_lg",
    retryDelaysMs: [5],
    pollIntervalMs: 5,
    pollTimeoutMs: 500,
    fetchImpl: async () => {
      calls += 1;
      if (calls === 1) return new Response("unavailable", { status: 503 });
      if (calls === 2) return new Response(JSON.stringify({ status: "running", job_id: "job_lg_7" }), { status: 202 });
      return new Response(JSON.stringify({ status: "completed", data: { count: 12 } }), { status: 200 });
    },
  });

  const res = await node({
    messages: [
      {
        tool_calls: [
          {
            id: "tc_1",
            name: "everyinfra_social_data",
            args: { platform: "xiaohongshu", action: "search", keyword: "skincare" },
          },
        ],
      },
    ],
  });
  assert.equal(calls, 3);
  assert.equal(res.messages.length, 1);
  assert.equal(res.messages[0].status, "success");
  assert.deepEqual(JSON.parse(res.messages[0].content), { status: "completed", data: { count: 12 } });
});

test("tool node returns error ToolMessage on unsupported transcript platform", async () => {
  const node = createEveryInfraToolNode({ apiKey: "ei_test_lg" });
  const res = await node({
    messages: [
      {
        tool_calls: [
          {
            id: "tc_err",
            name: "everyinfra_video_transcript",
            args: { platform: "dailymotion", url: "https://dailymotion.com/video/x1" },
          },
        ],
      },
    ],
  });
  assert.equal(res.messages[0].status, "error");
  assert.match(res.messages[0].content, /Unsupported transcript platform/);
});
