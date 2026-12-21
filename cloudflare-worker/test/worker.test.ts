import test from "node:test";
import assert from "node:assert/strict";
import { handleRequest } from "../src/worker.ts";

test("GET /health responds without auth", async () => {
  const res = await handleRequest(new Request("https://edge.example.com/health"), {});
  assert.equal(res.status, 200);
  const body = (await res.json()) as { ok: boolean; service: string };
  assert.equal(body.ok, true);
  assert.equal(body.service, "everyinfra-cloudflare-worker");
});

test("enforces optional EDGE_CLIENT_TOKEN", async () => {
  const res = await handleRequest(new Request("https://edge.example.com/search?q=ai"), {
    EVERYINFRA_API_KEY: "ei_test",
    EDGE_CLIENT_TOKEN: "secret_tok",
  });
  assert.equal(res.status, 401);
});

test("GET /search?format=cse adapts response to Google CSE {kind, items}", async () => {
  const seenHeaders: Record<string, string>[] = [];
  const res = await handleRequest(
    new Request("https://edge.example.com/search?q=cloudflare+workers&num=3&format=cse"),
    { EVERYINFRA_API_KEY: "ei_test_cf" },
    {
      fetchImpl: async (_url, init) => {
        seenHeaders.push((init?.headers ?? {}) as Record<string, string>);
        return new Response(
          JSON.stringify({
            data: { results: [{ title: "Workers Docs", url: "https://developers.cloudflare.com", snippet: "Edge runtime" }] },
          }),
          { status: 200 },
        );
      },
    },
  );
  assert.equal(res.status, 200);
  assert.equal(seenHeaders[0].Authorization, "Bearer ei_test_cf");
  assert.ok(seenHeaders[0]["Idempotency-Key"].startsWith("cfw-"));
  const data = (await res.json()) as { kind: string; items: Array<{ title: string; link: string; snippet: string }> };
  assert.equal(data.kind, "customsearch#search");
  assert.equal(data.items[0].link, "https://developers.cloudflare.com");
});

test("GET /x routes keyword vs @username for TwitterAPI.io 410 drop-in", async () => {
  const payloads: Array<Record<string, unknown>> = [];
  const opts = {
    fetchImpl: async (_url: string | URL | Request, init?: RequestInit) => {
      payloads.push(JSON.parse(String(init?.body ?? "{}")));
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    },
  };
  await handleRequest(new Request("https://edge.example.com/x?keyword=mcp"), { EVERYINFRA_API_KEY: "ei_test" }, opts);
  await handleRequest(new Request("https://edge.example.com/x?username=@cloudflare"), { EVERYINFRA_API_KEY: "ei_test" }, opts);
  assert.deepEqual(payloads[0], { platform: "twitter", action: "search", params: { keyword: "mcp" } });
  assert.deepEqual(payloads[1], { platform: "twitter", action: "user_posts", params: { username: "cloudflare" } });
});

test("POST /read crawl maps url to target and retries 503 + polls async job_id", async () => {
  let calls = 0;
  let firstBody: Record<string, unknown> = {};
  const res = await handleRequest(
    new Request("https://edge.example.com/read", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: "https://example.com", mode: "crawl" }),
    }),
    { EVERYINFRA_API_KEY: "ei_test" },
    {
      retryDelaysMs: [5],
      pollIntervalMs: 5,
      pollTimeoutMs: 500,
      fetchImpl: async (_url, init) => {
        calls += 1;
        if (calls === 1) {
          firstBody = JSON.parse(String(init?.body ?? "{}"));
          return new Response("busy", { status: 503 });
        }
        if (calls === 2) return new Response(JSON.stringify({ status: "queued", job_id: "job_cf_1" }), { status: 202 });
        return new Response(JSON.stringify({ status: "completed", pages: 2 }), { status: 200 });
      },
    },
  );
  assert.equal(calls, 3);
  assert.deepEqual(firstBody, { tool: "crawl", params: { target: "https://example.com" } });
  assert.deepEqual(await res.json(), { status: "completed", pages: 2 });
});

test("GET /transcript rejects unsupported platform with HTTP 400", async () => {
  const res = await handleRequest(
    new Request("https://edge.example.com/transcript?platform=vimeo&url=https://vimeo.com/1"),
    { EVERYINFRA_API_KEY: "ei_test" },
  );
  assert.equal(res.status, 400);
  const body = (await res.json()) as { error: string };
  assert.match(body.error, /Unsupported transcript platform/);
});
