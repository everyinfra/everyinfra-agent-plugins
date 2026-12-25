import { experimental_createMCPClient as createMCPClient, generateText } from "ai";
import { openai } from "@ai-sdk/openai";

const mcp = await createMCPClient({
  transport: { type: "http", url: "https://api.everyinfra.com/mcp", headers: { Authorization: `Bearer ${process.env.EVERYINFRA_API_KEY}` } },
});
try {
  const { text } = await generateText({ model: openai("gpt-4o-mini"), tools: await mcp.tools(), maxSteps: 5, prompt: "Find top 5 Reddit posts in r/SaaS asking for scraping APIs and summarize their pain points." });
  console.log(text);
} finally { await mcp.close(); }
