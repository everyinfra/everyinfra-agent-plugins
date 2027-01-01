export declare const DEFAULT_BASE_URL: "https://api.everyinfra.com";
export declare const CHINA_DIRECT_BASE_URL: "https://api-cn.everyinfra.com";

export type EveryInfraMcpToolName =
  | "everyinfra_list_capabilities"
  | "everyinfra_call_api"
  | "everyinfra_get_job"
  | "everyinfra_chat"
  | "everyinfra_search"
  | "everyinfra_get_account"
  | "everyinfra_list_requests"
  | "everyinfra_get_topup_link"
  | "everyinfra_create_ticket"
  | "everyinfra_get_ticket";

export declare const EVERYINFRA_MCP_TOOLS_10: readonly EveryInfraMcpToolName[];

export interface EveryInfraMcpClientOptions {
  apiKey?: string;
  baseUrl?: string;
  fetch?: typeof globalThis.fetch;
}

export interface EveryInfraMcpClient {
  readonly endpoint: string;
  listTools(): Promise<Array<{ name: string; description?: string; inputSchema?: Record<string, unknown> }>>;
  callTool(name: EveryInfraMcpToolName, args?: Record<string, unknown>): Promise<unknown>;
}

export declare function createEveryInfraMcpClient(
  options?: EveryInfraMcpClientOptions
): EveryInfraMcpClient;
