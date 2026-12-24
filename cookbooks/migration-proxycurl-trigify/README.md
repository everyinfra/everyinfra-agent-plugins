# Proxycurl & Trigify Drop-In Migration Cookbook (LinkedIn 16/16 Live APIs)

Replace discontinued **Proxycurl** endpoints and high-seat **Trigify** LinkedIn social-listening monitors in under 5 minutes with a single pay-as-you-go Bearer API key (`150+` structured public data platforms / `1,600+` endpoints, **16/16 live LinkedIn endpoints from `$0.56/1K` USD**).

- **Instant no-signup Bearer API key (from `$10 USD`)**: [everyinfra.com/en/prepaid](https://everyinfra.com/en/prepaid?ref=d1-proxycurl-pre-b1)
- **Full LinkedIn API docs & schema**: [everyinfra.com/en/linkedin-api](https://everyinfra.com/en/linkedin-api?ref=d1-proxycurl-b1)
- **Agent self-onboarding (`401` guide)**: [everyinfra.com/auth.md](https://everyinfra.com/auth.md)
- **Live compact catalog (no key)**: [api.everyinfra.com/api/v1/social/catalog?compact=1](https://api.everyinfra.com/api/v1/social/catalog?compact=1)

---

## 30-Second Commercial Workflows (`MM-01` & `MM-02`)

1. **High-Intent B2B Lead Enrichment (`MM-01`)**: Enrich `1,000` public person profiles (`$0.78`) + `1,000` company profiles (`$0.56`) + `1,000` employee rosters (`$0.79`) for **`$2.13` total USD** — zero monthly seat minimums, zero browser cookies, per-key USD spend caps.
2. **Competitor B2B LinkedIn Ad Spy & Executive Buying Signals (`MM-02` / `MM-04`)**: Monitor competitor LinkedIn Ads (`$0.94/1K`), executive/company posts (`$2.32–$4.00/1K`), and high-intent post commenters (`$0.56/1K`) directly into your CRM, Slack, or n8n pipeline.

---

## Legacy Proxycurl & Trigify -> EveryInfra 1:1 Endpoint Map

All calls hit one endpoint: `POST https://api.everyinfra.com/api/v1/social` with `Authorization: Bearer $EVERYINFRA_API_KEY`.

| Legacy Tool / Endpoint | EveryInfra `platform` / `action` | Required Params | Mode | Live USD Price (`/1K`) |
|---|---|---|---|---|
| Proxycurl `GET /api/v2/linkedin` (Person Profile) | `linkedin` / `person_profile` | `username` (slug from `/in/<slug>`) | `sync` | `$0.78` (`$0.000778`) |
| Proxycurl `GET /api/linkedin/company` | `linkedin` / `company_profile` | `company` (slug from `/company/<slug>`) | `sync` | `$0.56` (`$0.000556`) |
| Proxycurl `GET /api/v2/search/person` | `linkedin` / `profile_search` | `keyword` (opt: `location`, `page_token`) | `sync` | `$0.56` (`$0.000556`) |
| Proxycurl `GET /api/linkedin/company/employees/` | `linkedin` / `employees` | `company` (opt: `location`, `page_token`) | `sync` | `$0.79` (`$0.000792`) |
| Proxycurl `GET /api/v2/search/company` | `linkedin` / `company_search` | `keyword` | `sync` | `$4.00` (`$0.004000`) |
| Proxycurl `GET /api/v2/linkedin/company/job` | `linkedin` / `jobs` & `job_detail` | `keyword` / `url` | `sync` | `$0.56` / `$1.19` |
| Trigify Keyword Post Monitor | `linkedin` / `search` | `keyword` (opt: `date_range`, `sort`) | `sync` | `$12.00` (`$0.012000`) |
| Trigify Executive / Influencer Feed | `linkedin` / `person_posts` | `username` (opt: `page_token`) | `sync` | `$4.00` (`$0.004000`) |
| Trigify Company Page Monitor | `linkedin` / `company_posts` | `company` (opt: `page_token`) | `sync` | `$2.32` (`$0.002319`) |
| Trigify High-Intent Commenter Trigger | `linkedin` / `comments` | `url` (opt: `num_comments`, `sort`) | `async` | `$0.56` (`$0.000556`) |
| Trigify Post & Follower Metrics | `linkedin` / `post_detail` & `followers` | `url` / `username` | `sync` | `$0.79` / `$0.56` |
| B2B Competitor LinkedIn Ad Spy (`MM-02`) | `linkedin` / `ads` & `ad_detail` | opt: `keyword`, `advertiser`, `countries` / `url` | `sync` | `$0.94` / `$0.96` |
| LinkedIn Video Captions (`MM-04`) | `linkedin` / `transcript` | `url` | `sync` | `$0.56` (`$0.000556`) |

---

## Quick Start (Python)

```python
from proxycurl_dropin import ProxycurlCompatClient, TrigifySignalMonitor

# Proxycurl drop-in: accepts full LinkedIn URLs or bare slugs
pc = ProxycurlCompatClient()  # reads EVERYINFRA_API_KEY
person = pc.get_person_profile("https://www.linkedin.com/in/satyanadella/")
company = pc.get_company_profile("https://www.linkedin.com/company/openai/")
leads = pc.search_people("VP of Engineering", location="San Francisco")
roster = pc.list_company_employees("https://www.linkedin.com/company/stripe/", location="United States")

# Trigify drop-in: buying-intent posts, commenters (auto-polls async job_id), and competitor ads
trig = TrigifySignalMonitor()
posts = trig.watch_keyword_posts("looking for web scraping api", date_range="past_24_hours")
commenters = trig.get_post_comments("https://www.linkedin.com/posts/example-123")
ads = trig.watch_linkedin_ads(keyword="AI workflow", countries="US")
```

## Quick Start (Node.js 18+ / TypeScript — Zero Dependencies)

```js
import { ProxycurlCompatClient, TrigifySignalMonitor } from "./proxycurl-dropin.mjs";

const pc = new ProxycurlCompatClient(); // reads EVERYINFRA_API_KEY
const person = await pc.getPersonProfile("https://www.linkedin.com/in/satyanadella/");
const company = await pc.getCompanyProfile("https://www.linkedin.com/company/openai/");

const trig = new TrigifySignalMonitor();
const ads = await trig.watchLinkedInAds({ keyword: "AI workflow", countries: "US" });
```

## Run Offline Tests (Zero Network Calls)

Both test suites use pure in-memory HTTP mocks (`httpx.MockTransport` and injected `fetch`) and require no API key or internet connection:

```bash
# Python (httpx.MockTransport)
uv run --with httpx --with pytest pytest -q test_proxycurl_trigify.py

# Node.js 18+ (built-in node:test, zero dependencies)
node --test proxycurl-dropin.test.mjs
```
