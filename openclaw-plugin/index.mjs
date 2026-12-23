import crypto from "node:crypto";

export const DEFAULT_BASE_URL = "https://api.everyinfra.com";

export const TRANSCRIPT_ACTIONS = Object.freeze({
  youtube: "transcript",
  tiktok: "transcript",
  douyin: "transcript",
  bilibili: "subtitles",
  twitter: "video_transcript",
  reddit: "post_transcript",
  facebook: "post_transcript",
  linkedin: "transcript",
  youku: "transcript",
});

export const TOOL_NAMES = Object.freeze([
  "everyinfra_social_data",
  "everyinfra_web_search",
  "everyinfra_web_reader",
  "everyinfra_video_transcript",
  "everyinfra_x_search",
]);

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export class EveryInfraOpenClawClient {
  constructor(opts = {}) {
    this.apiKey = (opts.apiKey ?? process.env.EVERYINFRA_API_KEY ?? "").trim();
    this.baseUrl = (opts.baseUrl ?? process.env.EVERYINFRA_BASE_URL ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.timeoutMs = opts.timeoutMs ?? 90_000;
    this.maxRetries = opts.maxRetries ?? 3;
    this.retryBaseMs = opts.retryBaseMs ?? 500;
    this.pollIntervalMs = opts.pollIntervalMs ?? 2_000;
    this.maxPolls = opts.maxPolls ?? 30;
    this.fetchImpl = opts.fetchImpl ?? globalThis.fetch;
  }

  async request(method, path, body, { idempotent = false } = {}) {
    if (!this.apiKey) {
      throw new Error(
        "Missing EVERYINFRA_API_KEY. Set plugins.entries['everyinfra-openclaw-plugin'].config.apiKey or EVERYINFRA_API_KEY. Agent key guide: https://everyinfra.com/auth.md | Free compact catalog: https://api.everyinfra.com/api/v1/social/catalog?compact=1 | Console: https://everyinfra.com/app?utm_source=openclaw&utm_medium=plugin&utm_campaign=d1-openclaw&arm=b1&ui_locales=en"
      );
    }
    const idempotencyKey = idempotent ? crypto.randomUUID() : null;
    let lastError;
    for (let attempt = 0; attempt <= this.maxRetries; attempt++) {
      const headers = {
        Authorization: `Bearer ${this.apiKey}`,
        Accept: "application/json",
        "User-Agent": "everyinfra-openclaw-plugin/0.1.0",
      };
      if (body !== undefined) headers["Content-Type"] = "application/json";
      if (idempotencyKey) headers["Idempotency-Key"] = idempotencyKey;

      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), this.timeoutMs);
      try {
        const res = await this.fetchImpl(`${this.baseUrl}${path}`, {
          method,
          headers,
          body: body !== undefined ? JSON.stringify(body) : undefined,
          signal: controller.signal,
        });
        clearTimeout(timer);

        if ((res.status === 429 || res.status === 502 || res.status === 503 || res.status === 504) && attempt < this.maxRetries) {
          const retryAfter = Number(res.headers?.get?.("retry-after"));
          const waitMs = Number.isFinite(retryAfter) && retryAfter > 0 ? retryAfter * 1000 : this.retryBaseMs * 2 ** attempt;
          await sleep(waitMs);
          continue;
        }

        const text = await res.text();
        const data = text ? JSON.parse(text) : {};
        if (!res.ok) {
          throw new Error(`EveryInfra HTTP ${res.status}: ${data?.message ?? text.slice(0, 300)}`);
        }
        if (res.status === 202 && data?.job_id) {
          return this.pollJob(data.job_id);
        }
        return data;
      } catch (err) {
        clearTimeout(timer);
        lastError = err;
        if (attempt < this.maxRetries && err?.name === "AbortError") {
          await sleep(this.retryBaseMs * 2 ** attempt);
          continue;
        }
        if (attempt >= this.maxRetries || !/HTTP (429|502|503|504)/.test(String(err?.message ?? ""))) {
          throw err;
        }
      }
    }
    throw lastError;
  }

  async pollJob(jobId) {
    for (let i = 0; i < this.maxPolls; i++) {
      await sleep(this.pollIntervalMs);
      const job = await this.request("GET", `/api/v1/jobs/${encodeURIComponent(jobId)}`);
      const st = String(job?.status ?? "").toLowerCase();
      if (st === "completed" || st === "succeeded" || st === "done") return job;
      if (st === "failed" || st === "error" || st === "cancelled") {
        throw new Error(`EveryInfra async job ${jobId} failed: ${JSON.stringify(job).slice(0, 300)}`);
      }
    }
    throw new Error(`EveryInfra async job ${jobId} timed out after ${this.maxPolls} polls`);
  }

  socialData({ platform, action, keyword, url, query, limit, country, extraParams }) {
    const params = { ...(extraParams ?? {}) };
    if (keyword !== undefined) params.keyword = keyword;
    if (url !== undefined) params.url = url;
    if (query !== undefined) params.query = query;
    if (limit !== undefined) params.limit = limit;
    if (country !== undefined) params.country = country;
    return this.request("POST", `/api/v1/data/${encodeURIComponent(platform)}/${encodeURIComponent(action)}`, params, { idempotent: true });
  }

  webSearch({ query, tool = "web", num = 10, country }) {
    const body = { q: query, num };
    if (country) body.country = country;
    return this.request("POST", `/api/v1/search/${encodeURIComponent(tool)}`, body);
  }

  webReader({ url, format = "markdown" }) {
    return this.request("POST", "/api/v1/search/read", { url, format });
  }

  async videoTranscript({ platform, url }) {
    const key = String(platform ?? "").toLowerCase().trim();
    const action = TRANSCRIPT_ACTIONS[key];
    if (!action) {
      throw new Error(`Unsupported transcript platform '${platform}'. Supported: ${Object.keys(TRANSCRIPT_ACTIONS).join(", ")}`);
    }
    return this.request("POST", `/api/v1/data/${key}/${action}`, { url }, { idempotent: true });
  }

  xSearch({ query, action = "search", limit = 20 }) {
    const body = action === "search" ? { query, limit } : { username: query, limit };
    return this.request("POST", `/api/v1/data/twitter/${encodeURIComponent(action)}`, body, { idempotent: true });
  }
}

