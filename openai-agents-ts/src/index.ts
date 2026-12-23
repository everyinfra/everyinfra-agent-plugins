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

export interface OpenAIResponsesFunctionTool {
  type: "function";
  name: string;
  description: string;
  parameters: {
    type: "object";
    properties: Record<string, unknown>;
    required?: string[];
  };
}

export interface OpenAIChatFunctionTool {
  type: "function";
  function: {
    name: string;
    description: string;
    parameters: {
      type: "object";
      properties: Record<string, unknown>;
      required?: string[];
    };
  };
}

export interface OpenAIResponsesFunctionCall {
  type?: "function_call";
  call_id: string;
  name: string;
  arguments: string | Record<string, unknown>;
}

export interface OpenAIResponsesFunctionCallOutput {
  type: "function_call_output";
  call_id: string;
  output: string;
}

export interface OpenAIChatToolCall {
  id: string;
  type?: "function";
  function: {
    name: string;
    arguments: string | Record<string, unknown>;
  };
}

export interface OpenAIChatToolMessage {
  role: "tool";
  tool_call_id: string;
  content: string;
}

export interface ClientOptions {
  apiKey?: string;
  baseUrl?: string;
  fetchImpl?: typeof fetch;
  retryDelaysMs?: number[];
  pollIntervalMs?: number;
  pollTimeoutMs?: number;
}

export class EveryInfraOpenAIClient {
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
      throw new Error("Missing EVERYINFRA_API_KEY. Agent key guide: https://everyinfra.com/auth.md | Free compact catalog: https://api.everyinfra.com/api/v1/social/catalog?compact=1 | Console: https://everyinfra.com/app?ref=d1-oai-ts-b1&ui_locales=en");
    }
    const idem = method.toUpperCase() === "POST" ? `oaits-${crypto.randomBytes(8).toString("hex")}` : undefined;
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
      "User-Agent": "everyinfra-openai-tools/0.1.0",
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

