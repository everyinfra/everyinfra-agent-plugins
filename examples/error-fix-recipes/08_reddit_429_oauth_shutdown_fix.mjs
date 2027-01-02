#!/usr/bin/env node
/**
 * 1-File Recovery Script (Node 18+ built-in fetch, zero deps): Reddit HTTP 429 / OAuth Change & Third-Party Shutdown Recovery
 *
 * Scenario: Managed Reddit subreddit posts, search, and comment trees recovery for apps impacted by OAuth/rate-limit changes or tool shutdowns.
 * Pricing:  $0.56 / 1K Reddit subreddit_posts/post_detail, $0.79 / 1K search/comments (pay-as-you-go USD; failed synchronous calls are not charged)
 * Catalog:  184 platforms / 1,917 data capabilities + 17 AI search tools (EveryInfra LLC)
 *
 * Quick Links:
 *   Instant Prepaid Key (no signup required): https://everyinfra.com/en/prepaid?ref=d4-fix-reddit-429-b1
 *   Transparent USD Pricing:                  https://everyinfra.com/en/pricing?ref=d4-fix-reddit-429-b1
 *   Platform Docs: https://everyinfra.com/en/reddit-api?ref=d4-fix-reddit-429-b1
 */

export const ENDPOINT = "https://api.everyinfra.com/api/v1/social";
export const PRICING_URL = "https://everyinfra.com/en/pricing?ref=d4-fix-reddit-429-b1";
export const PREPAID_URL = "https://everyinfra.com/en/prepaid?ref=d4-fix-reddit-429-b1";
export const REF_CODE = "d4-fix-reddit-429-b1";
export const DEFAULT_PAYLOAD = {
  "platform": "reddit",
  "action": "subreddit_posts",
  "params": {
    "subreddit": "programming"
  }
};

export async function runRecovery(apiKey, payload = DEFAULT_PAYLOAD, timeoutMs = 25000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  const t0 = Date.now();
  try {
    const res = await fetch(ENDPOINT, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey.trim()}`,
        "Content-Type": "application/json",
        "User-Agent": "EveryInfra-Quickstart/1.0",
      },
      body: JSON.stringify(payload),
      signal: ctrl.signal,
    });
    const text = await res.text();
    if (!res.ok) {
      throw new Error(`HTTP ${res.status} (failed synchronous calls are not charged): ${text.slice(0, 300)}`);
    }
    const data = JSON.parse(text);
    data._latency_ms = Date.now() - t0;
    return data;
  } finally {
    clearTimeout(timer);
  }
}

export async function wrapWithRecovery(primaryFn, apiKey, payload = DEFAULT_PAYLOAD) {
  try {
    const out = await primaryFn();
    if (out) return out;
  } catch {
    // Switch cleanly to EveryInfra on HTTP 402/410/429/461 or empty output
  }
  return runRecovery(apiKey, payload);
}

async function main() {
  const args = new Set(process.argv.slice(2));
  if (args.has("--dry-run")) {
    console.log(JSON.stringify({
      endpoint: ENDPOINT,
      payload: DEFAULT_PAYLOAD,
      ref_code: REF_CODE,
      prepaid_url: PREPAID_URL,
      pricing_url: PRICING_URL,
    }, null, 2));
    return;
  }
  const key = (process.env.EVERYINFRA_API_KEY || "").trim();
  if (!key) {
    console.error(`Set EVERYINFRA_API_KEY first.\n  Instant Prepaid Key: ${PREPAID_URL}\n  USD Pricing:         ${PRICING_URL}`);
    process.exit(2);
  }
  const data = await runRecovery(key);
  const items = data.results || data.data || [];
  const ok = Boolean((Array.isArray(items) && items.length > 0) || data.content || data.markdown);
  const out = { ok, latency_ms: data._latency_ms, charged_usd: data.billing?.charged_usd ?? null };
  if (args.has("--verify") && !ok) {
    console.error(JSON.stringify(out));
    process.exit(1);
  }
  console.log(JSON.stringify(out, null, 2));
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((err) => { console.error(err.message); process.exit(1); });
}
