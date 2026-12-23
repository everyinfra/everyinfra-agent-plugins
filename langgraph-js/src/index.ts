import crypto from "node:crypto";

export const EVERYINFRA_API_BASE = "https://api.everyinfra.com";

export const TRANSCRIPT_ACTIONS: Record<string, string> = {
  youtube: "transcript",
  tiktok: "transcript",
  douyin: "transcript",
  bilibili: "subtitles",
  twitter: "video_transcript",
  reddit: "post_transcript",
  facebook: "post_transcript",
  linkedin: "transcript",
  youku: "transcript",
};

const RETRYABLE_STATUSES = new Set([429, 502, 503, 504]);
const IN_PROGRESS_STATUSES = new Set(["queued", "pending", "running", "in_progress", "processing"]);

export interface JsonSchemaObject {
  type: "object";
  properties: Record<string, unknown>;
  required?: string[];
}

export interface LangGraphToolLike {
  name: string;
  description: string;
  schema: JsonSchemaObject;
  invoke(input: Record<string, unknown>): Promise<string>;
  call(input: Record<string, unknown>): Promise<string>;
}

export interface LangGraphToolCall {
  id?: string;
  name: string;
  args: Record<string, unknown>;
}

export interface LangGraphToolMessageLike {
  type: "tool";
  name: string;
  tool_call_id: string;
  content: string;
  status: "success" | "error";
}

export interface ClientOptions {
  apiKey?: string;
  baseUrl?: string;
  fetchImpl?: typeof fetch;
  retryDelaysMs?: number[];
  pollIntervalMs?: number;
  pollTimeoutMs?: number;
}

export class EveryInfraLangGraphClient {
  private readonly apiKey: string;
  private readonly baseUrl: string;
  private readonly fetchImpl: typeof fetch;
  private readonly retryDelaysMs: number[];
  private readonly pollIntervalMs: number;
  private readonly pollTimeoutMs: number;

  constructor(opts: ClientOptions = {}) {
    this.apiKey = opts.apiKey ?? process.env.EVERYINFRA_API_KEY ?? "";
    this.baseUrl = (opts.baseUrl ?? EVERYINFRA_API_BASE).replace(/\/+$/, "");
    this.fetchImpl = opts.fetchImpl ?? globalThis.fetch;
    this.retryDelaysMs = opts.retryDelaysMs ?? [2000, 5000, 12000];
    this.pollIntervalMs = opts.pollIntervalMs ?? 3000;
    this.pollTimeoutMs = opts.pollTimeoutMs ?? 240_000;
  }

  async request(
    method: string,
    path: string,
    body?: Record<string, unknown>,
    autoPoll = true,
  ): Promise<Record<string, unknown>> {
    if (!this.apiKey) {
      throw new Error("Missing EVERYINFRA_API_KEY. Agent key guide: https://everyinfra.com/auth.md | Free compact catalog: https://api.everyinfra.com/api/v1/social/catalog?compact=1 | Console: https://everyinfra.com/app?ref=d1-lgjs-b1&ui_locales=en");
    }
    const idem = method.toUpperCase() === "POST" ? `lgjs-${crypto.randomBytes(8).toString("hex")}` : undefined;
    const initial = await this.sendWithRetry(method, path, body, idem);
    if (!autoPoll) return initial;

    const dataObj = initial.data as Record<string, unknown> | undefined;
    const jobId = (initial.job_id ?? dataObj?.job_id) as string | undefined;
    const status = String(initial.status ?? dataObj?.status ?? "").toLowerCase();
    if (jobId && (!status || IN_PROGRESS_STATUSES.has(status))) {
      const deadline = Date.now() + this.pollTimeoutMs;
      while (Date.now() < deadline) {
        await new Promise((r) => setTimeout(r, this.pollIntervalMs));
        const poll = await this.sendWithRetry("GET", `/api/v1/jobs/${encodeURIComponent(jobId)}`);
        const pData = poll.data as Record<string, unknown> | undefined;
        const pStatus = String(poll.status ?? pData?.status ?? "").toLowerCase();
        if (pStatus && !IN_PROGRESS_STATUSES.has(pStatus)) return poll;
      }
      throw new Error(`EveryInfra async job '${jobId}' timed out`);
    }
    return initial;
  }

