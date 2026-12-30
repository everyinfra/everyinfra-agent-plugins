# EveryInfra Supported Platforms & Transparent USD Pricing (184 Platforms / 1,903 APIs)

> Live snapshot verified on `2026-12-30` against `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1` (**184 platforms**, **1,903 structured data & SEO/GEO capabilities** across **11 categories**: `Data APIs 164 / 1,832` + `SEO / GEO 20 / 71`, plus **17 separate AI search tools**). Pay-as-you-go USD from `$0.56 / 1,000` calls; **failed synchronous calls are not charged**.

- **API Keys & Console**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-platforms-doc-b1)
- **No-Signup Instant Key ($10+)**: [everyinfra.com/en/prepaid](https://everyinfra.com/en/prepaid?ref=d1-platforms-doc-b1)
- **Full API Docs**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-platforms-doc-b1)
- **MCP Server Setup**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-platforms-doc-b1) (`https://api.everyinfra.com/mcp` API-key discovery: `10` tools; `/mcp/all` OAuth 2.1: `25` tools)
- **Live Compact Catalog JSON**: `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1`

## Category Summary (11 Categories · 184 Platforms · 1,903 Structured APIs)

| Category | Platforms | Endpoints | From (USD / 1K) | Sample Platform Slugs |
|---|---:|---:|---:|---|
| **Social media** (`social`) | 49 | 719 | `$0.56` | `baidu_hot`, `behance`, `bluesky`, `deviantart`, `discord`, `discourse`, `douban`, `douyin` ... |
| **E-commerce** (`ecommerce`) | 34 | 318 | `$0.56` | `alibaba1688`, `alibaba_intl`, `aliexpress`, `amazon`, `app_store`, `coupang`, `craigslist`, `dewu` ... |
| **Lead generation** (`lead_gen`) | 7 | 34 | `$0.56` | `capterra`, `clutch`, `company_data`, `g2`, `linkedin`, `owler`, `thomasnet`, `trustpilot` ... |
| **Jobs & hiring** (`jobs`) | 11 | 53 | `$0.56` | `ats_jobs`, `dice`, `glassdoor`, `google_jobs`, `indeed`, `naukri`, `seek`, `stepstone` ... |
| **Business & government** (`business`) | 10 | 123 | `$0.56` | `china_icp`, `cn_tender`, `company_data`, `company_registry`, `economic_data`, `fda`, `gov_contracts`, `product_recalls` ... |
| **Knowledge & data** (`knowledge`) | 17 | 171 | `$0.56` | `academic_data`, `ai_models`, `arxiv`, `bangumi`, `crexi`, `eventbrite`, `github`, `grokipedia` ... |
| **Video & music** (`video`) | 16 | 258 | `$0.56` | `bilibili`, `dailymotion`, `douyu`, `fanqie`, `hongguo`, `huya`, `iqiyi`, `maoyan` ... |
| **Travel** (`travel`) | 5 | 21 | `$0.56` | `agoda`, `airbnb`, `booking`, `expedia`, `tripadvisor` |
| **Finance & crypto** (`finance`) | 6 | 93 | `$0.56` | `crypto_market`, `crypto_news`, `guba`, `kalshi`, `polymarket`, `yahoo_finance` |
| **Maps & local** (`maps`) | 10 | 42 | `$0.56` | `amap`, `apple_maps`, `baidu_maps`, `bing_maps`, `dianping`, `duckduckgo_maps`, `google_maps_reviews`, `keeta` ... |
| **SEO / GEO** (`ai_seo`) | 20 | 71 | `$0.56` | `ai_answers`, `apple_maps`, `backlinks`, `bing`, `bing_maps`, `chatgpt`, `copilot`, `duckduckgo` ... |

## Recently Added & Expanded Platforms (2026-12-30 Live Snapshot)

