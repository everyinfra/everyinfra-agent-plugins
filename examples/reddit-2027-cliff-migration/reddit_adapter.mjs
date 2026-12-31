#!/usr/bin/env node
// Drop-in read-only Reddit OAuth/Snoowrap -> EveryInfra /api/v1/social adapter (Node 18+, zero deps).
import { randomUUID } from "node:crypto";
import { realpathSync } from "node:fs";
import { pathToFileURL } from "node:url";

const API_URL = "https://api.everyinfra.com/api/v1/social";
const HIGH_COST_ACTIONS = { user_comments: 32.403, painpoint: 72.0 };

export function buildRedditRequest(action, params, { maxCostUsd = 0.005, allowHighCost = false } = {}) {
  if (action in HIGH_COST_ACTIONS && !allowHighCost) {
    throw new Error(`Blocked high-cost action '${action}' ($${HIGH_COST_ACTIONS[action].toFixed(2)}/1K). Pass allowHighCost: true to opt in.`);
  }
  const body = { platform: "reddit", action, params };
  if (maxCostUsd !== null && maxCostUsd !== undefined) body.max_cost_usd = maxCostUsd;
  return body;
}

export async function callReddit(action, params, { apiKey = "", maxCostUsd = 0.005, allowHighCost = false, dryRun = false } = {}) {
  const body = buildRedditRequest(action, params, { maxCostUsd, allowHighCost });
  if (dryRun) return { dry_run: true, endpoint: API_URL, request: body };
  const key = apiKey || process.env.EVERYINFRA_API_KEY || "";
  if (!key) throw new Error("Set EVERYINFRA_API_KEY (https://everyinfra.com/en/prepaid?ref=d1-rdt-mig)");
  const res = await fetch(API_URL, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${key}`,
      "Content-Type": "application/json",
      "Idempotency-Key": randomUUID(),
      "User-Agent": "everyinfra-reddit-adapter/1.0",
    },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`EveryInfra HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

export const reddit = {
  subredditPosts: (subreddit, opts) => callReddit("subreddit_posts", { subreddit }, opts),
  search: (keyword, opts) => callReddit("search", { keyword }, opts),
  postDetail: (url, opts) => callReddit("post_detail", { url }, opts),
  comments: (url, opts) => callReddit("comments", { url }, opts),
  profile: (username, opts) => callReddit("profile", { username }, opts),
  userPosts: (username, opts) => callReddit("user_posts", { username }, opts),
  postTranscript: (url, opts) => callReddit("post_transcript", { url }, opts),
};

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const args = process.argv.slice(2);
  const val = (f, d = "") => { const i = args.indexOf(f); return i >= 0 && args[i + 1] ? args[i + 1] : d; };
  const action = val("--action", "subreddit_posts");
  const params = {};
  if (val("--subreddit") || action.startsWith("subreddit")) params.subreddit = val("--subreddit", "LocalLLaMA");
  if (val("--keyword")) params.keyword = val("--keyword");
  if (val("--url")) params.url = val("--url");
  if (val("--username")) params.username = val("--username");
  console.log(JSON.stringify(await callReddit(action, params, { dryRun: args.includes("--dry-run") }), null, 2));
}