  private async sendWithRetry(
    method: string,
    path: string,
    body?: Record<string, unknown>,
    idem?: string,
  ): Promise<Record<string, unknown>> {
    const headers: Record<string, string> = {
      Authorization: `Bearer ${this.apiKey}`,
      "Content-Type": "application/json",
      "User-Agent": "everyinfra-langgraph-tools/0.1.0",
    };
    if (idem) headers["Idempotency-Key"] = idem;

    let lastErr: unknown;
    for (let attempt = 0; attempt <= this.retryDelaysMs.length; attempt++) {
      try {
        const res = await this.fetchImpl(`${this.baseUrl}${path}`, {
          method,
          headers,
          body: body ? JSON.stringify(body) : undefined,
        });
        if (RETRYABLE_STATUSES.has(res.status) && attempt < this.retryDelaysMs.length) {
          await new Promise((r) => setTimeout(r, this.retryDelaysMs[attempt]));
          continue;
        }
        const text = await res.text();
        if (!res.ok) {
          throw new Error(`EveryInfra HTTP ${res.status}: ${text.slice(0, 300)}`);
        }
        return text.trim() ? (JSON.parse(text) as Record<string, unknown>) : {};
      } catch (err) {
        lastErr = err;
        if (attempt < this.retryDelaysMs.length && !(err instanceof Error && err.message.startsWith("EveryInfra HTTP 4"))) {
          await new Promise((r) => setTimeout(r, this.retryDelaysMs[attempt]));
          continue;
        }
        throw err;
      }
    }
    throw lastErr;
  }
}

function makeTool(
  name: string,
  description: string,
  schema: JsonSchemaObject,
  handler: (input: Record<string, unknown>) => Promise<Record<string, unknown>>,
): LangGraphToolLike {
  const invoke = async (input: Record<string, unknown>): Promise<string> => {
    const data = await handler(input ?? {});
    return JSON.stringify(data);
  };
  return { name, description, schema, invoke, call: invoke };
}

