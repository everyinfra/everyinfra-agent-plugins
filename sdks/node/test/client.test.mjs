import test from 'node:test';
import assert from 'node:assert/strict';
import * as sdk from '../dist/index.js';

const { EveryInfra } = sdk;

test('exports contain zero captcha symbols', () => {
  const names = Object.keys(sdk);
  assert.ok(names.includes('EveryInfra'));
  assert.equal(names.filter((n) => /captcha/i.test(n)).length, 0);
});

test('data() lifts max_cost_usd, preferLatencyUnderMs, requireFields to top-level body outside params', async () => {
  let captured = null;
  const mockFetch = async (url, init) => {
    captured = { url: String(url), method: init.method, headers: init.headers, body: JSON.parse(init.body) };
    return new Response(JSON.stringify({ ok: true, data: [{ id: '1' }], billing: { charged_usd: 0.001389 } }), {
      status: 200,
      headers: { 'content-type': 'application/json' },
    });
  };
  const client = new EveryInfra('ei_test_key', { fetch: mockFetch });
  const res = await client.data('douyin', 'followers_list', { user_id: 'abc' }, {
    max_cost_usd: 0.003,
    preferLatencyUnderMs: 2500,
    requireFields: ['title', 'author.name'],
  });
  assert.equal(res.ok, true);
  assert.equal(captured.body.platform, 'douyin');
  assert.equal(captured.body.action, 'followers_list');
  assert.deepEqual(captured.body.params, { user_id: 'abc' });
  assert.equal(captured.body.max_cost_usd, 0.003);
  assert.equal(captured.body.preferLatencyUnderMs, 2500);
  assert.deepEqual(captured.body.requireFields, ['title', 'author.name']);
  assert.equal('max_cost_usd' in captured.body.params, false);
});

test('422 max_cost_exceeded surfaces error without retrying', async () => {
  let calls = 0;
  const mockFetch = async () => {
    calls += 1;
    return new Response(JSON.stringify({ error: { code: 'max_cost_exceeded', message: 'Estimated $0.004167 exceeds max_cost_usd $0.003' } }), {
      status: 422,
      headers: { 'content-type': 'application/json' },
    });
  };
  const client = new EveryInfra('ei_test_key', { fetch: mockFetch });
  await assert.rejects(
    () => client.data('douyin', 'followers_list', { pages: 3 }, { max_cost_usd: 0.003 }),
    (err) => err && (err.status === 422 || /max_cost_exceeded|422/i.test(String(err.message || err.code || err)))
  );
  assert.equal(calls, 1);
});

test('503 retries cleanly and succeeds on retry', async () => {
  let calls = 0;
  const mockFetch = async () => {
    calls += 1;
    if (calls === 1) {
      return new Response(JSON.stringify({ error: { code: 'upstream_error', message: 'temp' } }), { status: 503, headers: { 'content-type': 'application/json' } });
    }
    return new Response(JSON.stringify({ ok: true, data: [] }), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const client = new EveryInfra('ei_test_key', { fetch: mockFetch, retries: 2 });
  const res = await client.data('google_jobs', 'search', { query: 'engineer' });
  assert.equal(res.ok, true);
  assert.equal(calls, 2);
});

test('search() calls /api/v1/search with top-level tool and params', async () => {
  let captured = null;
  const mockFetch = async (url, init) => {
    captured = { url: String(url), body: JSON.parse(init.body) };
    return new Response(JSON.stringify({ results: [{ title: 'ok' }] }), {
      status: 200,
      headers: { 'content-type': 'application/json' },
    });
  };
  const client = new EveryInfra('ei_test_key', { fetch: mockFetch });
  const res = await client.search('web', { q: 'everyinfra' });
  assert.ok(captured.url.includes('/api/v1/search'));
  assert.equal(captured.body.tool, 'web');
  assert.equal(res.results[0].title, 'ok');
});
