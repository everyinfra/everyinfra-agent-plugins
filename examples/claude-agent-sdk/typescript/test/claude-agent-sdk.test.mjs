import assert from "node:assert/strict";
import test from "node:test";
import {
  AUTH_GUIDE_URL,
  COMPACT_CATALOG_URL,
  DEFAULT_MCP_URL,
  PREPAID_URL,
  createEveryInfraMcpServerConfig,
  runEveryInfraClaudeAgent,
} from "../claude-agent-everyinfra.mjs";

// Hard-block global fetch to enforce 100% offline mocked tests
globalThis.fetch = async () => {
  throw new Error("Outbound fetch blocked in offline unit test");
};

test("missing EVERYINFRA_API_KEY surfaces auth.md and prepaid flywheel", () => {
  assert.throws(
    () => createEveryInfraMcpServerConfig({ apiKey: "" }),
    (err) => {
      assert.match(err.message, new RegExp(AUTH_GUIDE_URL.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")));
      assert.match(err.message, new RegExp(COMPACT_CATALOG_URL.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")));
      assert.match(err.message, new RegExp(PREPAID_URL.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")));
      return true;
    }
  );
});

test("createEveryInfraMcpServerConfig targets live Streamable HTTP endpoint", () => {
  const cfg = createEveryInfraMcpServerConfig({ apiKey: "ei_test_ts" });
  assert.equal(cfg.type, "http");
  assert.equal(cfg.url, DEFAULT_MCP_URL);
  assert.equal(cfg.url, "https://api.everyinfra.com/mcp");
  assert.equal(cfg.headers.Authorization, "Bearer ei_test_ts");
});

test("runEveryInfraClaudeAgent passes MCP server config into SDK query()", async () => {
  let seen = null;
  async function* mockQuery(args) {
    seen = args;
    yield { type: "result", result: "claude-agent-sdk-ok" };
  }
  const out = await runEveryInfraClaudeAgent({
    prompt: "Compare Coupang and Amazon prices",
    apiKey: "ei_mock_ts",
    maxTurns: 5,
    queryImpl: mockQuery,
  });
  assert.equal(out.length, 1);
  assert.equal(out[0].result, "claude-agent-sdk-ok");
  assert.equal(seen.options.mcpServers.everyinfra.url, "https://api.everyinfra.com/mcp");
  assert.deepEqual(seen.options.allowedTools, ["mcp__everyinfra__*"]);
  assert.equal(seen.options.maxTurns, 5);
});
