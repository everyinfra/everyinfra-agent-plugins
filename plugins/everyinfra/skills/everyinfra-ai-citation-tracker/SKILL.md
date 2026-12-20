---
name: everyinfra-ai-citation-tracker
description: Track how ChatGPT, Perplexity, Gemini, Copilot, Google AI Overview, and Google AI Mode answer buyer queries and cite brands using EveryInfra ai_answers/answer. Use for GEO visibility audits, share-of-voice tracking, and citation gap analysis.
---

# EveryInfra AI citation & GEO visibility tracker

Use `everyinfra_call` with platform `ai_answers` and action `answer` to benchmark how major AI answer engines cite your brand versus competitors.

1. Keep each batch within `prompts * engines <= 100` rows (supported engines: `chatgpt`, `gemini`, `google_ai_mode`, `copilot`, `google_ai_overview`, `perplexity`).
2. Always attach an `Idempotency-Key` header (and avoid duplicate resubmissions across UTC 5-minute windows) so retries stay idempotent and reuse the same job.
3. Wait for the async `job_id` to reach a terminal status (typically 1–4 minutes), then inspect each row's `status`, `citations` (position, title, url, domain), and `links`.
4. Separate `ok` rows from `failed` rows (`timeout`, `no_answer`, `blocked`) and report citation share by domain and engine rather than extrapolating from failed rows.
5. Pair citation gaps with `everyinfra_search` (`web` or `crosscheck`) to see which competitor pages the AI engines are actually pulling from.
