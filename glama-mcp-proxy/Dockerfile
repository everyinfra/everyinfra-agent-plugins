FROM node:22-alpine

WORKDIR /app
COPY package.json server.mjs ./

ENV EVERYINFRA_MCP_URL="https://api.everyinfra.com/mcp"
ENTRYPOINT ["node", "/app/server.mjs"]
