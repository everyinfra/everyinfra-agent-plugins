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

export interface WorkerEnv {
  EVERYINFRA_API_KEY?: string;
  EVERYINFRA_BASE_URL?: string;
  EDGE_CLIENT_TOKEN?: string;
}

export interface GatewayOptions {
  fetchImpl?: typeof fetch;
  retryDelaysMs?: number[];
  pollIntervalMs?: number;
  pollTimeoutMs?: number;
}

function jsonResponse(payload: unknown, status = 200): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
      "Access-Control-Allow-Headers": "Authorization, Content-Type",
    },
  });
}

function makeIdempotencyKey(): string {
  return `cfw-${crypto.randomUUID().replace(/-/g, "").slice(0, 16)}`;
}

async function callEveryInfra(
  env: WorkerEnv,
  method: string,
  path: string,
  body?: Record<string, unknown>,
  opts: GatewayOptions = {},
): Promise<Record<string, unknown>> {
  const apiKey = env.EVERYINFRA_API_KEY ?? "";
  if (!apiKey) {
    throw new Error("Missing EVERYINFRA_API_KEY secret. Create one at https://everyinfra.com/app?ref=d1-cf-worker-b1");
  }
  const baseUrl = (env.EVERYINFRA_BASE_URL ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
  const fetchImpl = opts.fetchImpl ?? globalThis.fetch;
  const retryDelays = opts.retryDelaysMs ?? [1000, 3000, 8000];
  const pollIntervalMs = opts.pollIntervalMs ?? 2000;
  const pollTimeoutMs = opts.pollTimeoutMs ?? 45_000;

  const send = async (m: string, p: string, b?: Record<string, unknown>, idem?: string) => {
    const headers: Record<string, string> = {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
      "User-Agent": "everyinfra-cloudflare-worker/0.1.0",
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

  const idem = method.toUpperCase() === "POST" ? makeIdempotencyKey() : undefined;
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

export async function handleRequest(
  request: Request,
  env: WorkerEnv,
  opts: GatewayOptions = {},
): Promise<Response> {
  if (request.method === "OPTIONS") {
    return jsonResponse({ ok: true }, 204);
  }

  const url = new URL(request.url);
  if (url.pathname === "/health") {
    return jsonResponse({ ok: true, service: "everyinfra-cloudflare-worker", version: "0.1.0" });
  }

  if (env.EDGE_CLIENT_TOKEN) {
    const auth = request.headers.get("Authorization") ?? "";
    if (auth !== `Bearer ${env.EDGE_CLIENT_TOKEN}`) {
      return jsonResponse({ error: "Unauthorized" }, 401);
    }
  }

  try {
    // 1. Google Custom Search JSON API (Jan 1, 2027 EOL) drop-in: GET /search?q=...&num=10&format=cse
    if (url.pathname === "/search") {
      const q = url.searchParams.get("q") ?? "";
      if (!q.trim()) return jsonResponse({ error: "Missing query parameter 'q'" }, 400);
      const tool = url.searchParams.get("tool") ?? "web";
      const num = Number(url.searchParams.get("num") ?? "10");
      const raw = await callEveryInfra(env, "POST", "/api/v1/search", { tool, params: { q, num } }, opts);
      if (url.searchParams.get("format") === "cse") {
        const data = (raw.data as Record<string, unknown> | undefined) ?? raw;
        const rows = (data.results ?? data.items ?? []) as Array<Record<string, unknown>>;
        return jsonResponse({
          kind: "customsearch#search",
          items: rows.map((r) => ({
            title: String(r.title ?? ""),
            link: String(r.url ?? r.link ?? ""),
            snippet: String(r.snippet ?? r.description ?? ""),
          })),
        });
      }
      return jsonResponse(raw);
    }

    // 2. TwitterAPI.io HTTP 410 drop-in: GET /x?keyword=... or GET /x?username=...
    if (url.pathname === "/x") {
      const username = (url.searchParams.get("username") ?? "").replace(/^@/, "").trim();
      const keyword = (url.searchParams.get("keyword") ?? "").trim();
      if (!username && !keyword) {
        return jsonResponse({ error: "Provide either 'keyword' or 'username'" }, 400);
      }
      const payload = username
        ? { platform: "twitter", action: "user_posts", params: { username } }
        : { platform: "twitter", action: "search", params: { keyword } };
      return jsonResponse(await callEveryInfra(env, "POST", "/api/v1/social", payload, opts));
    }

    // 3. Firecrawl v1 410 drop-in web reader/map/crawl: POST /read { url, mode }
    if (url.pathname === "/read" && request.method === "POST") {
      const body = (await request.json()) as Record<string, unknown>;
      const targetUrl = String(body.url ?? "").trim();
      if (!targetUrl) return jsonResponse({ error: "Missing JSON field 'url'" }, 400);
      const mode = String(body.mode ?? "read");
      const paramKey = mode === "crawl" ? "target" : "url";
      return jsonResponse(
        await callEveryInfra(env, "POST", "/api/v1/search", { tool: mode, params: { [paramKey]: targetUrl } }, opts),
      );
    }

    // 4. Platform-native 9-platform video transcripts: GET /transcript?platform=youtube&url=...
    if (url.pathname === "/transcript") {
      const plat = (url.searchParams.get("platform") ?? "").trim().toLowerCase();
      const videoUrl = (url.searchParams.get("url") ?? "").trim();
      const action = TRANSCRIPT_ACTIONS[plat];
      if (!action) {
        return jsonResponse(
          { error: `Unsupported transcript platform '${plat}'. Supported: ${Object.keys(TRANSCRIPT_ACTIONS).sort().join(", ")}` },
          400,
        );
      }
      if (!videoUrl) return jsonResponse({ error: "Missing query parameter 'url'" }, 400);
      return jsonResponse(
        await callEveryInfra(env, "POST", "/api/v1/social", { platform: plat, action, params: { url: videoUrl } }, opts),
      );
    }

    // 5. Generic 138-platform structured API proxy: POST /social/:platform/:action
    const match = url.pathname.match(/^\/social\/([a-z0-9_-]+)\/([a-z0-9_-]+)$/i);
    if (match && request.method === "POST") {
      const [, platform, action] = match;
      const params = (await request.json().catch(() => ({}))) as Record<string, unknown>;
      return jsonResponse(
        await callEveryInfra(env, "POST", "/api/v1/social", { platform, action, params }, opts),
      );
    }

    return jsonResponse({ error: "Not found" }, 404);
  } catch (err) {
    return jsonResponse({ error: err instanceof Error ? err.message : String(err) }, 502);
  }
}

export default {
  fetch(request: Request, env: WorkerEnv): Promise<Response> {
    return handleRequest(request, env);
  },
};
