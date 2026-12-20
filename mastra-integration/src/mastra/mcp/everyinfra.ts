import { MCPClient } from '@mastra/mcp';

export function createEveryInfraMcp(options?: { apiKey?: string; url?: string }) {
  const apiKey = options?.apiKey ?? process.env.EVERYINFRA_API_KEY;
  if (!apiKey) {
    throw new Error('Missing EVERYINFRA_API_KEY (https://everyinfra.com/app?ref=d1-mastra-doc-b1)');
  }
  return new MCPClient({
    servers: {
      everyinfra: {
        url: new URL(options?.url ?? process.env.EVERYINFRA_MCP_URL ?? 'https://api.everyinfra.com/mcp/all'),
        requestInit: {
          headers: {
            Authorization: `Bearer ${apiKey}`,
          },
        },
      },
    },
  });
}
