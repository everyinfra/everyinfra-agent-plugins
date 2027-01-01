/**
 * High-conversion TypeScript/Node.js migration adapters for EveryInfra:
 * - SerpApi -> POST /api/v1/search (17 live AI search tools)
 * - TwitterAPI.io HTTP 410 -> POST /api/v1/social (platform: "twitter")
 * - Xiaohongshu (RedNote) -> POST /api/v1/social (platform: "xiaohongshu", 23 sync APIs)
 * - Ready-to-wire tool bundles for Vercel AI SDK & OpenAI Agents SDK
 *
 * Failed synchronous calls are not charged. Pure pay-as-you-go USD.
 */

import crypto from "node:crypto";
import { DEFAULT_BASE_URL } from "./mcp-client.mjs";

const SERP_ENGINE_TO_TOOL = Object.freeze({
  google: "web",
  google_news: "news",
  google_images: "images",
  google_scholar: "scholar",
  google_maps: "places",
  google_shopping: "shopping",
});

const TWITTERAPI_410_ROUTE_MAP = Object.freeze({
  "/twitter/tweet/advanced_search": "search",
  "/twitter/user/info": "user_info",
  "/twitter/user/last_tweets": "user_tweets",
  "/twitter/tweet/replies": "tweet_replies",
});

const XHS_ALLOWED_ACTIONS = Object.freeze([
  "search",
  "note_detail",
  "comments",
  "comments_batch",
  "transcript",
]);

function resolveConfig(options = {}) {
  const baseUrl = String(options.baseUrl || process.env.EVERYINFRA_BASE_URL || DEFAULT_BASE_URL).replace(/\/+$/, "");
  const apiKey = options.apiKey ?? process.env.EVERYINFRA_API_KEY ?? "";
  const fetchImpl = options.fetch ?? globalThis.fetch;
  if (!apiKey) {
    throw new Error("EVERYINFRA_API_KEY is required (https://everyinfra.com/app?ref=d1-ts-mig-0102)");
  }
  return { baseUrl, apiKey, fetchImpl };
}

