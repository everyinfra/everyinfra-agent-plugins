export interface EveryInfraRequestOptions {
  apiKey?: string;
  baseUrl?: string;
  fetch?: typeof globalThis.fetch;
  idempotencyKey?: string;
  maxCostUsd?: number;
  preferLatencyUnderMs?: number;
  requireFields?: string[];
}

export interface SerpApiParams {
  q?: string;
  query?: string;
  engine?: "google" | "google_news" | "google_images" | "google_scholar" | "google_maps" | "google_shopping";
  gl?: string;
  hl?: string;
  num?: number;
  location?: string;
}

export type TwitterApi410Route =
  | "/twitter/tweet/advanced_search"
  | "/twitter/user/info"
  | "/twitter/user/last_tweets"
  | "/twitter/tweet/replies";

export type XiaohongshuAction = "search" | "note_detail" | "comments" | "comments_batch" | "transcript";

export declare function buildSerpApiPayload(serpParams: SerpApiParams): {
  tool: string;
  params: Record<string, unknown>;
};
export declare function migrateSerpApiQuery(
  serpParams: SerpApiParams,
  options?: EveryInfraRequestOptions
): Promise<unknown>;

export declare function buildTwitter410Payload(
  legacyRoute: TwitterApi410Route,
  legacyParams?: Record<string, unknown>,
  options?: EveryInfraRequestOptions
): Record<string, unknown>;
export declare function migrateTwitterApi410(
  legacyRoute: TwitterApi410Route,
  legacyParams?: Record<string, unknown>,
  options?: EveryInfraRequestOptions
): Promise<unknown>;

export declare function buildXiaohongshuPayload(
  action: XiaohongshuAction,
  params?: Record<string, unknown>,
  options?: EveryInfraRequestOptions
): Record<string, unknown>;
export declare function xiaohongshuAgentPipeline(
  action: XiaohongshuAction,
  params?: Record<string, unknown>,
  options?: EveryInfraRequestOptions
): Promise<unknown>;

export declare function buildVercelAiTools(options?: EveryInfraRequestOptions): Record<
  string,
  {
    description: string;
    parameters: Record<string, unknown>;
    execute: (args: Record<string, unknown>) => Promise<unknown>;
  }
>;

export declare function buildOpenAiAgentTools(options?: EveryInfraRequestOptions): Array<{
  type: "function";
  name: string;
  description: string;
  parameters: Record<string, unknown>;
  execute: (args: Record<string, unknown>) => Promise<unknown>;
}>;