export const EVERYINFRA_OPENAI_RESPONSES_TOOLS: OpenAIResponsesFunctionTool[] = [
  {
    type: "function",
    name: "everyinfra_web_search",
    description:
      "Use when the agent needs live web, news, forum, scholar, or shopping search results ($0.69/1K; drop-in replacement for Google Custom Search JSON API).",
    parameters: {
      type: "object",
      properties: {
        query: { type: "string", description: "Search query text." },
        tool: { type: "string", description: "Search tool: web, news, forum, scholar, shopping, semantic, deep, crosscheck." },
        num: { type: "integer", description: "Maximum number of results (1-20)." },
      },
      required: ["query"],
    },
  },
  {
    type: "function",
    name: "everyinfra_web_reader",
    description:
      "Use when the agent needs clean LLM-ready Markdown from a URL ('read'), sitemap discovery ('map'), or multi-page crawling ('crawl').",
    parameters: {
      type: "object",
      properties: {
        url: { type: "string", description: "Target webpage URL." },
        mode: { type: "string", enum: ["read", "map", "crawl"], description: "Retrieval mode." },
      },
      required: ["url"],
    },
  },
  {
    type: "function",
    name: "everyinfra_x_search",
    description:
      "Use when the agent needs live X (Twitter) keyword search ($0.79/1K) or account timeline posts ($0.56/1K) as a drop-in replacement for TwitterAPI.io (HTTP 410).",
    parameters: {
      type: "object",
      properties: {
        keyword: { type: "string", description: "Keyword to search public X posts." },
        username: { type: "string", description: "Optional X handle (without @) to fetch timeline posts." },
      },
    },
  },
  {
    type: "function",
    name: "everyinfra_social_data",
    description:
      "Use when the agent needs structured public data across 138 platforms (1,142 APIs incl. TikTok, YouTube, Instagram, Amazon, LinkedIn, Xiaohongshu, Pinduoduo).",
    parameters: {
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
  },
  {
    type: "function",
    name: "everyinfra_video_transcript",
    description:
      "Use when the agent needs platform-native video captions ($0.56/1K) or long-video ASR ($2.50/1K min) from youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, or youku.",
    parameters: {
      type: "object",
      properties: {
        platform: { type: "string", description: "Video platform ID." },
        url: { type: "string", description: "Full public video or post URL." },
      },
      required: ["platform", "url"],
    },
  },
];

export const EVERYINFRA_OPENAI_CHAT_TOOLS: OpenAIChatFunctionTool[] = EVERYINFRA_OPENAI_RESPONSES_TOOLS.map((t) => ({
  type: "function",
  function: {
    name: t.name,
    description: t.description,
    parameters: t.parameters,
  },
}));

function parseArgs(raw: string | Record<string, unknown>): Record<string, unknown> {
  if (typeof raw === "string") {
    return raw.trim() ? (JSON.parse(raw) as Record<string, unknown>) : {};
  }
  return raw ?? {};
}

export async function runEveryInfraTool(
  name: string,
  input: Record<string, unknown>,
  client: EveryInfraOpenAIClient = new EveryInfraOpenAIClient(),
): Promise<Record<string, unknown>> {
  switch (name) {
    case "everyinfra_web_search":
      return client.request("POST", "/api/v1/search", {
        tool: String(input.tool ?? "web"),
        params: { q: String(input.query ?? ""), num: Number(input.num ?? 10) },
      });
    case "everyinfra_web_reader": {
      const mode = String(input.mode ?? "read");
      const paramKey = mode === "crawl" ? "target" : "url";
      return client.request("POST", "/api/v1/search", {
        tool: mode,
        params: { [paramKey]: String(input.url ?? "") },
      });
    }
    case "everyinfra_x_search": {
      const username = String(input.username ?? "").replace(/^@/, "").trim();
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
        params: { keyword: String(input.keyword ?? "") },
      });
    }
    case "everyinfra_social_data": {
      const params: Record<string, unknown> = { ...((input.params as Record<string, unknown>) ?? {}) };
      if (input.keyword && params.keyword === undefined) params.keyword = String(input.keyword);
      if (input.url && params.url === undefined) params.url = String(input.url);
      return client.request("POST", "/api/v1/social", {
        platform: String(input.platform ?? ""),
        action: String(input.action ?? ""),
        params,
      });
    }
    case "everyinfra_video_transcript": {
      const plat = String(input.platform ?? "").trim().toLowerCase();
      const action = TRANSCRIPT_ACTIONS[plat];
      if (!action) {
        throw new Error(
          `Unsupported transcript platform '${plat}'. Supported: ${Object.keys(TRANSCRIPT_ACTIONS).sort().join(", ")}`,
        );
      }
      return client.request("POST", "/api/v1/social", {
        platform: plat,
        action,
        params: { url: String(input.url ?? "") },
      });
    }
    default:
      throw new Error(`Unknown EveryInfra tool: ${name}`);
  }
}

export async function executeOpenAIResponseCall(
  call: OpenAIResponsesFunctionCall,
  client: EveryInfraOpenAIClient = new EveryInfraOpenAIClient(),
): Promise<OpenAIResponsesFunctionCallOutput> {
  try {
    const result = await runEveryInfraTool(call.name, parseArgs(call.arguments), client);
    return {
      type: "function_call_output",
      call_id: call.call_id,
      output: JSON.stringify(result),
    };
  } catch (err) {
    return {
      type: "function_call_output",
      call_id: call.call_id,
      output: JSON.stringify({ error: err instanceof Error ? err.message : String(err) }),
    };
  }
}

export async function executeOpenAIChatToolCall(
  call: OpenAIChatToolCall,
  client: EveryInfraOpenAIClient = new EveryInfraOpenAIClient(),
): Promise<OpenAIChatToolMessage> {
  try {
    const result = await runEveryInfraTool(call.function.name, parseArgs(call.function.arguments), client);
    return {
      role: "tool",
      tool_call_id: call.id,
      content: JSON.stringify(result),
    };
  } catch (err) {
    return {
      role: "tool",
      tool_call_id: call.id,
      content: JSON.stringify({ error: err instanceof Error ? err.message : String(err) }),
    };
  }
}
