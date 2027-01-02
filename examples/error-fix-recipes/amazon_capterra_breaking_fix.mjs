#!/usr/bin/env node
// Drop-in Node.js fix for Amazon regional (JP/ES/IT/US) & Capterra parser/anti-bot breaking changes.
// Live USD rates: Amazon search $2.24/1K, Amazon reviews/profile/bestsellers $1.39/1K,
// Capterra reviews/category $1.39/1K. Failed synchronous calls are not charged.
// Amazon API: https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1
// Capterra API: https://everyinfra.com/en/capterra-api?ref=d1-rad-amzcap-b1

const args = process.argv.slice(2);
const dryRun = args.includes("--dry-run");
const getArg = (flag, fallback) => {
  const i = args.indexOf(flag);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const mode = getArg("--mode", "amazon_search");
const domain = getArg("--domain", "amazon.co.jp");
const target = getArg("--target", "");
const SOCIAL_URL = "https://api.everyinfra.com/api/v1/social";
const PREPAID_URL = "https://everyinfra.com/en/prepaid?ref=d1-rad-amzcap-b1";
const REVIEW_DOMAINS = new Set([
  "amazon.com", "amazon.co.uk", "amazon.de", "amazon.fr", "amazon.it",
  "amazon.es", "amazon.ca", "amazon.com.au", "amazon.in", "amazon.co.jp", "amazon.sg",
]);

if (mode === "amazon_reviews" && !REVIEW_DOMAINS.has(domain)) {
  console.error(`amazon.reviews supports 11 stores only: ${[...REVIEW_DOMAINS].join(", ")} (got ${domain})`);
  process.exit(2);
}

const routes = {
  amazon_search: {
    url: SOCIAL_URL,
    body: { platform: "amazon", action: "search", params: { keyword: target || "wireless earbuds", domain } },
    docs_url: "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
  },
  amazon_reviews: {
    url: SOCIAL_URL,
    body: { platform: "amazon", action: "reviews", params: { url: target || `https://www.${domain}/dp/B0BSHF7WHW`, domain } },
    docs_url: "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
  },
  amazon_profile: {
    url: SOCIAL_URL,
    body: { platform: "amazon", action: "profile", params: { url: target || `https://www.${domain}/dp/B0BSHF7WHW` } },
    docs_url: "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
  },
  amazon_bestsellers: {
    url: SOCIAL_URL,
    body: { platform: "amazon", action: "bestsellers", params: { keyword: target || "electronics" } },
    docs_url: "https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1",
  },
  capterra_reviews: {
    url: SOCIAL_URL,
    body: { platform: "capterra", action: "reviews", params: { company: target || "notion" } },
    docs_url: "https://everyinfra.com/en/capterra-api?ref=d1-rad-amzcap-b1",
  },
  capterra_category: {
    url: SOCIAL_URL,
    body: { platform: "capterra", action: "category", params: { category: target || "crm" } },
    docs_url: "https://everyinfra.com/en/capterra-api?ref=d1-rad-amzcap-b1",
  },
};

const item = routes[mode];
if (!item) {
  console.error(`Unsupported mode: ${mode}`);
  process.exit(2);
}

if (dryRun) {
  console.log(JSON.stringify({ dry_run: true, ...item, prepaid_url: PREPAID_URL }));
  process.exit(0);
}

const apiKey = (process.env.EVERYINFRA_API_KEY || "").trim();
if (!apiKey) {
  console.error(`Set EVERYINFRA_API_KEY first: ${PREPAID_URL}`);
  process.exit(2);
}

const res = await fetch(item.url, {
  method: "POST",
  headers: { Authorization: `Bearer ${apiKey}`, "Content-Type": "application/json" },
  body: JSON.stringify(item.body),
});
const text = await res.text();
if (!res.ok) {
  console.error(`HTTP ${res.status}: ${text.slice(0, 300)}`);
  process.exit(1);
}
console.log(text.slice(0, 2000));
