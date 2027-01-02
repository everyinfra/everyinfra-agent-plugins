#!/usr/bin/env node
// Drop-in Node.js fix for Weibo & Zhihu anti-bot degradation / latency spikes (zero cookies).
// Live USD rates: Weibo trending/comments/profile $0.56/1K, search/post_detail $0.81/1K;
// Zhihu content_detail/content_comments/profile $0.56/1K, search $0.79/1K, hot_list $0.81/1K.
// Failed synchronous calls are not charged.
// Weibo Pricing: https://everyinfra.com/weibo-api/pricing?ref=d1-rad-wbzh-b1
// Zhihu Pricing: https://everyinfra.com/zhihu-api/pricing?ref=d1-rad-wbzh-b1

const args = process.argv.slice(2);
const dryRun = args.includes("--dry-run");
const getArg = (flag, fallback) => {
  const i = args.indexOf(flag);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const mode = getArg("--mode", "weibo_search");
const target = getArg("--target", "");
const SOCIAL_URL = "https://api.everyinfra.com/api/v1/social";
const PREPAID_URL = "https://everyinfra.com/prepaid?ref=d1-rad-wbzh-b1";
const WB_PRICING = "https://everyinfra.com/weibo-api/pricing?ref=d1-rad-wbzh-b1";
const ZH_PRICING = "https://everyinfra.com/zhihu-api/pricing?ref=d1-rad-wbzh-b1";

const routes = {
  weibo_search: { url: SOCIAL_URL, body: { platform: "weibo", action: "search", params: { keyword: target || "人工智能" } }, pricing_url: WB_PRICING },
  weibo_trending: { url: SOCIAL_URL, body: { platform: "weibo", action: "trending", params: {} }, pricing_url: WB_PRICING },
  weibo_post: { url: SOCIAL_URL, body: { platform: "weibo", action: "post_detail", params: { url: target || "https://weibo.com/1642591402/O9x0Example" } }, pricing_url: WB_PRICING },
  weibo_comments: { url: SOCIAL_URL, body: { platform: "weibo", action: "comments", params: { url: target || "https://weibo.com/1642591402/O9x0Example" } }, pricing_url: WB_PRICING },
  weibo_profile: { url: SOCIAL_URL, body: { platform: "weibo", action: "profile", params: { user_id: target || "1642591402" } }, pricing_url: WB_PRICING },
  zhihu_search: { url: SOCIAL_URL, body: { platform: "zhihu", action: "search", params: { keyword: target || "大模型" } }, pricing_url: ZH_PRICING },
  zhihu_hot: { url: SOCIAL_URL, body: { platform: "zhihu", action: "hot_list", params: {} }, pricing_url: ZH_PRICING },
  zhihu_detail: { url: SOCIAL_URL, body: { platform: "zhihu", action: "content_detail", params: { url: target || "https://www.zhihu.com/question/19550225" } }, pricing_url: ZH_PRICING },
  zhihu_comments: { url: SOCIAL_URL, body: { platform: "zhihu", action: "content_comments", params: { url: target || "https://www.zhihu.com/question/19550225" } }, pricing_url: ZH_PRICING },
  zhihu_profile: { url: SOCIAL_URL, body: { platform: "zhihu", action: "profile", params: { url: target || "https://www.zhihu.com/people/zhihuadmin" } }, pricing_url: ZH_PRICING },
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
