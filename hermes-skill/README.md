# Open Skill.md Kit for Hermes, Claude Code, Cursor & Codex (`everyinfra`)

Drop-in Open `SKILL.md` + zero-dependency Python migration CLI for **Hermes Agent**, **Claude Code**, **Cursor**, and **OpenAI Codex** connecting coding agents to **156 platforms (1,595 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`), **31 live X/Twitter endpoints** (`$0.56–$0.79/1K`), and **9 per-platform video transcript endpoints** (`$0.56/1K` captions; `$2.50/1K min` long-video ASR).

Billed pay-as-you-go in USD from `$0.56/1K` with per-key USD spend caps and RPM limits — zero monthly fees, zero local Chrome/cookies.

## One-Command Install

```bash
# Universal skills.sh installer
npx -y skills add everyinfra/everyinfra-agent-plugins

# Or install the Open Skill.md into Hermes / Claude Code / Cursor / Codex:
bash hermes-skill/install.sh
```

## Zero-Dependency Migration Helper CLI

Translate retired `TwitterAPI.io` (`HTTP 410`), `Google Custom Search JSON API` (Jan 1, 2027 EOL), or `Firecrawl v1` (`HTTP 410`) requests into EveryInfra payloads or execute them directly:

```bash
python3 hermes-skill/everyinfra_migrate.py translate twitter-search --query "AI agents"
python3 hermes-skill/everyinfra_migrate.py translate google-cse --query "structured web data API" --num 10
python3 hermes-skill/everyinfra_migrate.py translate firecrawl-scrape --url "https://everyinfra.com/en/docs"
```

## Run Unit Tests

```bash
python3 -m unittest -v hermes-skill/test_everyinfra_migrate.py
```

## Links

- Open Skill Source: [`plugins/everyinfra/skills/open-skill-hermes-migration/SKILL.md`](../plugins/everyinfra/skills/open-skill-hermes-migration/SKILL.md)
- API Docs: https://everyinfra.com/en/docs?ref=d1-hermes-skill-b1
- Twitter / X API Reference (31 endpoints): https://everyinfra.com/en/twitter-api?ref=d1-hermes-skill-b1
- Console & API Keys: https://everyinfra.com/app?ref=d1-hermes-skill-b1
