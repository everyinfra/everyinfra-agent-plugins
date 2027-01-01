/**
 * Zero-dependency Streamable HTTP client for EveryInfra Remote MCP (10 live tools).
 * Supports both Global (`https://api.everyinfra.com/mcp`) and China Mainland Direct
 * (`https://api-cn.everyinfra.com/mcp`).
 */

export const DEFAULT_BASE_URL = "https://api.everyinfra.com";
export const CHINA_DIRECT_BASE_URL = "https://api-cn.everyinfra.com";

export const EVERYINFRA_MCP_TOOLS_10 = Object.freeze([
  "everyinfra_list_capabilities",
  "everyinfra_call_api",
  "everyinfra_get_job",
  "everyinfra_chat",
  "everyinfra_search",
  "everyinfra_get_account",
  "everyinfra_list_requests",
  "everyinfra_get_topup_link",
  "everyinfra_create_ticket",
  "everyinfra_get_ticket",
]);

function normalizeBaseUrl(baseUrl) {
  return String(baseUrl || process.env.EVERYINFRA_BASE_URL || DEFAULT_BASE_URL).replace(/\/+$/, "");
}

export function createEveryInfraMcpClient(options = {}) {
  const baseUrl = normalizeBaseUrl(options.baseUrl);
  const endpoint = `${baseUrl}/mcp`;
  const apiKey = options.apiKey ?? process.env.EVERYINFRA_API_KEY ?? "";
  const fetchImpl = options.fetch ?? globalThis.fetch;
  let nextId = 1;

  async function rpc(method, params = {}) {
    const headers = {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
    };
    if (apiKey) {
      headers.Authorization = `Bearer ${apiKey}`;
    }
    const res = await fetchImpl(endpoint, {
      method: "POST",
      headers,
      body: JSON.stringify({
        jsonrpc: "2.0",
        id: nextId++,
        method,
        params,
      }),
    });
    if (!res.ok) {
      const text = await res.text();
      throw new Error(`EveryInfra MCP HTTP ${res.status}: ${text.slice(0, 300)}`);
    }
    const payload = await res.json();
    if (payload.error) {
      throw new Error(`EveryInfra MCP RPC error ${payload.error.code}: ${payload.error.message}`);
    }
    return payload.result;
  }

  return {
    endpoint,
    async listTools() {
      const result = await rpc("tools/list", {});
      return result?.tools ?? [];
    },
    async callTool(name, args = {}) {
      if (!apiKey && name !== "everyinfra_list_capabilities") {
        throw new Error(
          `EVERYINFRA_API_KEY is required for ${name} (https://everyinfra.com/app?ref=d1-ts-mig-0102)`
        );
      }
      return rpc("tools/call", { name, arguments: args });
    },
  };
}