export function createEveryInfraLangGraphTools(opts: ClientOptions = {}): LangGraphToolLike[] {
  const client = new EveryInfraLangGraphClient(opts);

  return [
    makeTool(
      "everyinfra_web_search",
      "Use when a LangGraph agent needs live web, news, forum, scholar, or shopping search results ($0.69/1K; drop-in replacement for Google Custom Search JSON API).",
      {
        type: "object",
        properties: {
          query: { type: "string", description: "Search query text." },
          tool: { type: "string", description: "Search tool: web, news, forum, scholar, shopping, semantic, deep, crosscheck." },
          num: { type: "integer", description: "Maximum number of results (1-20)." },
        },
        required: ["query"],
      },
      async (inp) =>
        client.request("POST", "/api/v1/search", {
          tool: String(inp.tool ?? "web"),
          params: { q: String(inp.query ?? ""), num: Number(inp.num ?? 10) },
        }),
    ),
    makeTool(
      "everyinfra_web_reader",
      "Use when a LangGraph agent needs clean LLM-ready Markdown from a webpage ('read'), sitemap discovery ('map'), or multi-page crawling ('crawl').",
      {
        type: "object",
        properties: {
          url: { type: "string", description: "Full target webpage URL." },
          mode: { type: "string", enum: ["read", "map", "crawl"], description: "Retrieval mode." },
        },
        required: ["url"],
      },
      async (inp) => {
        const mode = String(inp.mode ?? "read");
        const paramKey = mode === "crawl" ? "target" : "url";
        return client.request("POST", "/api/v1/search", {
          tool: mode,
          params: { [paramKey]: String(inp.url ?? "") },
        });
      },
    ),
    makeTool(
      "everyinfra_x_search",
      "Use when a LangGraph agent needs live X (Twitter) keyword search ($0.79/1K) or account timeline posts ($0.56/1K) as a drop-in replacement for TwitterAPI.io (HTTP 410).",
      {
        type: "object",
        properties: {
          keyword: { type: "string", description: "Keyword to search public X posts." },
          username: { type: "string", description: "Optional X handle (without @) to fetch timeline posts." },
        },
      },
      async (inp) => {
        const username = String(inp.username ?? "").replace(/^@/, "").trim();
        if (username) {
          return client.request("POST", "/api/v1/social", {
            platform: "twitter",
            action: "user_posts",
            params: { username },
          });
        }
        return client.request("POST", "/api/v1/social", {
          platform: "twitter",
          action: "search",
          params: { keyword: String(inp.keyword ?? "") },
        });
      },
    ),
    makeTool(
      "everyinfra_social_data",
      "Use when a LangGraph agent needs structured public data across 138 platforms (1,142 APIs incl. TikTok, YouTube, Instagram, Amazon, LinkedIn, Xiaohongshu, Pinduoduo).",
      {
        type: "object",
        properties: {
          platform: { type: "string", description: "Platform ID from EveryInfra's 138-platform catalog." },
          action: { type: "string", description: "Action ID (e.g. search, profile, comments, reviews, shop_products)." },
          keyword: { type: "string", description: "Optional search keyword." },
          url: { type: "string", description: "Optional item or profile URL." },
          params: { type: "object", description: "Optional extra endpoint parameters." },
        },
        required: ["platform", "action"],
      },
      async (inp) => {
        const params: Record<string, unknown> = { ...((inp.params as Record<string, unknown>) ?? {}) };
        if (inp.keyword && params.keyword === undefined) params.keyword = String(inp.keyword);
        if (inp.url && params.url === undefined) params.url = String(inp.url);
        return client.request("POST", "/api/v1/social", {
          platform: String(inp.platform ?? ""),
          action: String(inp.action ?? ""),
          params,
        });
      },
    ),
    makeTool(
      "everyinfra_video_transcript",
      "Use when a LangGraph agent needs platform-native video captions ($0.56/1K) or long-video ASR ($2.50/1K min) from youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku.",
      {
        type: "object",
        properties: {
          platform: { type: "string", description: "Video platform ID." },
          url: { type: "string", description: "Full public video or post URL." },
        },
        required: ["platform", "url"],
      },
      async (inp) => {
        const plat = String(inp.platform ?? "").trim().toLowerCase();
        const action = TRANSCRIPT_ACTIONS[plat];
        if (!action) {
          throw new Error(
            `Unsupported transcript platform '${plat}'. Supported: ${Object.keys(TRANSCRIPT_ACTIONS).sort().join(", ")}`,
          );
        }
        return client.request("POST", "/api/v1/social", {
          platform: plat,
          action,
          params: { url: String(inp.url ?? "") },
        });
      },
    ),
  ];
}

export function createEveryInfraToolNode(opts: ClientOptions = {}) {
  const tools = createEveryInfraLangGraphTools(opts);
  const byName = new Map(tools.map((t) => [t.name, t]));

  return async function everyInfraToolNode(state: {
    messages: Array<{ tool_calls?: LangGraphToolCall[] }>;
  }): Promise<{ messages: LangGraphToolMessageLike[] }> {
    const last = state.messages[state.messages.length - 1];
    const calls = last?.tool_calls ?? [];
    const outputs: LangGraphToolMessageLike[] = [];

    for (const call of calls) {
      const tool = byName.get(call.name);
      const id = call.id ?? `lg_${crypto.randomBytes(4).toString("hex")}`;
      if (!tool) {
        outputs.push({
          type: "tool",
          name: call.name,
          tool_call_id: id,
          content: JSON.stringify({ error: `Unknown EveryInfra tool: ${call.name}` }),
          status: "error",
        });
        continue;
      }
      try {
        const content = await tool.invoke(call.args ?? {});
        outputs.push({ type: "tool", name: call.name, tool_call_id: id, content, status: "success" });
      } catch (err) {
        outputs.push({
          type: "tool",
          name: call.name,
          tool_call_id: id,
          content: JSON.stringify({ error: err instanceof Error ? err.message : String(err) }),
          status: "error",
        });
      }
    }
    return { messages: outputs };
  };
}