- **Jobs (New)**: `google_jobs` (`search`, `job_detail`)
- **Social Media & Dev (Expanded)**: `twitter` (+8: `list_info`, `trend_locations`, `user_highlights`, `community_moderators`, `hashflags`, `search_jobs`, etc.), `bluesky` (+4: `search`, `likers`, `reposters`, `quotes`), `instagram` (`+ post_transcript`), `douyin` (`+ followers_list`), `linkedin` (+2), `tiktok` (+2), `github` (+2), `google_trends` (+2), `facebook` (`+ comment_replies`), `reddit` (`+ search_users`), `hackernews` (`+ story_detail`), `etsy` (`+ shop_listings`), `google_maps_reviews` (`+ business_posts`), `yahoo_finance` (`+ quote`), `zillow` (`+ agent_detail`)
- **Previous Wave (`2026-12-30` AM / `12-29`)**: `wechat_minigame`, `weibo` (+20), `lazada`, `ozon`, `mercari`, `china_icp`, `amap`

## Full Platform Directory (184 Platforms)

| Platform Slug | Categories | Endpoints | From (USD / 1K) | Sample Actions |
|---|---|---:|---:|---|
| `academic_data` | `knowledge` | 16 | `$0.56` | `paper_search`, `paper_detail`, `paper_references`, `paper_identifiers`, `citation_counts` |
| `agoda` | `travel` | 3 | `$0.56` | `search`, `reviews`, `city_search` |
| `ai_answers` | `ai_seo`, `ai_seo.answers` | 1 | `$1.25` | `answer` |
| `ai_models` | `knowledge` | 15 | `$0.56` | `search_models`, `model_detail`, `embedding_models`, `zero_retention_endpoints`, `inference_providers` |
| `airbnb` | `travel` | 5 | `$1.39` | `search`, `property_detail`, `reviews`, `host`, `calendar` |
| `alibaba1688` | `ecommerce` | 38 | `$1.28` | `search`, `product_detail`, `image_search`, `reviews`, `product_review_overview` |
| `alibaba_intl` | `ecommerce` | 18 | `$0.79` | `search`, `category_products`, `image_search`, `customizable_products`, `product_detail` |
| `aliexpress` | `ecommerce` | 7 | `$1.39` | `search`, `profile`, `variants`, `reviews`, `ratings` |
| `amap` | `maps` | 3 | `$4.79` | `directions`, `search`, `search_nearby` |
| `amazon` | `ecommerce` | 20 | `$0.56` | `search`, `profile`, `reviews`, `bestsellers`, `sellers` |
| `app_store` | `ecommerce` | 13 | `$1.39` | `search`, `profile`, `reviews`, `keywords_for_app`, `bulk_metrics` |
| `apple_maps` | `maps`, `ai_seo`, `ai_seo.local` | 3 | `$0.56` | `places`, `search_suggest`, `search` |
| `arxiv` | `knowledge` | 3 | `$1.19` | `paper_search`, `paper_detail`, `category_papers` |
| `ats_jobs` | `jobs` | 17 | `$0.56` | `search`, `employers`, `remote_jobs`, `recent_jobs`, `company_jobs` |
| `backlinks` | `ai_seo`, `ai_seo.site` | 8 | `$40.88` | `summary`, `list`, `referring_domains`, `anchors`, `top_pages` |
| `baidu_hot` | `social` | 1 | `$10.60` | `trending` |
| `baidu_maps` | `maps` | 2 | `$4.81` | `search`, `place_detail` |
| `bangumi` | `knowledge` | 3 | `$16.67` | `search_subjects`, `subject_detail`, `calendar` |
| `behance` | `social` | 5 | `$0.56` | `search`, `profile`, `user_projects`, `project_detail`, `project_search` |
| `bilibili` | `video` | 47 | `$0.56` | `search`, `profile`, `user_posts`, `video`, `comments` |
| `bing` | `ai_seo`, `ai_seo.serp` | 1 | `$0.56` | `search` |
| `bing_maps` | `maps`, `ai_seo`, `ai_seo.local` | 2 | `$0.56` | `search`, `place_detail` |
| `bluesky` | `social` | 10 | `$0.67` | `profile`, `user_posts`, `followers`, `following`, `search_people` |
| `booking` | `travel` | 4 | `$1.39` | `search`, `profile`, `reviews`, `prices` |
| `capterra` | `lead_gen` | 2 | `$1.39` | `reviews`, `category` |
| `chatgpt` | `ai_seo`, `ai_seo.answers` | 1 | `$1.25` | `answer` |
| `china_icp` | `business` | 1 | `$11.11` | `company_apps` |
| `clutch` | `lead_gen` | 3 | `$1.39` | `search`, `reviews`, `company` |
| `cn_tender` | `business` | 4 | `$0.79` | `tender_categories`, `tenders`, `latest_tenders`, `tender_detail` |
| `company_data` | `business`, `lead_gen` | 4 | `$0.56` | `enrich`, `peers`, `search`, `brand_search` |
| `company_registry` | `business` | 19 | `$0.79` | `search`, `detail`, `officers`, `charges`, `filings` |
| `copilot` | `ai_seo`, `ai_seo.answers` | 1 | `$1.25` | `answer` |
| `coupang` | `ecommerce` | 7 | `$0.79` | `search`, `korea_search`, `best_sellers`, `category_products`, `ranking` |
| `craigslist` | `ecommerce` | 5 | `$0.56` | `search`, `posting_detail`, `areas`, `categories`, `search_suggest` |
| `crexi` | `knowledge` | 2 | `$1.39` | `search`, `property_detail` |
| `crypto_market` | `finance` | 38 | `$0.56` | `token_price`, `token_chart`, `token_ranking`, `tokenomics`, `token_supply_history` |
| `crypto_news` | `finance` | 2 | `$4.81` | `feed`, `search` |
| `dailymotion` | `video` | 9 | `$1.39` | `search`, `video`, `comments`, `channel`, `channel_videos` |
| `deviantart` | `social` | 8 | `$1.39` | `search`, `gallery`, `popular`, `profile`, `user_info` |
| `dewu` | `ecommerce` | 3 | `$1.22` | `product_summary`, `search`, `product_detail` |
| `dianping` | `maps` | 11 | `$3.00` | `shop_detail`, `shop_search`, `note_detail`, `must_eat_cities`, `must_eat_list` |
| `dice` | `jobs` | 1 | `$1.39` | `search` |
| `discord` | `social` | 6 | `$0.56` | `search`, `directory`, `server`, `search_users`, `server_info` |
| `discourse` | `social` | 3 | `$3.36` | `latest_topics`, `search_posts`, `topic_detail` |
| `dongchedi` | `ecommerce` | 4 | `$3.00` | `new_cars`, `series_prices`, `videos`, `video_categories` |
| `douban` | `social` | 11 | `$0.56` | `search`, `reviews`, `comments`, `group_topic`, `group_topics` |
| `douyin` | `social` | 64 | `$0.56` | `search`, `profile`, `user_posts`, `video`, `video_stats` |
| `douyu` | `video` | 3 | `$0.83` | `live_rooms`, `room_detail`, `live_categories` |
| `dribbble` | `social` | 8 | `$1.39` | `search`, `shots`, `profile`, `user_shots`, `showcase` |
| `duckduckgo` | `ai_seo`, `ai_seo.serp` | 1 | `$0.56` | `search` |
| `duckduckgo_maps` | `maps`, `ai_seo`, `ai_seo.local` | 1 | `$0.56` | `search` |
| `ebay` | `ecommerce` | 10 | `$0.67` | `search`, `store`, `reviews`, `sold`, `product_detail` |
| `economic_data` | `business` | 15 | `$0.79` | `world_bank_indicator`, `world_bank_indicator_search`, `world_bank_countries`, `world_bank_topics`, `eu_inflation` |
| `etsy` | `ecommerce` | 6 | `$0.56` | `search`, `profile`, `reviews`, `shop`, `product_detail` |
| `eventbrite` | `knowledge` | 17 | `$0.56` | `search`, `event_detail`, `organizer_detail`, `organizer_events`, `trending_searches` |
| `expedia` | `travel` | 4 | `$1.39` | `search`, `profile`, `reviews`, `car_rental` |
| `facebook` | `social` | 21 | `$0.56` | `search`, `profile`, `user_posts`, `profiles_batch`, `posts_batch` |
| `fanqie` | `video` | 3 | `$3.00` | `ranking`, `book_detail`, `categories` |
| `fda` | `business` | 8 | `$18.39` | `drug_recalls`, `food_recalls`, `drug_shortages`, `drug_approvals`, `recall_stats` |
| `flickr` | `social` | 10 | `$0.56` | `search`, `user_posts`, `tag`, `photo_detail`, `user_favorites` |
| `g2` | `lead_gen` | 7 | `$1.39` | `search`, `profile`, `reviews`, `vendor`, `alternatives` |
| `gab` | `social` | 4 | `$1.39` | `profile`, `user_posts`, `post`, `replies` |
| `gemini` | `ai_seo`, `ai_seo.answers` | 1 | `$1.25` | `answer` |
| `github` | `knowledge` | 29 | `$0.56` | `repository`, `user`, `user_repositories`, `repository_issues`, `search_issues` |
| `glassdoor` | `jobs` | 6 | `$1.39` | `search`, `profile`, `reviews`, `salaries`, `interviews` |
| `google_ads_transparency` | `ai_seo`, `ai_seo.site` | 9 | `$0.68` | `ads`, `ad_detail`, `advertiser_detail`, `advertiser_search`, `search_suggest` |
| `google_ai_mode` | `ai_seo`, `ai_seo.answers` | 1 | `$1.25` | `answer` |
| `google_ai_overview` | `ai_seo`, `ai_seo.answers` | 1 | `$1.25` | `answer` |
| `google_jobs` | `jobs` | 2 | `$0.60` | `search`, `job_detail` |
| `google_maps_reviews` | `maps`, `ai_seo`, `ai_seo.local` | 7 | `$0.56` | `search`, `profile`, `reviews`, `contributor_reviews`, `business_listings` |
| `google_news` | `ai_seo`, `ai_seo.serp` | 13 | `$0.60` | `search`, `top_headlines`, `topic_news`, `local_news`, `editions` |
| `google_play` | `ecommerce` | 20 | `$0.56` | `search`, `profile`, `reviews`, `keywords_for_app`, `bulk_metrics` |
| `google_shopping` | `ai_seo`, `ai_seo.serp` | 1 | `$0.79` | `search` |
| `google_trends` | `ai_seo`, `ai_seo.site` | 3 | `$0.56` | `interest_over_time`, `interest_by_region`, `related_queries` |
| `gov_contracts` | `business` | 23 | `$0.96` | `us_awards`, `us_award_detail`, `us_agencies`, `us_top_recipients`, `us_spending_by_agency` |
| `grokipedia` | `knowledge` | 1 | `$1.19` | `article` |
| `guba` | `finance` | 2 | `$16.67` | `stock_posts`, `post_detail` |
| `hackernews` | `social` | 7 | `$0.56` | `search_stories`, `front_page`, `ask_stories`, `show_stories`, `story_comments` |
| `hongguo` | `video` | 27 | `$1.60` | `search`, `series_detail`, `toplist`, `search_suggest`, `episodes` |
| `huggingface` | `knowledge` | 7 | `$0.56` | `search_models`, `model_detail`, `search_datasets`, `dataset_detail`, `search_spaces` |
| `hupu` | `social` | 3 | `$16.67` | `board_threads`, `thread_detail`, `thread_replies` |
| `huya` | `video` | 1 | `$0.83` | `profile` |
| `indeed` | `jobs` | 5 | `$1.39` | `search`, `profile`, `company_reviews`, `salaries`, `interviews` |
| `instagram` | `social` | 40 | `$0.56` | `post`, `profile`, `persona`, `user_posts`, `discover` |
| `iqiyi` | `video` | 10 | `$0.56` | `search`, `video`, `album`, `search_suggest`, `album_episodes` |
| `jd` | `ecommerce` | 16 | `$2.44` | `search`, `product_detail`, `reviews`, `shop`, `product_price` |
| `juejin` | `social` | 4 | `$14.39` | `search`, `articles`, `article_detail`, `comments` |
| `kalshi` | `finance` | 27 | `$0.56` | `markets`, `search`, `events`, `event_detail`, `market_detail` |
| `keeta` | `maps` | 1 | `$30.00` | `restaurants` |
| `keywords` | `ai_seo`, `ai_seo.site` | 5 | `$40.81` | `search_volume`, `ideas`, `difficulty`, `intent`, `overview` |
| `kleinanzeigen` | `ecommerce` | 1 | `$8.46` | `search` |
| `kuaishou` | `social` | 18 | `$0.56` | `search`, `user_posts`, `trending`, `video`, `comments` |
| `lazada` | `ecommerce` | 2 | `$0.56` | `search`, `product_detail` |
| `lemmy` | `social` | 14 | `$0.56` | `search`, `community`, `feed`, `comments`, `communities` |
| `linkedin` | `lead_gen` | 18 | `$0.56` | `search`, `profile_search`, `person_profile`, `company_profile`, `comments` |
| `lobsters` | `social` | 9 | `$0.79` | `trending`, `latest_posts`, `tag_posts`, `post_detail`, `comments` |
| `lowendtalk` | `social` | 4 | `$0.79` | `latest_posts`, `category_posts`, `post_detail`, `comments` |
| `maoyan` | `video` | 16 | `$3.00` | `cities`, `cinema_filters`, `cinemas`, `cinema_detail`, `now_showing` |
| `mastodon` | `social` | 22 | `$0.56` | `user_posts`, `profile`, `hashtag`, `trending`, `timeline` |
| `mcp_registry` | `knowledge` | 10 | `$0.56` | `search`, `server_detail`, `server_versions`, `remote_servers`, `package_servers` |
| `medium` | `social` | 15 | `$0.56` | `tag`, `user_posts`, `publication`, `search`, `article_detail` |
| `meituan` | `maps` | 9 | `$3.00` | `shop_detail`, `shop_photos`, `cities`, `city_areas`, `food_filters` |
| `mercari` | `ecommerce` | 2 | `$0.56` | `search`, `product_detail` |
| `natural_hazards` | `knowledge` | 20 | `$0.56` | `earthquakes`, `earthquake_detail`, `earthquake_stats`, `significant_earthquakes`, `tsunami_earthquakes` |
| `naukri` | `jobs` | 2 | `$1.39` | `search`, `company_jobs` |
| `naver` | `ai_seo`, `ai_seo.local` | 11 | `$1.19` | `search`, `post`, `comments`, `reviews`, `search_suggest` |
| `netease_music` | `video` | 35 | `$0.56` | `toplist`, `playlist`, `comments`, `search`, `song_detail` |
| `nextdoor` | `social` | 2 | `$1.39` | `profile`, `directory` |
| `nodeseek` | `social` | 5 | `$0.79` | `latest_posts`, `category_posts`, `post_detail`, `comments`, `profile` |
| `odysee` | `video` | 14 | `$0.56` | `search`, `trending`, `user_posts`, `tag`, `video` |
| `olx` | `ecommerce` | 1 | `$1.19` | `product_detail` |
| `owler` | `lead_gen` | 1 | `$1.19` | `company` |
| `ozon` | `ecommerce` | 2 | `$1.43` | `search`, `product_detail` |
| `package_registry` | `knowledge` | 14 | `$0.56` | `search`, `pub_dev_search`, `package_detail`, `crate_downloads`, `crate_dependents` |
| `patreon` | `social` | 4 | `$1.39` | `search`, `explore`, `profile`, `user_posts` |
| `perplexity` | `ai_seo`, `ai_seo.answers` | 1 | `$1.25` | `answer` |
| `pinduoduo` | `ecommerce` | 17 | `$3.00` | `home_feed`, `subsidy_products`, `flash_sales`, `live_ranking`, `trending_searches` |
| `pinterest` | `social` | 56 | `$0.56` | `search`, `profile`, `user_posts`, `pin`, `boards` |
| `polymarket` | `finance` | 13 | `$0.56` | `markets`, `events`, `trades`, `search`, `event_detail` |
| `product_recalls` | `business` | 10 | `$0.56` | `us_recalls`, `us_recall_detail`, `uk_recalls`, `uk_recall_detail`, `eu_recalls` |
| `producthunt` | `social` | 7 | `$0.60` | `trending`, `profile`, `comments`, `reviews`, `post_detail` |
| `ptt` | `social` | 6 | `$0.64` | `board_posts`, `post_detail`, `search`, `comments`, `hot_boards` |
| `quora` | `social` | 6 | `$1.39` | `search`, `questions`, `answers`, `posts`, `profiles` |
| `realtor` | `knowledge` | 3 | `$1.39` | `search`, `property_search`, `property_detail` |
| `reddit` | `social` | 26 | `$0.56` | `search`, `subreddit_posts`, `post_detail`, `comments`, `user_posts` |
| `roblox` | `ecommerce` | 4 | `$0.56` | `game_stats`, `search`, `top_chart`, `catalog_items` |
| `rumble` | `video` | 6 | `$1.39` | `search`, `profile`, `user_posts`, `video`, `comments` |
| `seek` | `jobs` | 5 | `$0.56` | `search`, `job_detail`, `company_jobs`, `company`, `company_reviews` |
| `seo_domains` | `ai_seo`, `ai_seo.site` | 4 | `$20.61` | `ranked_keywords`, `competitors`, `keyword_intersection`, `overview` |
| `shopee` | `ecommerce` | 13 | `$0.56` | `search`, `profile`, `shop`, `product_detail`, `shop_info` |
| `shopify` | `ecommerce` | 2 | `$6.00` | `shop_info`, `collections` |
| `similarweb` | `ai_seo`, `ai_seo.site` | 4 | `$0.64` | `search`, `competitors`, `audience`, `site_traffic` |
| `snapchat` | `social` | 5 | `$1.39` | `profile`, `stories`, `user_posts`, `video`, `highlights` |
| `soundcloud` | `video` | 28 | `$0.83` | `search`, `search_users`, `search_playlists`, `track`, `artist` |
| `spotify` | `video` | 13 | `$0.96` | `profile`, `search`, `artist`, `track`, `album` |
| `sspai` | `social` | 4 | `$8.00` | `feed`, `search`, `tag_posts`, `post_detail` |
| `stackoverflow` | `social` | 5 | `$0.64` | `search`, `trending`, `post_detail`, `answers`, `profile` |
| `steam` | `ecommerce` | 3 | `$0.56` | `search`, `game_detail`, `news` |
| `stepstone` | `jobs` | 4 | `$0.56` | `search`, `job_detail`, `company`, `company_jobs` |
| `substack` | `social` | 8 | `$1.39` | `search`, `publication`, `publication_posts`, `post`, `comments` |
| `taobao` | `ecommerce` | 10 | `$3.00` | `search`, `product_detail`, `shop`, `reviews`, `reviews_v2` |
| `taptap` | `ecommerce` | 3 | `$1.54` | `top_chart`, `app_detail`, `reviews` |
| `telegram` | `social` | 10 | `$0.56` | `channel_posts`, `profile`, `search`, `group`, `members` |
| `temu` | `ecommerce` | 2 | `$1.39` | `search`, `profile` |
| `thomasnet` | `lead_gen` | 2 | `$1.39` | `search`, `company` |
| `threads` | `social` | 25 | `$0.56` | `search`, `profile`, `user_posts`, `post_detail`, `comments` |
| `tieba` | `social` | 3 | `$16.04` | `search`, `forum_posts`, `comments` |
| `tiktok` | `social` | 48 | `$0.56` | `search`, `profile`, `user_videos`, `video`, `comments` |
| `tokopedia` | `ecommerce` | 17 | `$0.56` | `search`, `product_detail`, `reviews`, `shop_info`, `shop_products` |
| `toutiao` | `social` | 10 | `$0.56` | `article`, `profile`, `user_posts`, `profile_search`, `comments` |
| `trendyol` | `ecommerce` | 17 | `$0.60` | `search`, `product_detail`, `reviews`, `shop_info`, `shop_products` |
| `tripadvisor` | `travel` | 5 | `$1.39` | `search`, `profile`, `reviews`, `restaurants`, `attractions` |
| `trustpilot` | `lead_gen` | 3 | `$1.39` | `profile`, `reviews`, `search` |
| `truth_social` | `social` | 5 | `$1.39` | `profile`, `user_posts`, `replies`, `post`, `trending` |
| `tumblr` | `social` | 8 | `$0.56` | `search`, `tag`, `user_posts`, `profile`, `post_detail` |
| `twitch` | `video` | 7 | `$1.39` | `search`, `profile`, `clips`, `streams`, `top_streams` |
| `twitter` | `social` | 39 | `$0.56` | `search`, `profile`, `user_posts`, `post`, `comments` |
| `upwork` | `jobs` | 3 | `$0.79` | `search`, `freelancers`, `job_detail` |
| `us_regulations` | `business` | 20 | `$1.11` | `search`, `document_detail`, `public_inspection`, `open_comments`, `presidential_documents` |
| `v2ex` | `social` | 7 | `$0.79` | `trending`, `latest_posts`, `node_posts`, `post_detail`, `comments` |
| `vehicle_data` | `business` | 19 | `$0.56` | `vin_decode`, `vin_batch_decode`, `vin_safety_summary`, `wmi_decode`, `makes` |
| `vk` | `social` | 4 | `$1.19` | `video_search`, `user_posts`, `community_info`, `community_posts` |
| `vulnerabilities` | `knowledge` | 16 | `$0.56` | `cve_search`, `cve_detail`, `cve_history`, `package_vulnerabilities`, `packages_batch` |
| `walmart` | `ecommerce` | 11 | `$0.56` | `search`, `profile`, `reviews`, `product_detail`, `seller_products` |
| `web` | `ai_seo`, `ai_seo.serp` | 1 | `$1.39` | `search` |
| `web_reader` | `knowledge` | 4 | `$0.56` | `read_url`, `read_urls`, `crawl_site`, `check_robots` |
| `wechat_channels` | `social` | 5 | `$6.81` | `search`, `video`, `user_posts`, `profile`, `comments` |
| `wechat_minigame` | `ecommerce` | 4 | `$0.81` | `search`, `top_chart`, `featured`, `app_detail` |
| `wechat_oa` | `social` | 13 | `$5.56` | `article_search`, `article_detail`, `account_search`, `mini_program_search`, `search_suggestions` |
| `weibo` | `social` | 65 | `$0.56` | `search`, `profile`, `comments`, `trending`, `post_detail` |
| `weidian` | `ecommerce` | 4 | `$0.56` | `shop_products`, `product_detail`, `reviews`, `shop_info` |
| `wikipedia` | `knowledge` | 5 | `$0.56` | `article`, `article_search`, `summary`, `langlinks`, `category_members` |
| `wildberries` | `ecommerce` | 6 | `$0.83` | `product_detail`, `reviews`, `questions`, `seller_info`, `similar_queries` |
| `xianyu` | `ecommerce` | 9 | `$0.81` | `search`, `item_detail`, `seller_items`, `home_feed`, `trending_searches` |
| `xiaohongshu` | `social` | 23 | `$5.56` | `search`, `profile`, `user_posts`, `note`, `video` |
| `xing` | `jobs`, `lead_gen` | 6 | `$1.39` | `jobs`, `job_detail`, `company`, `profile`, `company_posts` |
| `yahoo_finance` | `finance` | 11 | `$0.56` | `search`, `history`, `financials`, `news`, `analyst` |
| `yandex` | `ai_seo`, `ai_seo.local` | 3 | `$1.39` | `search`, `market`, `reviews` |
| `yelp` | `maps` | 3 | `$1.39` | `search`, `profile`, `reviews` |
| `youku` | `video` | 7 | `$1.39` | `search`, `video`, `profile`, `transcript`, `search_suggest` |
| `youtube` | `video` | 32 | `$0.56` | `search`, `profile`, `user_posts`, `video`, `comments` |
| `zhihu` | `social` | 33 | `$0.56` | `search`, `content_detail`, `content_comments`, `comment_replies`, `profile` |
| `zhuanzhuan` | `ecommerce` | 21 | `$3.00` | `search`, `item_detail`, `seller_info`, `seller_items`, `trending_searches` |
| `zillow` | `knowledge` | 6 | `$0.56` | `search`, `zip_search`, `profile`, `property_detail`, `agents` |
