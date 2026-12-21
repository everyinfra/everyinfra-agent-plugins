export const DEFAULT_BASE_URL = "https://api.everyinfra.com";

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

export interface HandlerOptions {
  apiKey?: string;
  baseUrl?: string;
  fetchImpl?: typeof fetch;
  retryDelaysMs?: number[];
  pollIntervalMs?: number;
  pollTimeoutMs?: number;
}

function json(payload: unknown, status = 200): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
}

async function callEveryInfra(
  method: string,
  path: string,
  body?: Record<string, unknown>,
  opts: HandlerOptions = {},
): Promise<Record<string, unknown>> {
  const apiKey = opts.apiKey ?? process.env.EVERYINFRA_API_KEY ?? "";
  if (!apiKey) {
    throw new Error("Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-next-edge-b1");
  }
  const baseUrl = (opts.baseUrl ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
  const fetchImpl = opts.fetchImpl ?? globalThis.fetch;
  const retryDelays = opts.retryDelaysMs ?? [1000, 3000, 8000];
  const pollIntervalMs = opts.pollIntervalMs ?? 2000;
  const pollTimeoutMs = opts.pollTimeoutMs ?? 45_000;

  const send = async (m: string, p: string, b?: Record<string, unknown>, idem?: string) => {
    const headers: Record<string, string> = {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
      "User-Agent": "everyinfra-nextjs-starter/0.1.0",
    };
    if (idem) headers["Idempotency-Key"] = idem;

    let lastErr: unknown;
    for (let attempt = 0; attempt <= retryDelays.length; attempt++) {
      try {
        const res = await fetchImpl(`${baseUrl}${p}`, {
          method: m,
          headers,
          body: b ? JSON.stringify(b) : undefined,
        });
        if (RETRYABLE_STATUSES.has(res.status) && attempt < retryDelays.length) {
          await new Promise((r) => setTimeout(r, retryDelays[attempt]));
          continue;
        }
        const text = await res.text();
        if (!res.ok) {
          throw new Error(`EveryInfra HTTP ${res.status}: ${text.slice(0, 300)}`);
        }
        return text.trim() ? (JSON.parse(text) as Record<string, unknown>) : {};
      } catch (err) {
        lastErr = err;
        if (attempt < retryDelays.length && !(err instanceof Error && err.message.startsWith("EveryInfra HTTP 4"))) {
          await new Promise((r) => setTimeout(r, retryDelays[attempt]));
          continue;
        }
        throw err;
      }
    }
    throw lastErr;
  };

  const idem = method.toUpperCase() === "POST" ? `nxt-${crypto.randomUUID().replace(/-/g, "").slice(0, 16)}` : undefined;
  const initial = await send(method, path, body, idem);
  const dataObj = initial.data as Record<string, unknown> | undefined;
  const jobId = (initial.job_id ?? dataObj?.job_id) as string | undefined;
  const status = String(initial.status ?? dataObj?.status ?? "").toLowerCase();
  if (jobId && (!status || IN_PROGRESS_STATUSES.has(status))) {
    const deadline = Date.now() + pollTimeoutMs;
    while (Date.now() < deadline) {
      await new Promise((r) => setTimeout(r, pollIntervalMs));
      const poll = await send("GET", `/api/v1/jobs/${encodeURIComponent(jobId)}`);
      const pData = poll.data as Record<string, unknown> | undefined;
      const pStatus = String(poll.status ?? pData?.status ?? "").toLowerCase();
      if (pStatus && !IN_PROGRESS_STATUSES.has(pStatus)) return poll;
    }
    throw new Error(`EveryInfra async job '${jobId}' timed out`);
  }
  return initial;
}

/** Drop-in Next.js App Router GET handler for /api/everyinfra/search (optional ?format=cse) */
export function createSearchRoute(opts: HandlerOptions = {}) {
  return async function GET(request: Request): Promise<Response> {
    const url = new URL(request.url);
    const q = (url.searchParams.get("q") ?? "").trim();
    if (!q) return json({ error: "Missing query parameter 'q'" }, 400);
    const tool = url.searchParams.get("tool") ?? "web";
    const num = Number(url.searchParams.get("num") ?? "10");
    try {
      const raw = await callEveryInfra("POST", "/api/v1/search", { tool, params: { q, num } }, opts);
      if (url.searchParams.get("format") === "cse") {
        const data = (raw.data as Record<string, unknown> | undefined) ?? raw;
        const rows = (data.results ?? data.items ?? []) as Array<Record<string, unknown>>;
        return json({
          kind: "customsearch#search",
          items: rows.map((r) => ({
            title: String(r.title ?? ""),
            link: String(r.url ?? r.link ?? ""),
            snippet: String(r.snippet ?? r.description ?? ""),
          })),
        });
      }
      return json(raw);
    } catch (err) {
      return json({ error: err instanceof Error ? err.message : String(err) }, 502);
    }
  };
}

/** Drop-in Next.js App Router GET handler for /api/everyinfra/x (TwitterAPI.io HTTP 410 drop-in) */
export function createXRoute(opts: HandlerOptions = {}) {
  return async function GET(request: Request): Promise<Response> {
    const url = new URL(request.url);
    const username = (url.searchParams.get("username") ?? "").replace(/^@/, "").trim();
    const keyword = (url.searchParams.get("keyword") ?? "").trim();
    if (!username && !keyword) return json({ error: "Provide 'keyword' or 'username'" }, 400);
    const payload = username
      ? { platform: "twitter", action: "user_posts", params: { username } }
      : { platform: "twitter", action: "search", params: { keyword } };
    try {
      return json(await callEveryInfra("POST", "/api/v1/social", payload, opts));
    } catch (err) {
      return json({ error: err instanceof Error ? err.message : String(err) }, 502);
    }
  };
}

/** Drop-in Next.js App Router POST handler for /api/everyinfra/read (read / map / crawl) */
export function createWebReaderRoute(opts: HandlerOptions = {}) {
  return async function POST(request: Request): Promise<Response> {
    const body = (await request.json().catch(() => ({}))) as Record<string, unknown>;
    const targetUrl = String(body.url ?? "").trim();
    if (!targetUrl) return json({ error: "Missing JSON field 'url'" }, 400);
    const mode = String(body.mode ?? "read");
    const paramKey = mode === "crawl" ? "target" : "url";
    try {
      return json(await callEveryInfra("POST", "/api/v1/search", { tool: mode, params: { [paramKey]: targetUrl } }, opts));
    } catch (err) {
      return json({ error: err instanceof Error ? err.message : String(err) }, 502);
    }
  };
}

/** Drop-in Next.js App Router GET handler for /api/everyinfra/transcript (9 vertical video platforms) */
export function createTranscriptRoute(opts: HandlerOptions = {}) {
  return async function GET(request: Request): Promise<Response> {
    const url = new URL(request.url);
    const plat = (url.searchParams.get("platform") ?? "").trim().toLowerCase();
    const videoUrl = (url.searchParams.get("url") ?? "").trim();
    const action = TRANSCRIPT_ACTIONS[plat];
    if (!action) {
      return json(
        { error: `Unsupported transcript platform '${plat}'. Supported: ${Object.keys(TRANSCRIPT_ACTIONS).sort().join(", ")}` },
        400,
      );
    }
    if (!videoUrl) return json({ error: "Missing query parameter 'url'" }, 400);
    try {
      return json(await callEveryInfra("POST", "/api/v1/social", { platform: plat, action, params: { url: videoUrl } }, opts));
    } catch (err) {
      return json({ error: err instanceof Error ? err.message : String(err) }, 502);
    }
  };
}
