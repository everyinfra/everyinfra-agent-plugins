import { tool } from 'ai';
import { z } from 'zod';

export const DEFAULT_BASE_URL = 'https://api.everyinfra.com';
export const USER_AGENT = '@everyinfra/ai-sdk/0.1.0';

const RETRYABLE_STATUS_CODES = new Set([429, 502, 503, 504]);
const RETRY_DELAYS_MS = [2000, 5000, 12000];
const TERMINAL_JOB_STATUSES = new Set([
  'succeeded',
  'completed',
  'failed',
  'cancelled',
  'canceled',
  'expired',
  'refunded',
]);

const SEARCH_URL_TOOLS = new Set(['read', 'map', 'crawl', 'lens', 'similar']);
const SEARCH_TARGET_TOOLS = new Set(['harvest']);

export const TRANSCRIPT_PLATFORM_ACTIONS = {
  youtube: 'transcript',
  tiktok: 'transcript',
  douyin: 'transcript',
  bilibili: 'subtitles',
  twitter: 'video_transcript',
  reddit: 'post_transcript',
  facebook: 'post_transcript',
  linkedin: 'transcript',
  youku: 'transcript',
} as const;

export type TranscriptPlatform = keyof typeof TRANSCRIPT_PLATFORM_ACTIONS;

export const SEARCH_TOOL_NAMES = [
  'web',
  'deep',
  'news',
  'forum',
  'scholar',
  'shopping',
  'places',
  'media',
  'lens',
  'suggest',
  'semantic',
  'similar',
  'crosscheck',
  'read',
  'map',
  'crawl',
  'harvest',
] as const;

export type SearchToolName = (typeof SEARCH_TOOL_NAMES)[number];

export interface EveryInfraOptions {
  /** EveryInfra API key. Falls back to process.env.EVERYINFRA_API_KEY. */
  apiKey?: string;
  /** Gateway base URL. Defaults to https://api.everyinfra.com. */
  baseUrl?: string;
  /** Per-request HTTP timeout in milliseconds. Defaults to 60000. */
  timeoutMs?: number;
  /** Async job poll interval in milliseconds. Defaults to 3000. */
  pollIntervalMs?: number;
  /** Maximum async job wait time in milliseconds. Defaults to 240000. */
  asyncTimeoutMs?: number;
  /** Automatically retry 429/502/503/504 errors with exponential backoff. Defaults to true. */
  enableRetry?: boolean;
  /** Optional custom fetch implementation (useful for testing). */
  fetchFn?: typeof fetch;
}

type JsonRecord = Record<string, unknown>;

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function makeIdempotencyKey(): string {
  const rand = Math.random().toString(36).slice(2, 10);
  return `aisdk-${Date.now().toString(36)}-${rand}`;
}

export class EveryInfraError extends Error {
  statusCode?: number;

  constructor(message: string, statusCode?: number) {
    super(message);
    this.name = 'EveryInfraError';
    this.statusCode = statusCode;
  }
}

export class EveryInfraClient {
  private readonly apiKey: string;
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly pollIntervalMs: number;
  private readonly asyncTimeoutMs: number;
  private readonly enableRetry: boolean;
  private readonly fetchFn: typeof fetch;

  constructor(options: EveryInfraOptions = {}) {
    const envKey = (
      globalThis as { process?: { env?: Record<string, string | undefined> } }
    ).process?.env?.EVERYINFRA_API_KEY;
    const key = (options.apiKey ?? envKey ?? '').trim();
    if (!key) {
      throw new EveryInfraError(
        'Missing EVERYINFRA_API_KEY. Pass apiKey or set EVERYINFRA_API_KEY. Agent key guide: https://everyinfra.com/auth.md | Free compact catalog: https://api.everyinfra.com/api/v1/social/catalog?compact=1 | Console: https://everyinfra.com/app?ref=d1-vercel-ai-b1&ui_locales=en',
      );
    }
    this.apiKey = key;
    this.baseUrl = (options.baseUrl ?? DEFAULT_BASE_URL).replace(/\/+$/, '');
    this.timeoutMs = options.timeoutMs ?? 60_000;
    this.pollIntervalMs = options.pollIntervalMs ?? 3_000;
    this.asyncTimeoutMs = options.asyncTimeoutMs ?? 240_000;
    this.enableRetry = options.enableRetry ?? true;
    this.fetchFn = options.fetchFn ?? globalThis.fetch;
  }

