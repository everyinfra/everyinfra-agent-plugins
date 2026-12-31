#!/usr/bin/env node
// Drop-in Google Custom Search JSON API (customsearch/v1) -> EveryInfra /api/v1/search adapter (Node 18+, zero deps).
import { realpathSync } from "node:fs";
import { pathToFileURL } from "node:url";

const API_URL = "https://api.everyinfra.com/api/v1/search";

function dateRestrictToAfter(expr = "") {
  const m = expr.trim().toLowerCase().match(/^([dwmy])(\d+)$/);
  if (!m) return undefined;
  const mult = { d: 1, w: 7, m: 30, y: 365 }[m[1]];
  return new Date(Date.now() - mult * Number(m[2]) * 86400_000).toISOString().slice(0, 10);
}

export function translateCseParams({ q, site = "", num = 10, start = 1, gl = "", dateRestrict = "", searchType = "", deep = false }) {
  if (searchType.toLowerCase() === "image") {
    return { tool: "media", params: { q, kind: "image", num } };
  }
  if (deep) {
    return { tool: "deep", params: { q: site ? `site:${site} ${q}` : q, num, full: true } };
  }
  const params = { q, num, page: Math.max(1, Math.floor((Math.max(1, start) - 1) / Math.max(1, num)) + 1) };
  if (site) params.site = site;
  if (gl) params.location = gl;
  const after = dateRestrictToAfter(dateRestrict);
  if (after) params.after = after;
  return { tool: "web", params };
}

export async function cseSearch(opts) {
  const payload = translateCseParams(opts);
  if (opts.dryRun) {
    return { dry_run: true, request: payload, items: [{ title: "Dry-run result", link: "https://example.com", snippet: "Translated cleanly without network call.", displayLink: "example.com" }] };
  }
  const key = opts.apiKey || process.env.EVERYINFRA_API_KEY || "";
  if (!key) throw new Error("Set EVERYINFRA_API_KEY (https://everyinfra.com/en/prepaid?ref=d1-cse-dropin-0101)");
  const res = await fetch(API_URL, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json", "User-Agent": "everyinfra-cse-adapter/1.0" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`EveryInfra HTTP ${res.status}: ${await res.text()}`);
  const raw = await res.json();
  const rows = raw.results || raw.data?.results || raw.items || [];
  const items = rows.map((r) => {
    const link = r.url || r.link || "";
    let displayLink = "";
    try { displayLink = new URL(link).hostname; } catch {}
    return { title: r.title || "", link, snippet: r.snippet || r.content || "", displayLink };
  });
  return { searchInformation: { totalResults: String(items.length) }, items, raw };
}

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const args = process.argv.slice(2);
  const val = (f, d) => { const i = args.indexOf(f); return i >= 0 && args[i + 1] ? args[i + 1] : d; };
  const out = await cseSearch({
    q: val("--q", "customsearch v1 shutdown migration"),
    site: val("--site", "github.com"),
    num: Number(val("--num", "10")),
    start: Number(val("--start", "1")),
    gl: val("--gl", "us"),
    dateRestrict: val("--date-restrict", "m1"),
    searchType: val("--search-type", ""),
    deep: args.includes("--deep"),
    dryRun: args.includes("--dry-run"),
  });
  console.log(JSON.stringify(out, null, 2));
}
