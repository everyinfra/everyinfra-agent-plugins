import test from "node:test";
import assert from "node:assert/strict";
import { Readable, Writable } from "node:stream";
import { McpStdioBridge, parseUpstreamPayload, runStdioLoop } from "../server.mjs";

test("parseUpstreamPayload handles JSON and SSE framed responses", () => {
  const jsonRes = parseUpstreamPayload("application/json", JSON.stringify({ jsonrpc: "2.0", id: 1, result: { ok: true } }));
  assert.equal(jsonRes.length, 1);
  assert.equal(jsonRes[0].id, 1);

  const sseBody = 'event: message\ndata: {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"everyinfra_search"}]}}\n\n';
  const sseRes = parseUpstreamPayload("text/event-stream", sseBody);
  assert.equal(sseRes.length, 1);
  assert.equal(sseRes[0].result.tools[0].name, "everyinfra_search");
});

test("forwards keyless initialize & captures mcp-session-id", async () => {
  const seenHeaders = [];
  const bridge = new McpStdioBridge({
    apiKey: "",
    fetchImpl: async (_url, init) => {
      seenHeaders.push(init.headers);
      return new Response(
        JSON.stringify({ jsonrpc: "2.0", id: 1, result: { serverInfo: { name: "everyinfra" } } }),
        { status: 200, headers: { "content-type": "application/json", "mcp-session-id": "sess_abc" } },
      );
    },
  });

  const r1 = await bridge.forward({ jsonrpc: "2.0", id: 1, method: "initialize", params: {} });
  assert.equal(r1[0].result.serverInfo.name, "everyinfra");
  assert.equal(seenHeaders[0].Authorization, undefined);

  await bridge.forward({ jsonrpc: "2.0", id: 2, method: "tools/list", params: {} });
  assert.equal(seenHeaders[1]["mcp-session-id"], "sess_abc");
});

test("attaches Bearer Authorization when EVERYINFRA_API_KEY is set", async () => {
  let authHeader = "";
  const bridge = new McpStdioBridge({
    apiKey: "ei_test_mcp",
    fetchImpl: async (_url, init) => {
      authHeader = init.headers.Authorization;
      return new Response(JSON.stringify({ jsonrpc: "2.0", id: 3, result: { content: [] } }), {
        status: 200,
        headers: { "content-type": "application/json" },
      });
    },
  });

  await bridge.forward({ jsonrpc: "2.0", id: 3, method: "tools/call", params: { name: "everyinfra_search", arguments: {} } });
  assert.equal(authHeader, "Bearer ei_test_mcp");
});

test("returns JSON-RPC error object on remote MCP HTTP error", async () => {
  const bridge = new McpStdioBridge({
    fetchImpl: async () => new Response("rate limited", { status: 429 }),
  });
  const res = await bridge.forward({ jsonrpc: "2.0", id: 4, method: "tools/call", params: {} });
  assert.equal(res[0].error.code, -32000);
  assert.match(res[0].error.message, /HTTP 429/);
});

test("runStdioLoop handles valid lines and malformed JSON cleanly", async () => {
  const bridge = new McpStdioBridge({
    fetchImpl: async () =>
      new Response(JSON.stringify({ jsonrpc: "2.0", id: 10, result: { tools: [] } }), {
        status: 200,
        headers: { "content-type": "application/json" },
      }),
  });

  const input = Readable.from(['{"jsonrpc":"2.0","id":10,"method":"tools/list"}\n', "{bad json\n"]);
  const chunks = [];
  const output = new Writable({
    write(chunk, _enc, cb) {
      chunks.push(chunk.toString("utf8"));
      cb();
    },
  });

  await runStdioLoop(bridge, input, output);
  const lines = chunks.join("").trim().split("\n").map((l) => JSON.parse(l));
  assert.equal(lines.length, 2);
  assert.equal(lines[0].id, 10);
  assert.equal(lines[1].error.code, -32700);
});