  async request(
    method: 'GET' | 'POST',
    path: string,
    body?: JsonRecord,
    idempotencyKey?: string,
  ): Promise<JsonRecord> {
    const url = `${this.baseUrl}${path}`;
    const headers: Record<string, string> = {
      Authorization: `Bearer ${this.apiKey}`,
      'Content-Type': 'application/json',
      Accept: 'application/json',
      'User-Agent': USER_AGENT,
    };
    if (idempotencyKey) {
      headers['Idempotency-Key'] = idempotencyKey;
    }

    const maxAttempts = this.enableRetry ? RETRY_DELAYS_MS.length + 1 : 1;
    let lastError: unknown;

    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), this.timeoutMs);
      try {
        const resp = await this.fetchFn(url, {
          method,
          headers,
          body: body ? JSON.stringify(body) : undefined,
          signal: controller.signal,
        });
        clearTimeout(timer);

        if (RETRYABLE_STATUS_CODES.has(resp.status) && attempt < maxAttempts - 1) {
          await sleep(RETRY_DELAYS_MS[attempt]);
          continue;
        }
        const rawText = await resp.text();
        if (!resp.ok) {
          throw new EveryInfraError(
            `EveryInfra HTTP ${resp.status} on ${path}: ${rawText.slice(0, 400)}`,
            resp.status,
          );
        }
        return rawText.trim() ? (JSON.parse(rawText) as JsonRecord) : {};
      } catch (err) {
        clearTimeout(timer);
        if (err instanceof EveryInfraError) {
          throw err;
        }
        lastError = err;
        if (attempt < maxAttempts - 1) {
          await sleep(RETRY_DELAYS_MS[attempt]);
          continue;
        }
        throw new EveryInfraError(
          `EveryInfra network error on ${path}: ${err instanceof Error ? err.message : String(err)}`,
        );
      }
    }

    throw new EveryInfraError(
      `EveryInfra request failed on ${path}: ${lastError instanceof Error ? lastError.message : String(lastError)}`,
    );
  }

  private async maybePoll(resp: JsonRecord): Promise<JsonRecord> {
    const dataObj =
      resp.data && typeof resp.data === 'object' && !Array.isArray(resp.data)
        ? (resp.data as JsonRecord)
        : undefined;
    const jobId =
      (typeof resp.job_id === 'string' && resp.job_id) ||
      (typeof dataObj?.job_id === 'string' && dataObj.job_id) ||
      undefined;
    const status = String(resp.status ?? dataObj?.status ?? '').toLowerCase();

    if (!jobId || (status && TERMINAL_JOB_STATUSES.has(status))) {
      return resp;
    }

    const deadline = Date.now() + Math.max(5_000, this.asyncTimeoutMs);
    const encoded = encodeURIComponent(jobId);
    while (Date.now() < deadline) {
      await sleep(Math.max(10, this.pollIntervalMs));
      const poll = await this.request('GET', `/api/v1/jobs/${encoded}`);
      const pollData =
        poll.data && typeof poll.data === 'object' && !Array.isArray(poll.data)
          ? (poll.data as JsonRecord)
          : undefined;
      const pStatus = String(poll.status ?? pollData?.status ?? '').toLowerCase();
      if (pStatus && TERMINAL_JOB_STATUSES.has(pStatus)) {
        return poll;
      }
    }
    throw new EveryInfraError(`EveryInfra async job '${jobId}' timed out after ${this.asyncTimeoutMs}ms`);
  }

  async callSearch(toolName: string, params: JsonRecord): Promise<JsonRecord> {
    const res = await this.request(
      'POST',
      '/api/v1/search',
      { tool: toolName, params },
      makeIdempotencyKey(),
    );
    return this.maybePoll(res);
  }

  async callData(
    platform: string,
    action: string,
    params: JsonRecord,
    mode?: 'sync' | 'async',
  ): Promise<JsonRecord> {
    const body: JsonRecord = { platform, action, params };
    if (mode) body.mode = mode;
    const res = await this.request('POST', '/api/v1/social', body, makeIdempotencyKey());
    return this.maybePoll(res);
  }

  async listCatalog(platform?: string): Promise<JsonRecord> {
    const qs = platform
      ? `?platform=${encodeURIComponent(platform.trim().toLowerCase())}`
      : '?compact=1';
    return this.request('GET', `/api/v1/social/catalog${qs}`);
  }
}

