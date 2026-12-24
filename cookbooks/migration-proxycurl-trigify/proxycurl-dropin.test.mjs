import test from "node:test";
import assert from "node:assert/strict";
import {
  ProxycurlCompatClient,
  TrigifySignalMonitor,
  extractLinkedInSlug,
} from "./proxycurl-dropin.mjs";

const makeResp = (status, data) => ({
  status,
  ok: status >= 200 && status < 300,
  json: async () => data,
  text: async () => JSON.stringify(data),
});

test("extractLinkedInSlug normalizes person and company URLs", () => {
  assert.equal(extractLinkedInSlug("https://www.linkedin.com/in/satyanadella/", "in"), "satyanadella");
  assert.equal(extractLinkedInSlug("linkedin.com/company/openai/people/", "company"), "openai");
  assert.equal(extractLinkedInSlug("stripe", "company"), "stripe");
});

test("missing key error surfaces auth.md flywheel", () => {
  assert.throws(() => new ProxycurlCompatClient({ apiKey: "" }), /everyinfra\.com\/auth\.md/);
});

test("ProxycurlCompatClient maps person/company/employees to POST /api/v1/social (offline)", async () => {
  const seen = [];
  const mockFetch = async (url, init) => {
    seen.push({ url, method: init.method, body: JSON.parse(init.body), idem: init.headers["Idempotency-Key"] });
    return makeResp(200, { ok: true, data: { action: JSON.parse(init.body).action } });
  };
  const pc = new ProxycurlCompatClient({ apiKey: "demo-key-offline-mock", fetchImpl: mockFetch, sleepFn: async () => {} });
  const r1 = await pc.getPersonProfile("https://www.linkedin.com/in/satyanadella/");
  const r2 = await pc.getCompanyProfile("https://www.linkedin.com/company/openai/");
  const r3 = await pc.listCompanyEmployees("stripe", { location: "US" });

  assert.equal(r1.data.action, "person_profile");
  assert.equal(r2.data.action, "company_profile");
  assert.equal(r3.data.action, "employees");
  assert.equal(seen[0].url, "https://api.everyinfra.com/api/v1/social");
  assert.deepEqual(seen[0].body.params, { username: "satyanadella", full_profile: true });
  assert.ok(seen[0].idem.startsWith("ei-li-person_profile-"));
});

test("TrigifySignalMonitor polls async job_id for linkedin/comments and retries 503 (offline)", async () => {
  let step = 0;
  const mockFetch = async (url) => {
    step += 1;
    if (step === 1) return makeResp(503, { error: "retry" });
    if (step === 2) return makeResp(202, { status: "queued", job_id: "job_js_99" });
    assert.ok(url.endsWith("/api/v1/jobs/job_js_99"));
    return makeResp(200, { status: "succeeded", job_id: "job_js_99", data: [{ author: "bob" }] });
  };
  const trig = new TrigifySignalMonitor({ apiKey: "demo-key-offline-mock", fetchImpl: mockFetch, sleepFn: async () => {} });
  const out = await trig.getPostComments("https://www.linkedin.com/posts/test-1");
  assert.equal(out.status, "succeeded");
  assert.equal(step, 3);
});
