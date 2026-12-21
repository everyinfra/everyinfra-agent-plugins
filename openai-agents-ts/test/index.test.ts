import test from "node:test";
import assert from "node:assert/strict";
import {
  EVERYINFRA_OPENAI_RESPONSES_TOOLS,
  EVERYINFRA_OPENAI_CHAT_TOOLS,
  EveryInfraOpenAIClient,
  executeOpenAIResponseCall,
  executeOpenAIChatToolCall,
} from "../src/index.ts";

test("exports 5 trigger-first OpenAI Responses & Chat tool definitions", () => {
  assert.equal(EVERYINFRA_OPENAI_RESPONSES_TOOLS.length, 5);
  assert.equal(EVERYINFRA_OPENAI_CHAT_TOOLS.length, 5);
  for (const t of EVERYINFRA_OPENAI_RESPONSES_TOOLS) {
    assert.equal(t.type, "function");
    assert.ok(t.description.startsWith("Use when "), `Expected trigger-first description for ${t.name}`);
  }
});

test("everyinfra_web_search sends Bearer auth and Idempotency-Key via Responses API", async () => {
  const seen: Array<{ url: string; headers: Record<string, string>; body: Record<string, unknown> }> = [];
  const client = new EveryInfraOpenAIClient({
    apiKey: "ei_test_oai",
    fetchImpl: async (input, init) => {
      seen.push({
        url: String(input),
        headers: (init?.headers ?? {}) as Record<string, string>,
        body: JSON.parse(String(init?.body ?? "{}")),
      });
      return new Response(JSON.stringify({ ok: true, results: [{ title: "EveryInfra" }] }), { status: 200 });
    },
  });

  const out = await executeOpenAIResponseCall(
    {
      call_id: "call_web_1",
      name: "everyinfra_web_search",
      arguments: JSON.stringify({ query: "Google Custom Search replacement", num: 5 }),
    },
    client,
  );
  assert.equal(out.type, "function_call_output");
  assert.equal(out.call_id, "call_web_1");
  assert.equal(seen[0].headers.Authorization, "Bearer ei_test_oai");
  assert.ok(seen[0].headers["Idempotency-Key"].startsWith("oaits-"));
  assert.deepEqual(seen[0].body, { tool: "web", params: { q: "Google Custom Search replacement", num: 5 } });
});

test("everyinfra_x_search routes keyword vs @username cleanly", async () => {
  const bodies: Array<Record<string, unknown>> = [];
  const client = new EveryInfraOpenAIClient({
    apiKey: "ei_test_oai",
    fetchImpl: async (_input, init) => {
      bodies.push(JSON.parse(String(init?.body ?? "{}")));
      return new Response(JSON.stringify({ ok: true, items: [] }), { status: 200 });
    },
  });

  await executeOpenAIResponseCall(
    { call_id: "c1", name: "everyinfra_x_search", arguments: JSON.stringify({ keyword: "openai agents" }) },
    client,
  );
  await executeOpenAIChatToolCall(
    { id: "c2", function: { name: "everyinfra_x_search", arguments: JSON.stringify({ username: "@openai" }) } },
    client,
  );
  assert.deepEqual(bodies[0], { platform: "twitter", action: "search", params: { keyword: "openai agents" } });
  assert.deepEqual(bodies[1], { platform: "twitter", action: "user_posts", params: { username: "openai" } });
});

test("everyinfra_web_reader crawl maps url to target", async () => {
  let body: Record<string, unknown> = {};
  const client = new EveryInfraOpenAIClient({
    apiKey: "ei_test_oai",
    fetchImpl: async (_input, init) => {
      body = JSON.parse(String(init?.body ?? "{}"));
      return new Response(JSON.stringify({ ok: true, pages: 4 }), { status: 200 });
    },
  });

  const msg = await executeOpenAIChatToolCall(
    { id: "c3", function: { name: "everyinfra_web_reader", arguments: JSON.stringify({ url: "https://example.com", mode: "crawl" }) } },
    client,
  );
  assert.equal(msg.role, "tool");
  assert.equal(msg.tool_call_id, "c3");
  assert.deepEqual(body, { tool: "crawl", params: { target: "https://example.com" } });
});

test("retries 503 and polls async job_id to completion", async () => {
  let calls = 0;
  const client = new EveryInfraOpenAIClient({
    apiKey: "ei_test_oai",
    retryDelaysMs: [5],
    pollIntervalMs: 5,
    pollTimeoutMs: 500,
    fetchImpl: async () => {
      calls += 1;
      if (calls === 1) return new Response("busy", { status: 503 });
      if (calls === 2) return new Response(JSON.stringify({ status: "queued", job_id: "job_oai_99" }), { status: 202 });
      return new Response(JSON.stringify({ status: "completed", data: { rows: 7 } }), { status: 200 });
    },
  });

  const out = await executeOpenAIResponseCall(
    { call_id: "c4", name: "everyinfra_social_data", arguments: JSON.stringify({ platform: "tiktok", action: "search", keyword: "ai" }) },
    client,
  );
  assert.equal(calls, 3);
  assert.deepEqual(JSON.parse(out.output), { status: "completed", data: { rows: 7 } });
});

test("returns structured JSON error for unsupported video transcript platform", async () => {
  const client = new EveryInfraOpenAIClient({ apiKey: "ei_test_oai" });
  const out = await executeOpenAIResponseCall(
    { call_id: "c5", name: "everyinfra_video_transcript", arguments: JSON.stringify({ platform: "vimeo", url: "https://vimeo.com/1" }) },
    client,
  );
  const parsed = JSON.parse(out.output) as { error?: string };
  assert.match(parsed.error ?? "", /Unsupported transcript platform/);
});