export function everyinfraSearch(options: EveryInfraOptions = {}) {
  return tool({
    description:
      'Use when you need live web, news, forum, scholar, shopping, places, semantic search, or multi-chain fact verification (crosscheck) via EveryInfra. Pass flat top-level q (search tools), url (read/map/crawl/lens/similar), or target (harvest). For platform-specific social or e-commerce schemas, use everyinfraData instead.',
    inputSchema: z.object({
      tool: z
        .enum(SEARCH_TOOL_NAMES)
        .default('web')
        .describe('One of 17 EveryInfra search tools (default: web).'),
      q: z
        .string()
        .optional()
        .describe('Search query string for web, deep, news, forum, scholar, shopping, places, media, suggest, semantic, or crosscheck.'),
      url: z
        .string()
        .optional()
        .describe('Target webpage or site URL for read, map, crawl, lens, or similar.'),
      target: z
        .string()
        .optional()
        .describe('Target URL or domain for harvest.'),
      num: z
        .number()
        .int()
        .positive()
        .optional()
        .describe('Optional max number of results or pages.'),
      instructions: z
        .string()
        .optional()
        .describe('Optional natural-language page filter for crawl.'),
      params: z
        .record(z.string(), z.unknown())
        .optional()
        .describe('Optional extra tool-specific parameters merged with top-level fields.'),
    }),
    execute: async ({ tool: selectedTool, q, url, target, num, instructions, params }) => {
      const client = new EveryInfraClient(options);
      const t = selectedTool.trim().toLowerCase();
      const merged: JsonRecord = { ...(params ?? {}) };
      if (q !== undefined) {
        if (SEARCH_URL_TOOLS.has(t) && merged.url === undefined) {
          merged.url = q;
        } else if (SEARCH_TARGET_TOOLS.has(t) && merged.target === undefined) {
          merged.target = q;
        } else if (merged.q === undefined) {
          merged.q = q;
        }
      }
      if (url !== undefined && merged.url === undefined) merged.url = url;
      if (target !== undefined && merged.target === undefined) merged.target = target;
      if (num !== undefined && merged.num === undefined) merged.num = num;
      if (instructions !== undefined && merged.instructions === undefined) merged.instructions = instructions;
      return client.callSearch(t, merged);
    },
  });
}

export function everyinfraWebReader(options: EveryInfraOptions = {}) {
  return tool({
    description:
      'Use when you need clean Markdown from a webpage URL (read), a fast site URL list (map), or a multi-page docs crawl (crawl) at $0.69/1K with zero headless browser. Drop-in replacement for Firecrawl v1 HTTP 410 endpoints.',
    inputSchema: z.object({
      url: z.string().url().describe('Target webpage or site root URL.'),
      mode: z
        .enum(['read', 'scrape', 'map', 'crawl'])
        .default('read')
        .describe('Extraction mode: read (or scrape alias), map, or crawl.'),
      num: z
        .number()
        .int()
        .positive()
        .optional()
        .describe('Optional max URLs or pages for map/crawl.'),
      instructions: z
        .string()
        .optional()
        .describe('Optional natural-language filter for crawl.'),
    }),
    execute: async ({ url, mode, num, instructions }) => {
      const client = new EveryInfraClient(options);
      const m = mode === 'scrape' ? 'read' : mode;
      const params: JsonRecord = { url: url.trim() };
      if (num !== undefined && (m === 'map' || m === 'crawl')) params.num = num;
      if (instructions && m === 'crawl') params.instructions = instructions;
      return client.callSearch(m, params);
    },
  });
}

