import test from "node:test";
import assert from "node:assert/strict";
import {
  EVERYINFRA_ANTHROPIC_TOOLS,
  EveryInfraAnthropicClient,
  executeEveryInfraToolCall,
} from "../src/index.ts";

test("exports 5 trigger-first Anthropic tool definitions", () => {
  assert.equal(EVERYINFRA_ANTHROPIC_TOOLS.length, 5);
  for (const tool of EVERYINFRA_ANTHROPIC_TOOLS) {
    assert.ok(tool.description.startsWith("Use when Claude"), tool.name);
    assert.equal(tool.input_schema.type, "object");
  }
});

test("everyinfra_web_search sends Bearer auth and Idempotency-Key", async () => {
  let seenUrl = "";
  let seenAuth = "";
  let seenIdem = "";
  let seenBody: Record<string, unknown> = {};

  const client = new EveryInfraAnthropicClient({
    apiKey: "ei_test_claude",
    fetchImpl: (async (url: string | URL, init?: RequestInit) => {
      seenUrl = String(url);
      const h = init?.headers as Record<string, string>;
      seenAuth = h.Authorization;
      seenIdem = h["Idempotency-Key"];
      seenBody = JSON.parse(String(init?.body));
      return new Response(JSON.stringify({ ok: true, results: [{ title: "EveryInfra" }] }), { status: 200 });
    }) as typeof fetch,
  });

  const out = await executeEveryInfraToolCall(
    { type: "tool_use", id: "toolu_01", name: "everyinfra_web_search", input: { query: "claude tool use", num: 5 } },
    client,
  );
  assert.equal(out.type, "tool_result");
  assert.equal(out.tool_use_id, "toolu_01");
  assert.equal(out.is_error, undefined);
  assert.equal(seenUrl, "https://api.everyinfra.com/api/v1/search");
  assert.equal(seenAuth, "Bearer ei_test_claude");
  assert.ok(seenIdem.startsWith("claudets-"));
  assert.deepEqual(seenBody, { tool: "web", params: { q: "claude tool use", num: 5 } });
});

test("everyinfra_x_search routes keyword vs @username", async () => {
  const bodies: Record<string, unknown>[] = [];
  const client = new EveryInfraAnthropicClient({
    apiKey: "ei_test_claude",
    fetchImpl: (async (_u: string | URL, init?: RequestInit) => {
      bodies.push(JSON.parse(String(init?.body)));
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    }) as typeof fetch,
  });

  await executeEveryInfraToolCall({ type: "tool_use", id: "t1", name: "everyinfra_x_search", input: { keyword: "twitterapi 410" } }, client);
  await executeEveryInfraToolCall({ type: "tool_use", id: "t2", name: "everyinfra_x_search", input: { username: "@AnthropicAI" } }, client);
  assert.deepEqual(bodies[0], { platform: "twitter", action: "search", params: { keyword: "twitterapi 410" } });
  assert.deepEqual(bodies[1], { platform: "twitter", action: "user_posts", params: { username: "AnthropicAI" } });
});

test("everyinfra_web_reader crawl maps to target", async () => {
  let body: Record<string, unknown> = {};
  const client = new EveryInfraAnthropicClient({
    apiKey: "ei_test_claude",
    fetchImpl: (async (_u: string | URL, init?: RequestInit) => {
      body = JSON.parse(String(init?.body));
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    }) as typeof fetch,
  });

  await executeEveryInfraToolCall({ type: "tool_use", id: "t3", name: "everyinfra_web_reader", input: { url: "https://example.com", mode: "crawl" } }, client);
  assert.deepEqual(body, { tool: "crawl", params: { target: "https://example.com" } });
});

test("retries 503 and polls async job_id", async () => {
  const calls: string[] = [];
  const client = new EveryInfraAnthropicClient({
    apiKey: "ei_test_claude",
    retryDelaysMs: [10, 10],
    pollIntervalMs: 10,
    fetchImpl: (async (url: string | URL) => {
      calls.push(String(url));
      if (calls.length === 1) return new Response("busy", { status: 503 });
      if (calls.length === 2) return new Response(JSON.stringify({ status: "running", job_id: "job_cl_9" }), { status: 202 });
      return new Response(JSON.stringify({ status: "completed", data: { count: 3 } }), { status: 200 });
    }) as typeof fetch,
  });

  const out = await executeEveryInfraToolCall(
    { type: "tool_use", id: "t4", name: "everyinfra_social_data", input: { platform: "xiaohongshu", action: "search", keyword: "coffee" } },
    client,
  );
  assert.equal(out.is_error, undefined);
  assert.equal(JSON.parse(out.content).status, "completed");
  assert.equal(calls[2], "https://api.everyinfra.com/api/v1/jobs/job_cl_9");
});

test("returns is_error tool_result on unsupported video platform", async () => {
  const client = new EveryInfraAnthropicClient({
    apiKey: "ei_test_claude",
    fetchImpl: (async () => new Response("{}", { status: 200 })) as typeof fetch,
  });
  const out = await executeEveryInfraToolCall(
    { type: "tool_use", id: "t5", name: "everyinfra_video_transcript", input: { platform: "vimeo", url: "https://vimeo.com/1" } },
    client,
  );
  assert.equal(out.is_error, true);
  assert.match(out.content, /Unsupported transcript platform/);
});
