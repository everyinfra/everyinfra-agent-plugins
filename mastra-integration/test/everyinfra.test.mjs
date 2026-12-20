import assert from 'node:assert/strict';
import test from 'node:test';
import {
  buildTranscriptRequest,
  callEveryInfraGateway,
  TRANSCRIPT_ACTIONS,
} from '../src/mastra/tools/everyinfra.ts';

test('maps all 9 video transcript platforms cleanly without generic /api/v1/transcript', () => {
  assert.equal(Object.keys(TRANSCRIPT_ACTIONS).length, 9);
  assert.deepEqual(buildTranscriptRequest('bilibili', 'https://b23.tv/x'), {
    platform: 'bilibili',
    action: 'subtitles',
    params: { url: 'https://b23.tv/x' },
  });
  assert.deepEqual(buildTranscriptRequest('youtube', 'https://youtu.be/abc'), {
    platform: 'youtube',
    action: 'transcript',
    params: { url: 'https://youtu.be/abc' },
  });
});

test('sends Bearer auth, Idempotency-Key & valid JSON for Pinduoduo search/shop_products and Web Search', async () => {
  const captured = [];
  const fakeFetch = async (url, init) => {
    captured.push({ url, headers: init.headers, body: JSON.parse(init.body) });
    return { ok: true, status: 200, json: async () => ({ status: 'succeeded' }), text: async () => '' };
  };
  await callEveryInfraGateway(
    '/api/v1/social',
    { platform: 'pinduoduo', action: 'shop_products', params: { shop_id: '123' } },
    { apiKey: 'test_key', fetchImpl: fakeFetch },
  );
  await callEveryInfraGateway(
    '/api/v1/search',
    { tool: 'crosscheck', params: { claim: 'test' } },
    { apiKey: 'test_key', fetchImpl: fakeFetch },
  );
  assert.equal(captured.length, 2);
  assert.equal(captured[0].url, 'https://api.everyinfra.com/api/v1/social');
  assert.equal(captured[0].headers.Authorization, 'Bearer test_key');
  assert.ok(captured[0].headers['Idempotency-Key'].startsWith('mastra-'));
  assert.equal(captured[0].body.action, 'shop_products');
  assert.equal(captured[1].url, 'https://api.everyinfra.com/api/v1/search');
  assert.equal(captured[1].body.tool, 'crosscheck');
});