function asToolResult(data) {
  return {
    content: [{ type: "text", text: JSON.stringify(data) }],
    data,
  };
}

export function createTools(client) {
  return [
    {
      name: "everyinfra_social_data",
      label: "EveryInfra Social & Platform Data",
      description:
        "Use when you need structured public JSON from any of 139 platforms (1,151 APIs) such as Xiaohongshu, TikTok, Amazon, LinkedIn, Instagram, YouTube, Reddit, or Google Maps.",
      parameters: {
        type: "object",
        required: ["platform", "action"],
        properties: {
          platform: { type: "string", description: "Platform slug, e.g. xiaohongshu, tiktok, amazon, reddit, youtube." },
          action: { type: "string", description: "Action slug, e.g. search, profile, comments, shop_search." },
          keyword: { type: "string", description: "Search keyword for search actions." },
          url: { type: "string", description: "Target URL for detail/profile actions." },
          query: { type: "string", description: "Query string when required by the platform action." },
          limit: { type: "number", description: "Maximum number of results to return." },
          country: { type: "string", description: "2-letter country code, e.g. US." },
          extraParams: { type: "object", description: "Optional additional platform-specific parameters." },
        },
      },
      async execute(_id, input) {
        const params = input ?? _id;
        return asToolResult(await client.socialData(params));
      },
    },
    {
      name: "everyinfra_web_search",
      label: "EveryInfra Live Web Search",
      description:
        "Use when you need live Google-grade web, news, scholar, places, shopping, or forum search results (17 search tools; Google CSE drop-in replacement).",
      parameters: {
        type: "object",
        required: ["query"],
        properties: {
          query: { type: "string", description: "Search query string." },
          tool: { type: "string", default: "web", description: "Search tool: web, news, scholar, places, shopping, forum, media, answer." },
          num: { type: "number", default: 10, description: "Number of search results." },
          country: { type: "string", description: "Optional 2-letter country code." },
        },
      },
      async execute(_id, input) {
        const params = input ?? _id;
        return asToolResult(await client.webSearch(params));
      },
    },
    {
      name: "everyinfra_web_reader",
      label: "EveryInfra Webpage Markdown Reader",
      description:
        "Use when you need clean Markdown extracted from a public webpage URL without HTML boilerplate or headless browser overhead.",
      parameters: {
        type: "object",
        required: ["url"],
        properties: {
          url: { type: "string", description: "Public HTTP/HTTPS URL to read." },
          format: { type: "string", default: "markdown", description: "Output format (default: markdown)." },
        },
      },
      async execute(_id, input) {
        const params = input ?? _id;
        return asToolResult(await client.webReader(params));
      },
    },
    {
      name: "everyinfra_video_transcript",
      label: "EveryInfra Video Transcript (9 Platforms)",
      description:
        "Use when you need captions or ASR transcripts from YouTube, TikTok, Douyin, Bilibili, X/Twitter, Reddit, Facebook, LinkedIn, or Youku ($0.56/1K captions; $2.50/1K min ASR).",
      parameters: {
        type: "object",
        required: ["platform", "url"],
        properties: {
          platform: {
            type: "string",
            enum: Object.keys(TRANSCRIPT_ACTIONS),
            description: "Video platform slug.",
          },
          url: { type: "string", description: "Video or post URL." },
        },
      },
      async execute(_id, input) {
        const params = input ?? _id;
        return asToolResult(await client.videoTranscript(params));
      },
    },
    {
      name: "everyinfra_x_search",
      label: "EveryInfra X (Twitter) Data",
      description:
        "Use when you need live X/Twitter posts, user timelines, or profile data with flat parameters (pay-as-you-go USD from $0.56/1K).",
      parameters: {
        type: "object",
        required: ["query"],
        properties: {
          query: { type: "string", description: "Search query (for action=search) or X handle without @." },
          action: { type: "string", default: "search", description: "Twitter action: search, user_posts, profile." },
          limit: { type: "number", default: 20, description: "Maximum posts to return." },
        },
      },
      async execute(_id, input) {
        const params = input ?? _id;
        return asToolResult(await client.xSearch(params));
      },
    },
  ];
}

export function register(api) {
  const cfg = api?.pluginConfig ?? api?.config ?? {};
  const client = new EveryInfraOpenClawClient({
    apiKey: cfg.apiKey,
    baseUrl: cfg.baseUrl,
    timeoutMs: cfg.timeoutMs,
    fetchImpl: cfg.fetchImpl,
  });
  for (const tool of createTools(client)) {
    api.registerTool(tool);
  }
}

export default {
  id: "everyinfra-openclaw-plugin",
  register,
};
