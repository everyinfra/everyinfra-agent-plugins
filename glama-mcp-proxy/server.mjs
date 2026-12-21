#!/usr/bin/env node
/**
 * Zero-dependency MCP stdio <-> Streamable HTTP bridge for EveryInfra Remote MCP.
 * - Keyless `initialize` and `tools/list` work out of the box (for inspectors & Glama TDQS).
 * - Authenticated `tools/call` uses EVERYINFRA_API_KEY when provided.
 */
import readline from "node:readline";
import { fileURLToPath } from "node:url";

export const DEFAULT_MCP_URL = "https://api.everyinfra.com/mcp";

export function parseUpstreamPayload(contentType, text) {
  const trimmed = (text ?? "").trim();
  if (!trimmed) return [];

  if ((contentType ?? "").toLowerCase().includes("text/event-stream") || trimmed.startsWith("event:") || trimmed.startsWith("data:")) {
    const out = [];
    for (const block of trimmed.split(/\r?\n\r?\n/)) {
      const dataLines = block
        .split(/\r?\n/)
        .filter((l) => l.startsWith("data:"))
        .map((l) => l.slice(5).trim())
        .filter(Boolean);
      if (dataLines.length === 0) continue;
      const joined = dataLines.join("\n");
      if (joined === "[DONE]") continue;
      try {
        out.push(JSON.parse(joined));
      } catch {
        // Ignore non-JSON SSE control frames
      }
    }
    return out;
  }

  return [JSON.parse(trimmed)];
}

export class McpStdioBridge {
  constructor(opts = {}) {
    this.endpoint = (opts.endpoint ?? process.env.EVERYINFRA_MCP_URL ?? DEFAULT_MCP_URL).trim();
    this.apiKey = (opts.apiKey ?? process.env.EVERYINFRA_API_KEY ?? "").trim();
    this.fetchImpl = opts.fetchImpl ?? globalThis.fetch;
    this.sessionId = null;
  }

  async forward(message) {
    const headers = {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "User-Agent": "everyinfra-mcp-stdio-bridge/0.1.0",
    };
    if (this.apiKey) headers.Authorization = `Bearer ${this.apiKey}`;
    if (this.sessionId) headers["mcp-session-id"] = this.sessionId;

    const res = await this.fetchImpl(this.endpoint, {
      method: "POST",
      headers,
      body: JSON.stringify(message),
    });

    const sid = res.headers?.get?.("mcp-session-id");
    if (sid) this.sessionId = sid;

    if (res.status === 202 || res.status === 204) {
      return [];
    }

    const text = await res.text();
    if (!res.ok) {
      if (message && message.id !== undefined) {
        return [
          {
            jsonrpc: "2.0",
            id: message.id,
            error: {
              code: -32000,
              message: `Upstream MCP HTTP ${res.status}: ${text.slice(0, 300)}`,
            },
          },
        ];
      }
      return [];
    }

    return parseUpstreamPayload(res.headers?.get?.("content-type") ?? "", text);
  }
}

export async function runStdioLoop(bridge = new McpStdioBridge(), input = process.stdin, output = process.stdout) {
  const rl = readline.createInterface({ input, crlfDelay: Infinity });
  for await (const line of rl) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    let msg;
    try {
      msg = JSON.parse(trimmed);
    } catch (err) {
      output.write(
        `${JSON.stringify({
          jsonrpc: "2.0",
          id: null,
          error: { code: -32700, message: `Parse error: ${err instanceof Error ? err.message : String(err)}` },
        })}\n`,
      );
      continue;
    }

    try {
      const responses = await bridge.forward(msg);
      for (const resp of responses) {
        output.write(`${JSON.stringify(resp)}\n`);
      }
    } catch (err) {
      if (msg && msg.id !== undefined) {
        output.write(
          `${JSON.stringify({
            jsonrpc: "2.0",
            id: msg.id,
            error: { code: -32603, message: err instanceof Error ? err.message : String(err) },
          })}\n`,
        );
      }
    }
  }
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) {
  runStdioLoop().catch((err) => {
    process.stderr.write(`everyinfra-mcp-bridge fatal: ${err instanceof Error ? err.message : String(err)}\n`);
    process.exit(1);
  });
}
