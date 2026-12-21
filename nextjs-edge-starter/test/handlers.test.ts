import test from "node:test";
import assert from "node:assert/strict";
import {
  createSearchRoute,
  createXRoute,
  createWebReaderRoute,
  createTranscriptRoute,
} from "../src/handlers.ts";

test("createSearchRoute requires q and adapts format=cse", async () => {
  const seenHeaders: Record<string, string>[] = [];
  const GET = createSearchRoute({
    apiKey: "ei_test_next",
    fetchImpl: async (_url, init) => {
      seenHeaders.push((init?.headers ?? {}) as Record<string, string>);
      return new Response(
        JSON.stringify({ data: { results: [{ title: "Next.js", url: "https://nextjs.org", snippet: "React framework" }] } }),
        { status: 200 },
      );
    },
  });

  const bad = await GET(new Request("https://app.example.com/api/everyinfra/search"));
  assert.equal(bad.status, 400);

  const ok = await GET(new Request("https://app.example.com/api/everyinfra/search?q=nextjs&format=cse"));
  assert.equal(ok.status, 200);
  assert.equal(seenHeaders[0].Authorization, "Bearer ei_test_next");
  assert.ok(seenHeaders[0]["Idempotency-Key"].startsWith("nxt-"));
  const data = (await ok.json()) as { kind: string; items: Array<{ link: string }> };
  assert.equal(data.kind, "customsearch#search");
  assert.equal(data.items[0].link, "https://nextjs.org");
});

test("createXRoute routes keyword vs @username", async () => {
  const payloads: Array<Record<string, unknown>> = [];
  const GET = createXRoute({
    apiKey: "ei_test_next",
    fetchImpl: async (_url, init) => {
      payloads.push(JSON.parse(String(init?.body ?? "{}")));
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    },
  });

  await GET(new Request("https://app.example.com/api/everyinfra/x?keyword=vercel"));
  await GET(new Request("https://app.example.com/api/everyinfra/x?username=@nextjs"));
  assert.deepEqual(payloads[0], { platform: "twitter", action: "search", params: { keyword: "vercel" } });
  assert.deepEqual(payloads[1], { platform: "twitter", action: "user_posts", params: { username: "nextjs" } });
});

test("createWebReaderRoute crawl maps url to target", async () => {
  let body: Record<string, unknown> = {};
  const POST = createWebReaderRoute({
    apiKey: "ei_test_next",
    fetchImpl: async (_url, init) => {
      body = JSON.parse(String(init?.body ?? "{}"));
      return new Response(JSON.stringify({ ok: true, pages: 5 }), { status: 200 });
    },
  });

  const res = await POST(
    new Request("https://app.example.com/api/everyinfra/read", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: "https://example.com/docs", mode: "crawl" }),
    }),
  );
  assert.equal(res.status, 200);
  assert.deepEqual(body, { tool: "crawl", params: { target: "https://example.com/docs" } });
});

test("retries 503 and polls async job_id", async () => {
  let calls = 0;
  const GET = createSearchRoute({
    apiKey: "ei_test_next",
    retryDelaysMs: [5],
    pollIntervalMs: 5,
    pollTimeoutMs: 500,
    fetchImpl: async () => {
      calls += 1;
      if (calls === 1) return new Response("busy", { status: 503 });
      if (calls === 2) return new Response(JSON.stringify({ status: "queued", job_id: "job_nxt_1" }), { status: 202 });
      return new Response(JSON.stringify({ status: "completed", count: 3 }), { status: 200 });
    },
  });

  const res = await GET(new Request("https://app.example.com/api/everyinfra/search?q=ai"));
  assert.equal(calls, 3);
  assert.deepEqual(await res.json(), { status: "completed", count: 3 });
});

test("createTranscriptRoute validates supported 9 platforms", async () => {
  let body: Record<string, unknown> = {};
  const GET = createTranscriptRoute({
    apiKey: "ei_test_next",
    fetchImpl: async (_url, init) => {
      body = JSON.parse(String(init?.body ?? "{}"));
      return new Response(JSON.stringify({ ok: true, text: "hello" }), { status: 200 });
    },
  });

  const bad = await GET(new Request("https://app.example.com/api/everyinfra/transcript?platform=vimeo&url=https://vimeo.com/1"));
  assert.equal(bad.status, 400);

  const ok = await GET(new Request("https://app.example.com/api/everyinfra/transcript?platform=bilibili&url=https://bilibili.com/video/BV1"));
  assert.equal(ok.status, 200);
  assert.deepEqual(body, { platform: "bilibili", action: "subtitles", params: { url: "https://bilibili.com/video/BV1" } });
});

test("returns HTTP 502 when API key is missing", async () => {
  const GET = createXRoute({ apiKey: "" });
  const prev = process.env.EVERYINFRA_API_KEY;
  delete process.env.EVERYINFRA_API_KEY;
  try {
    const res = await GET(new Request("https://app.example.com/api/everyinfra/x?keyword=test"));
    assert.equal(res.status, 502);
    const body = (await res.json()) as { error: string };
    assert.match(body.error, /Missing EVERYINFRA_API_KEY/);
  } finally {
    if (prev !== undefined) process.env.EVERYINFRA_API_KEY = prev;
  }
});
