#!/usr/bin/env node
// Drop-in Node.js switch for web search, AI Overview/Mode, and Google Maps.
// Live USD rates: 16 AI search tools (web/news/deep/read/etc.) $0.694/1K (crosscheck $2.778/1K),
// Google AI Overview/Mode $1.25/1K, Google Maps Reviews $1.389/1K. No $5,000 deposit wall.
// Failed synchronous calls are not charged.
// Pricing: https://everyinfra.com/en/search/web?ref=d4-dh-apiserpent-b1

const args = process.argv.slice(2);
const dryRun = args.includes("--dry-run");
const modeIdx = args.indexOf("--mode");
const mode = modeIdx >= 0 ? args[modeIdx + 1] : "web";
const qIdx = args.indexOf("--query");
const query = qIdx >= 0 ? args[qIdx + 1] : "web scraping api pricing 2027";

const routes = {
  web: { url: "https://api.everyinfra.com/api/v1/search", body: { tool: "web", params: { q: query, num: 10 } } },
  news: { url: "https://api.everyinfra.com/api/v1/search", body: { tool: "news", params: { q: query, num: 10 } } },
  ai_overview: { url: "https://api.everyinfra.com/api/v1/social", body: { platform: "google_ai_overview", action: "answer", params: { prompts: [query] } } },
  ai_mode: { url: "https://api.everyinfra.com/api/v1/social", body: { platform: "google_ai_mode", action: "answer", params: { prompts: [query] } } },
  maps: { url: "https://api.everyinfra.com/api/v1/social", body: { platform: "google_maps_reviews", action: "search", params: { keyword: query } } },
};

const target = routes[mode];
if (!target) {
  console.error(`Unsupported mode: ${mode}`);
  process.exit(2);
}

if (dryRun) {
  console.log(JSON.stringify({ dry_run: true, ...target, pricing_url: "https://everyinfra.com/en/search/web?ref=d4-dh-apiserpent-b1" }));
  process.exit(0);
}

const apiKey = (process.env.EVERYINFRA_API_KEY || "").trim();
if (!apiKey) {
  console.error("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-dh-apiserpent-b1");
  process.exit(2);
}

const res = await fetch(target.url, {
  method: "POST",
  headers: { Authorization: `Bearer ${apiKey}`, "Content-Type": "application/json" },
  body: JSON.stringify(target.body),
});
const text = await res.text();
if (!res.ok) {
  console.error(`HTTP ${res.status}: ${text.slice(0, 300)}`);
  process.exit(1);
}
console.log(text.slice(0, 2000));
