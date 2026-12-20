import crypto from 'node:crypto';

export const EVERYINFRA_BASE_URL = 'https://api.everyinfra.com';

export const TRANSCRIPT_ACTIONS = {
  youtube: 'transcript',
  tiktok: 'transcript',
  douyin: 'transcript',
  bilibili: 'subtitles',
  twitter: 'video_transcript',
  reddit: 'post_transcript',
  facebook: 'post_transcript',
  linkedin: 'transcript',
  youku: 'transcript',
} as const;

export type TranscriptPlatform = keyof typeof TRANSCRIPT_ACTIONS;

export interface EveryInfraFetchOptions {
  apiKey?: string;
  baseUrl?: string;
  fetchImpl?: typeof fetch;
}

export async function callEveryInfraGateway(
  path: '/api/v1/social' | '/api/v1/search',
  body: Record<string, unknown>,
  opts: EveryInfraFetchOptions = {},
): Promise<unknown> {
  const key = opts.apiKey ?? process.env.EVERYINFRA_API_KEY;
  if (!key) {
    throw new Error('Missing EVERYINFRA_API_KEY (create one at https://everyinfra.com/app?ref=d1-mastra-doc-b1)');
  }
  const fetchFn = opts.fetchImpl ?? fetch;
  const baseUrl = (opts.baseUrl ?? EVERYINFRA_BASE_URL).replace(/\/$/, '');
  const res = await fetchFn(`${baseUrl}${path}`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${key}`,
      'Content-Type': 'application/json',
      'Idempotency-Key': `mastra-${crypto.randomUUID()}`,
    },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    throw new Error(`EveryInfra HTTP ${res.status}: ${(await res.text()).slice(0, 300)}`);
  }
  return res.json();
}

export function buildTranscriptRequest(platform: TranscriptPlatform, url: string) {
  const action = TRANSCRIPT_ACTIONS[platform];
  if (!action) {
    throw new Error(`Unsupported transcript platform: ${platform}`);
  }
  return { platform, action, params: { url } };
}
