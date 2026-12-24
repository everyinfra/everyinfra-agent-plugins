/**
 * Zero-dependency Node 18+ ESM drop-in migration adapters for Proxycurl and Trigify
 * backed by EveryInfra's 16/16 live LinkedIn endpoints (POST /api/v1/social).
 */

import crypto from "node:crypto";

export const DEFAULT_BASE_URL = "https://api.everyinfra.com";
export const AUTH_GUIDE_URL = "https://everyinfra.com/auth.md";
export const CATALOG_URL = "https://api.everyinfra.com/api/v1/social/catalog?compact=1";
const RETRYABLE = new Set([429, 502, 503, 504]);
const TERMINAL = new Set(["succeeded", "failed", "cancelled", "canceled", "expired", "refunded"]);

export function extractLinkedInSlug(value, expectedPrefix = "in") {
  const raw = String(value ?? "").trim();
  if (!raw) {
    throw new Error(`Expected a LinkedIn ${expectedPrefix} URL or slug, got empty string.`);
  }
  if (raw.includes("://") || raw.startsWith("linkedin.com") || raw.startsWith("www.linkedin.com")) {
    const parsed = new URL(raw.includes("://") ? raw : `https://${raw}`);
    const parts = parsed.pathname.split("/").filter(Boolean);
    if (parts.length >= 2 && [expectedPrefix.toLowerCase(), "in", "company", "school"].includes(parts[0].toLowerCase())) {
      return parts[1].trim();
    }
    if (parts.length > 0) return parts[parts.length - 1].trim();
  }
  return raw.replace(/^\/+|\/+$/g, "");
}

class EveryInfraLinkedInBase {
  constructor({
    apiKey = process.env.EVERYINFRA_API_KEY,
    baseUrl = DEFAULT_BASE_URL,
    maxRetries = 3,
    pollIntervalMs = 2000,
    pollTimeoutMs = 120000,
    fetchImpl = globalThis.fetch,
    sleepFn = (ms) => new Promise((r) => setTimeout(r, ms)),
  } = {}) {
    this.apiKey = String(apiKey ?? "").trim();
    if (!this.apiKey) {
      throw new Error(
        `Missing EVERYINFRA_API_KEY. Get an instant key or auth guide at ${AUTH_GUIDE_URL} (live catalog: ${CATALOG_URL}).`,
      );
    }
    this.baseUrl = baseUrl.replace(/\/+$/, "");
    this.maxRetries = maxRetries;
    this.pollIntervalMs = pollIntervalMs;
    this.pollTimeoutMs = pollTimeoutMs;
    this.fetchImpl = fetchImpl;
    this.sleepFn = sleepFn;
  }

  async _requestWithRetry(method, path, { body, headers = {} } = {}) {
    const delays = [1000, 2500, 5000];
    for (let attempt = 0; attempt <= this.maxRetries; attempt++) {
      const resp = await this.fetchImpl(`${this.baseUrl}${path}`, {
        method,
        headers: {
          Authorization: `Bearer ${this.apiKey}`,
          "Content-Type": "application/json",
          "User-Agent": "everyinfra-cookbook-proxycurl-trigify-js/1.0",
          ...headers,
        },
        body: body !== undefined ? JSON.stringify(body) : undefined,
      });
      if (RETRYABLE.has(resp.status) && attempt < this.maxRetries) {
        await this.sleepFn(delays[Math.min(attempt, delays.length - 1)]);
        continue;
      }
      if (!resp.ok) {
        throw new Error(`EveryInfra API HTTP ${resp.status}: ${await resp.text()}`);
      }
      return resp.json();
    }
  }

  async _pollJob(jobId) {
    const deadline = Date.now() + Math.max(5000, this.pollTimeoutMs);
    while (Date.now() < deadline) {
      await this.sleepFn(this.pollIntervalMs);
      const job = await this._requestWithRetry("GET", `/api/v1/jobs/${encodeURIComponent(jobId)}`);
      const status = String(job.status ?? job.data?.status ?? "").toLowerCase();
      if (TERMINAL.has(status)) return job;
    }
    throw new Error(`EveryInfra async job ${jobId} timed out after ${this.pollTimeoutMs}ms`);
  }

  async callLinkedIn(action, params = {}, { autoPoll = true } = {}) {
    const clean = Object.fromEntries(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== ""),
    );
    const idemKey = `ei-li-${action}-${crypto.randomBytes(8).toString("hex")}`;
    const res = await this._requestWithRetry("POST", "/api/v1/social", {
      body: { platform: "linkedin", action, params: clean },
      headers: { "Idempotency-Key": idemKey },
    });
    if (autoPoll) {
      const jobId = res.job_id ?? res.data?.job_id;
      const status = String(res.status ?? res.data?.status ?? "").toLowerCase();
      if (typeof jobId === "string" && jobId && !TERMINAL.has(status)) {
        return this._pollJob(jobId);
      }
    }
    return res;
  }
}

export class ProxycurlCompatClient extends EveryInfraLinkedInBase {
  getPersonProfile(urlOrSlug, { fullProfile = true } = {}) {
    return this.callLinkedIn("person_profile", {
      username: extractLinkedInSlug(urlOrSlug, "in"),
      full_profile: fullProfile,
    });
  }

  getCompanyProfile(urlOrSlug) {
    return this.callLinkedIn("company_profile", {
      company: extractLinkedInSlug(urlOrSlug, "company"),
    });
  }

  searchPeople(keyword, { location, pageToken } = {}) {
    return this.callLinkedIn("profile_search", { keyword, location, page_token: pageToken });
  }

  listCompanyEmployees(urlOrSlug, { location, pageToken } = {}) {
    return this.callLinkedIn("employees", {
      company: extractLinkedInSlug(urlOrSlug, "company"),
      location,
      page_token: pageToken,
    });
  }
}

export class TrigifySignalMonitor extends EveryInfraLinkedInBase {
  watchKeywordPosts(keyword, { dateRange = "past_24_hours", sort = "newest", pageToken } = {}) {
    return this.callLinkedIn("search", {
      keyword,
      date_range: dateRange,
      sort,
      page_token: pageToken,
    });
  }

  getPostComments(postUrl, { numComments = 50, sort = "newest" } = {}) {
    return this.callLinkedIn("comments", { url: postUrl, num_comments: numComments, sort });
  }

  watchLinkedInAds({ keyword, advertiser, countries, dateRange, pageToken } = {}) {
    return this.callLinkedIn("ads", {
      keyword,
      advertiser,
      countries,
      date_range: dateRange,
      page_token: pageToken,
    });
  }

  getVideoTranscript(postUrl) {
    return this.callLinkedIn("transcript", { url: postUrl });
  }
}
