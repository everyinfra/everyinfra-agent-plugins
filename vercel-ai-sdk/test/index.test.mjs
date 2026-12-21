import assert from 'node:assert/strict';
import test from 'node:test';

import {
  everyinfraCatalog,
  everyinfraData,
  everyinfraSearch,
  everyinfraTools,
  everyinfraVideoTranscript,
  everyinfraWebReader,
  TRANSCRIPT_PLATFORM_ACTIONS,
} from '../dist/index.js';

function jsonResponse(status, payload) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

test('everyinfraTools exposes 5 trigger-first AI SDK tools', () => {
  const tools = everyinfraTools({ apiKey: 'ei_test_key' });
  const names = Object.keys(tools);
  assert.deepEqual(names, [
    'everyinfraSearch',
    'everyinfraWebReader',
    'everyinfraData',
    'everyinfraVideoTranscript',
    'everyinfraCatalog',
  ]);
  for (const [name, t] of Object.entries(tools)) {
    assert.ok(
      typeof t.description === 'string' && t.description.startsWith('Use when '),
      `Expected trigger-first description on ${name}: ${t.description}`,
    );
    assert.ok(t.inputSchema, `Missing inputSchema on ${name}`);
  }
});

test('everyinfraSearch routes q, url, and target strictly per OpenAPI', async () => {
  const calls = [];
  const fetchFn = async (url, init) => {
    calls.push({ url: String(url), headers: init.headers, body: JSON.parse(init.body) });
    return jsonResponse(200, { results: [{ title: 'OK', url: 'https://everyinfra.com/en/docs' }] });
  };

  const search = everyinfraSearch({ apiKey: 'ei_test_key', fetchFn });
  await search.execute({ tool: 'web', q: 'vercel ai sdk', num: 5 }, { toolCallId: '1', messages: [] });
  await search.execute({ tool: 'read', url: 'https://everyinfra.com/en/docs' }, { toolCallId: '2', messages: [] });
  await search.execute({ tool: 'harvest', target: 'https://example.com', num: 3 }, { toolCallId: '3', messages: [] });

  assert.deepEqual(calls[0].body, { tool: 'web', params: { q: 'vercel ai sdk', num: 5 } });
  assert.deepEqual(calls[1].body, { tool: 'read', params: { url: 'https://everyinfra.com/en/docs' } });
  assert.deepEqual(calls[2].body, { tool: 'harvest', params: { target: 'https://example.com', num: 3 } });
  assert.ok(calls[0].headers['Idempotency-Key']);
});

test('everyinfraWebReader supports scrape alias, map, and crawl', async () => {
  const bodies = [];
  const fetchFn = async (_url, init) => {
    bodies.push(JSON.parse(init.body));
    return jsonResponse(200, { results: [{ content: '# Docs' }] });
  };
  const reader = everyinfraWebReader({ apiKey: 'ei_test_key', fetchFn });
  await reader.execute({ url: 'https://everyinfra.com/en/docs', mode: 'scrape' }, { toolCallId: '1', messages: [] });
  await reader.execute(
    { url: 'https://everyinfra.com/en/docs', mode: 'crawl', num: 5, instructions: 'pricing' },
    { toolCallId: '2', messages: [] },
  );

  assert.deepEqual(bodies[0], { tool: 'read', params: { url: 'https://everyinfra.com/en/docs' } });
  assert.deepEqual(bodies[1], {
    tool: 'crawl',
    params: { url: 'https://everyinfra.com/en/docs', num: 5, instructions: 'pricing' },
  });
});

test('everyinfraData flattens top-level params, retries 503, and polls async jobs', async () => {
  let count = 0;
  const seen = [];
  const fetchFn = async (url, init) => {
    count += 1;
    seen.push({ url: String(url), method: init.method, body: init.body ? JSON.parse(init.body) : null });
    if (count === 1) return jsonResponse(503, { detail: 'busy' });
    if (count === 2) return jsonResponse(202, { job_id: 'job_42', status: 'queued' });
    return jsonResponse(200, { job_id: 'job_42', status: 'succeeded', data: [{ title: 'Note 1' }] });
  };

  const dataTool = everyinfraData({
    apiKey: 'ei_test_key',
    fetchFn,
    pollIntervalMs: 10,
    asyncTimeoutMs: 5000,
  });
  const res = await dataTool.execute(
    { platform: 'xiaohongshu', action: 'search', keyword: 'camping', limit: 10 },
    { toolCallId: '1', messages: [] },
  );

  assert.equal(res.status, 'succeeded');
  assert.equal(count, 3);
  assert.deepEqual(seen[0].body, {
    platform: 'xiaohongshu',
    action: 'search',
    params: { keyword: 'camping', limit: 10 },
  });
  assert.ok(seen[2].url.endsWith('/api/v1/jobs/job_42'));
});

test('everyinfraVideoTranscript maps all 9 platforms vertically', async () => {
  assert.equal(Object.keys(TRANSCRIPT_PLATFORM_ACTIONS).length, 9);
  const bodies = [];
  const fetchFn = async (_url, init) => {
    bodies.push(JSON.parse(init.body));
    return jsonResponse(200, { data: { transcript: 'hello world' } });
  };

  const transcript = everyinfraVideoTranscript({ apiKey: 'ei_test_key', fetchFn });
  await transcript.execute(
    { platform: 'bilibili', url: 'https://www.bilibili.com/video/BV1xx' },
    { toolCallId: '1', messages: [] },
  );
  assert.deepEqual(bodies[0], {
    platform: 'bilibili',
    action: 'subtitles',
    params: { url: 'https://www.bilibili.com/video/BV1xx' },
  });
});

test('everyinfraCatalog queries compact and per-platform catalog routes', async () => {
  const urls = [];
  const fetchFn = async (url) => {
    urls.push(String(url));
    return jsonResponse(200, { platforms: ['tiktok', 'xiaohongshu'] });
  };
  const catalog = everyinfraCatalog({ apiKey: 'ei_test_key', fetchFn });
  await catalog.execute({}, { toolCallId: '1', messages: [] });
  await catalog.execute({ platform: 'tiktok' }, { toolCallId: '2', messages: [] });
  assert.ok(urls[0].endsWith('/api/v1/social/catalog?compact=1'));
  assert.ok(urls[1].endsWith('/api/v1/social/catalog?platform=tiktok'));
});
