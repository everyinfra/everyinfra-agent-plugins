import { experimental_createMCPClient as createMCPClient, streamText } from "ai";
import { openai } from "@ai-sdk/openai";
import { buildReddit2027MigrationPrompt, runEveryInfraStream } from "./src/mcp-client.mjs";

const result = await runEveryInfraStream({
  streamText,
  createMCPClient,
  model: openai("gpt-4o-mini"),
  prompt: buildReddit2027MigrationPrompt({
    subreddit: process.env.SUBREDDIT || "webdev",
    keyword: process.env.KEYWORD || "reddit api alternative",
    limit: 15,
  }),
});

for await (const chunk of result.textStream) {
  process.stdout.write(chunk);
}
process.stdout.write("\n");