async function postJson(path, body, options = {}) {
  const { baseUrl, apiKey, fetchImpl } = resolveConfig(options);
  const res = await fetchImpl(`${baseUrl}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
      "Idempotency-Key": options.idempotencyKey || crypto.randomUUID(),
    },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`EveryInfra ${path} HTTP ${res.status}: ${errText.slice(0, 300)}`);
  }
  return res.json();
}

export function buildSerpApiPayload(serpParams = {}) {
  const engine = String(serpParams.engine || "google").toLowerCase();
  const tool = SERP_ENGINE_TO_TOOL[engine] || "web";
  const params = {
    query: serpParams.q || serpParams.query || "",
  };
  if (serpParams.num != null) params.num = Number(serpParams.num);
  if (serpParams.gl) params.gl = serpParams.gl;
  if (serpParams.hl) params.hl = serpParams.hl;
  if (serpParams.location) params.location = serpParams.location;
  if (!params.query) {
    throw new Error("SerpApi migration requires `q` or `query`.");
  }
  return { tool, params };
}

export async function migrateSerpApiQuery(serpParams, options = {}) {
  const body = buildSerpApiPayload(serpParams);
  return postJson("/api/v1/search", body, options);
}

export function buildTwitter410Payload(legacyRoute, legacyParams = {}, options = {}) {
  const normalized = "/" + String(legacyRoute || "").replace(/^\/+/, "");
  const action = TWITTERAPI_410_ROUTE_MAP[normalized];
  if (!action) {
    throw new Error(
      `Unsupported TwitterAPI.io route '${legacyRoute}'. Supported: ${Object.keys(TWITTERAPI_410_ROUTE_MAP).join(", ")}`
    );
  }
  const params = { ...legacyParams };
  if (params.userName && !params.username) {
    params.username = params.userName;
    delete params.userName;
  }
  if (params.tweetId && !params.tweet_id) {
    params.tweet_id = params.tweetId;
    delete params.tweetId;
  }
  const body = { platform: "twitter", action, params };
  if (options.maxCostUsd != null) body.max_cost_usd = Number(options.maxCostUsd);
  if (options.preferLatencyUnderMs != null) body.preferLatencyUnderMs = Number(options.preferLatencyUnderMs);
  if (options.requireFields) body.requireFields = options.requireFields;
  return body;
}

export async function migrateTwitterApi410(legacyRoute, legacyParams = {}, options = {}) {
  const body = buildTwitter410Payload(legacyRoute, legacyParams, options);
  return postJson("/api/v1/social", body, options);
}

export function buildXiaohongshuPayload(action, params = {}, options = {}) {
  if (!XHS_ALLOWED_ACTIONS.includes(action)) {
    throw new Error(`Unsupported Xiaohongshu action '${action}'. Supported: ${XHS_ALLOWED_ACTIONS.join(", ")}`);
  }
  const body = { platform: "xiaohongshu", action, params: { ...params } };
  if (options.maxCostUsd != null) body.max_cost_usd = Number(options.maxCostUsd);
  if (options.preferLatencyUnderMs != null) body.preferLatencyUnderMs = Number(options.preferLatencyUnderMs);
  if (options.requireFields) body.requireFields = options.requireFields;
  return body;
}

export async function xiaohongshuAgentPipeline(action, params = {}, options = {}) {
  const body = buildXiaohongshuPayload(action, params, options);
  return postJson("/api/v1/social", body, options);
}

export function buildVercelAiTools(options = {}) {
  return {
    everyinfra_serp_search: {
      description:
        "Use when migrating SerpApi queries to live web, news, images, scholar, places, or shopping search via EveryInfra ($0.694/1K standard USD; failed synchronous calls are not charged).",
      parameters: {
        type: "object",
        properties: {
          q: { type: "string", description: "Search query string" },
          engine: { type: "string", enum: Object.keys(SERP_ENGINE_TO_TOOL), default: "google" },
          gl: { type: "string", description: "Country code, e.g. us" },
          hl: { type: "string", description: "Language code, e.g. en" },
          num: { type: "integer", description: "Result count (1-20)" },
        },
        required: ["q"],
      },
      execute: (args) => migrateSerpApiQuery(args, options),
    },
    everyinfra_twitter_410_migration: {
      description:
        "Use when migrating deprecated TwitterAPI.io HTTP 410 calls (advanced_search, user/info, user/last_tweets, tweet/replies) to EveryInfra X/Twitter sync APIs.",
      parameters: {
        type: "object",
        properties: {
          route: { type: "string", enum: Object.keys(TWITTERAPI_410_ROUTE_MAP) },
          params: { type: "object", description: "Query, username, or tweet_id parameters" },
          max_cost_usd: { type: "number", description: "Optional USD budget cap" },
        },
        required: ["route", "params"],
      },
      execute: ({ route, params, max_cost_usd }) =>
        migrateTwitterApi410(route, params, { ...options, maxCostUsd: max_cost_usd }),
    },
    everyinfra_xiaohongshu_pipeline: {
      description:
        "Use when fetching structured Xiaohongshu (RedNote) notes, note details, batch comments, or transcripts with zero cookies/browser via EveryInfra.",
      parameters: {
        type: "object",
        properties: {
          action: { type: "string", enum: [...XHS_ALLOWED_ACTIONS] },
          params: { type: "object", description: "Keyword, note_id, or note_ids parameters" },
          max_cost_usd: { type: "number", description: "Optional USD budget cap" },
        },
        required: ["action", "params"],
      },
      execute: ({ action, params, max_cost_usd }) =>
        xiaohongshuAgentPipeline(action, params, { ...options, maxCostUsd: max_cost_usd }),
    },
  };
}

export function buildOpenAiAgentTools(options = {}) {
  const vercelTools = buildVercelAiTools(options);
  return Object.entries(vercelTools).map(([name, def]) => ({
    type: "function",
    name,
    description: def.description,
    parameters: def.parameters,
    execute: def.execute,
  }));
}