export function everyinfraData(options: EveryInfraOptions = {}) {
  return tool({
    description:
      'Use when you need structured public JSON (posts, profiles, comments, products, reviews, local business listings, or AI citations) from 138 platforms (1,142 APIs) including TikTok, TikTok Shop, YouTube, Xiaohongshu, Douyin, Instagram, Amazon, Shopee, Pinduoduo, 1688, X, Reddit, LinkedIn, Google Maps, and ChatGPT/Perplexity. Pass flat top-level keyword/url/username/product_id/limit. For general web search or URL Markdown reading, use everyinfraSearch or everyinfraWebReader instead.',
    inputSchema: z.object({
      platform: z
        .string()
        .describe('Platform ID from EveryInfra 138-platform catalog (e.g. xiaohongshu, tiktok, youtube, amazon, reddit, google_maps_reviews).'),
      action: z
        .string()
        .describe('Action ID on that platform (e.g. search, profile, comments, reviews, shop_search, business_listings).'),
      keyword: z.string().optional().describe('Top-level search keyword (merged into params.keyword).'),
      url: z.string().optional().describe('Top-level target URL (merged into params.url).'),
      username: z.string().optional().describe('Top-level public handle without @ (merged into params.username).'),
      product_id: z.string().optional().describe('Top-level product ID (merged into params.product_id).'),
      limit: z.number().int().positive().optional().describe('Optional max results (merged into params.limit).'),
      page: z.number().int().positive().optional().describe('Optional page index (merged into params.page).'),
      sort: z.string().optional().describe('Optional sort key supported by the platform.'),
      params: z
        .record(z.string(), z.unknown())
        .optional()
        .describe('Optional extra platform-specific parameters merged with top-level fields.'),
      mode: z
        .enum(['sync', 'async'])
        .optional()
        .describe('Optional execution mode; async jobs are polled automatically.'),
    }),
    execute: async ({
      platform,
      action,
      keyword,
      url,
      username,
      product_id,
      limit,
      page,
      sort,
      params,
      mode,
    }) => {
      const client = new EveryInfraClient(options);
      const merged: JsonRecord = { ...(params ?? {}) };
      const flatEntries: Array<[string, unknown]> = [
        ['keyword', keyword],
        ['url', url],
        ['username', username],
        ['product_id', product_id],
        ['limit', limit],
        ['page', page],
        ['sort', sort],
      ];
      for (const [k, v] of flatEntries) {
        if (v !== undefined && merged[k] === undefined) {
          merged[k] = v;
        }
      }
      return client.callData(platform.trim().toLowerCase(), action.trim(), merged, mode);
    },
  });
}

export function everyinfraVideoTranscript(options: EveryInfraOptions = {}) {
  return tool({
    description:
      'Use when you need platform-native video transcripts or subtitles from a public URL across 9 supported platforms (youtube, tiktok, douyin, bilibili, twitter, reddit, facebook, linkedin, youku). $0.56/1K native captions; $2.50/1K min long-video ASR.',
    inputSchema: z.object({
      platform: z
        .enum([
          'youtube',
          'tiktok',
          'douyin',
          'bilibili',
          'twitter',
          'reddit',
          'facebook',
          'linkedin',
          'youku',
        ])
        .describe('Video platform ID.'),
      url: z.string().url().describe('Full public video or post URL.'),
    }),
    execute: async ({ platform, url }) => {
      const client = new EveryInfraClient(options);
      const action = TRANSCRIPT_PLATFORM_ACTIONS[platform];
      return client.callData(platform, action, { url: url.trim() });
    },
  });
}

export function everyinfraCatalog(options: EveryInfraOptions = {}) {
  return tool({
    description:
      'Use when you need to discover available EveryInfra platforms, exact action names, required parameters, and per-call USD prices before calling everyinfraData.',
    inputSchema: z.object({
      platform: z
        .string()
        .optional()
        .describe('Optional platform ID to inspect its actions and schemas; omit to list all 138 platforms.'),
    }),
    execute: async ({ platform }) => {
      const client = new EveryInfraClient(options);
      return client.listCatalog(platform);
    },
  });
}

/**
 * Create the complete EveryInfra ToolSet ready to pass directly into
 * Vercel AI SDK `generateText` / `streamText`.
 */
export function everyinfraTools(options: EveryInfraOptions = {}) {
  return {
    everyinfraSearch: everyinfraSearch(options),
    everyinfraWebReader: everyinfraWebReader(options),
    everyinfraData: everyinfraData(options),
    everyinfraVideoTranscript: everyinfraVideoTranscript(options),
    everyinfraCatalog: everyinfraCatalog(options),
  };
}
