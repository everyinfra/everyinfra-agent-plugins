# EveryInfra Supported Platforms & Transparent USD Pricing (184 Platforms / 1,913 APIs)

> Live snapshot verified on `2026-12-31` against `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1` (**184 platforms**, **1,913 structured data & SEO/GEO capabilities** across **11 categories**: `Data APIs 164 / 1,841` + `SEO / GEO 20 / 72`, plus **17 separate AI search tools**). Pay-as-you-go USD from `$0.56 / 1,000` calls; **failed synchronous calls are not charged**.

- **API Keys & Console**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-platforms-doc-b1)
- **No-Signup Instant Key ($10+)**: [everyinfra.com/en/prepaid](https://everyinfra.com/en/prepaid?ref=d1-platforms-doc-b1)
- **Full API Docs**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-platforms-doc-b1)
- **MCP Server Setup**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-platforms-doc-b1) (`https://api.everyinfra.com/mcp` API-key discovery: `10` tools; `/mcp/all` OAuth 2.1: `25` tools)
- **Live Compact Catalog JSON**: `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1`

## Category Summary (11 Categories · 184 Platforms · 1,913 Structured APIs)

| Category | Platforms | Endpoints | From (USD / 1K) | Sample Platform Slugs |
|---|---:|---:|---:|---|
| **Social media** (`social`) | 49 | 724 | `$0.56` | `baidu_hot`, `behance`, `bluesky`, `deviantart`, `discord`, `discourse`, `douban`, `douyin` ... |
| **E-commerce** (`ecommerce`) | 34 | 321 | `$0.56` | `alibaba1688`, `alibaba_intl`, `aliexpress`, `amazon`, `app_store`, `coupang`, `craigslist`, `dewu` ... |
| **Lead generation** (`lead_gen`) | 7 | 34 | `$0.56` | `capterra`, `clutch`, `g2`, `linkedin`, `owler`, `thomasnet`, `trustpilot` |
| **Jobs & hiring** (`jobs`) | 11 | 54 | `$0.56` | `ats_jobs`, `dice`, `glassdoor`, `google_jobs`, `indeed`, `linkedin`, `naukri`, `seek` ... |
| **Business & government** (`business`) | 10 | 123 | `$0.56` | `china_icp`, `cn_tender`, `company_data`, `company_registry`, `economic_data`, `fda`, `gov_contracts`, `product_recalls` ... |
| **Knowledge & data** (`knowledge`) | 17 | 171 | `$0.56` | `academic_data`, `ai_models`, `arxiv`, `bangumi`, `crexi`, `eventbrite`, `github`, `grokipedia` ... |
| **Video & music** (`video`) | 16 | 258 | `$0.56` | `bilibili`, `dailymotion`, `douyu`, `fanqie`, `hongguo`, `huya`, `iqiyi`, `maoyan` ... |
| **Travel** (`travel`) | 5 | 21 | `$0.56` | `agoda`, `airbnb`, `booking`, `expedia`, `tripadvisor` |
| **Finance & crypto** (`finance`) | 6 | 93 | `$0.56` | `crypto_market`, `crypto_news`, `guba`, `kalshi`, `polymarket`, `yahoo_finance` |
| **Maps & local** (`maps`) | 10 | 42 | `$0.56` | `amap`, `apple_maps`, `baidu_maps`, `bing_maps`, `dianping`, `duckduckgo_maps`, `google_maps_reviews`, `keeta` ... |
| **SEO / GEO** (`ai_seo`) | 20 | 72 | `$0.56` | `ai_answers`, `backlinks`, `bing`, `chatgpt`, `copilot`, `duckduckgo`, `gemini`, `google_ads_transparency` ... |

## Full Platform Directory (184 Platforms · 1,913 Endpoints)

| Platform | Category | Endpoints | From (USD / 1K) | Sample Actions |
|---|---|---:|---:|---|
| `academic_data` | `knowledge` | 16 | `$0.56` | `biomed_by_grant`, `biomed_citations`, `biomed_detail`, `biomed_search`, `citation_counts`, `data_repositories` ... |
| `agoda` | `travel` | 3 | `$0.56` | `city_search`, `reviews`, `search` |
| `ai_answers` | `ai_seo` | 1 | `$1.25` | `answer` |
| `ai_models` | `knowledge` | 15 | `$0.56` | `cloud_pricing`, `cloud_pricing_detail`, `cloud_vendors`, `compare_models`, `embedding_models`, `inference_providers` ... |
| `airbnb` | `travel` | 5 | `$1.39` | `calendar`, `host`, `property_detail`, `reviews`, `search` |
| `alibaba1688` | `ecommerce` | 38 | `$1.28` | `crossborder_products`, `crossborder_recommend_products`, `custom_made_categories`, `custom_made_products`, `dropship_filters`, `dropship_products` ... |
| `alibaba_intl` | `ecommerce` | 18 | `$0.79` | `buying_request_detail`, `buying_requests`, `categories`, `category_products`, `customizable_products`, `image_search` ... |
| `aliexpress` | `ecommerce` | 7 | `$1.39` | `product_detail`, `profile`, `ratings`, `reviews`, `search`, `shop_info` ... |
| `amap` | `maps` | 3 | `$4.79` | `directions`, `search`, `search_nearby` |
| `amazon` | `ecommerce` | 20 | `$0.56` | `bestsellers`, `bulk_search_volume`, `categories`, `category_products`, `deals`, `keyword_intersections` ... |
| `app_store` | `ecommerce` | 13 | `$1.39` | `bulk_metrics`, `competitors`, `developer_apps`, `keyword_intersection`, `keywords_for_app`, `privacy_labels` ... |
| `apple_maps` | `maps` | 3 | `$0.56` | `places`, `search`, `search_suggest` |
| `arxiv` | `knowledge` | 3 | `$1.19` | `category_papers`, `paper_detail`, `paper_search` |
| `ats_jobs` | `jobs` | 17 | `$0.56` | `company_jobs`, `company_stats`, `compare_companies`, `compensation`, `departments`, `detect_ats` ... |
| `backlinks` | `ai_seo` | 8 | `$40.88` | `anchors`, `bulk_counts`, `competitors`, `history`, `list`, `referring_domains` ... |
| `baidu_hot` | `social` | 1 | `$10.60` | `trending` |
| `baidu_maps` | `maps` | 2 | `$4.81` | `place_detail`, `search` |
| `bangumi` | `knowledge` | 3 | `$16.67` | `calendar`, `search_subjects`, `subject_detail` |
| `behance` | `social` | 5 | `$0.56` | `profile`, `project_detail`, `project_search`, `search`, `user_projects` |
| `bilibili` | `video` | 47 | `$0.56` | `bangumi_detail`, `bangumi_episodes`, `bangumi_index`, `bangumi_ranking`, `bangumi_review_list`, `bangumi_reviews` ... |
| `bing` | `ai_seo` | 1 | `$0.56` | `search` |
| `bing_maps` | `maps` | 2 | `$0.56` | `place_detail`, `search` |
| `bluesky` | `social` | 10 | `$0.67` | `followers`, `following`, `likers`, `post_thread`, `profile`, `quotes` ... |
| `booking` | `travel` | 4 | `$1.39` | `prices`, `profile`, `reviews`, `search` |
| `capterra` | `lead_gen` | 2 | `$1.39` | `category`, `reviews` |
| `chatgpt` | `ai_seo` | 1 | `$1.25` | `answer` |
| `china_icp` | `business` | 1 | `$11.11` | `company_apps` |
| `clutch` | `lead_gen` | 3 | `$1.39` | `company`, `reviews`, `search` |
| `cn_tender` | `business` | 4 | `$0.79` | `latest_tenders`, `tender_categories`, `tender_detail`, `tenders` |
| `company_data` | `business` | 4 | `$0.56` | `brand_search`, `enrich`, `peers`, `search` |
| `company_registry` | `business` | 19 | `$0.79` | `bic_lookup`, `charges`, `commercial_register`, `companies_by_country`, `corporate_hierarchy`, `detail` ... |
| `copilot` | `ai_seo` | 1 | `$1.25` | `answer` |
| `coupang` | `ecommerce` | 7 | `$0.79` | `best_sellers`, `category_products`, `korea_search`, `product_detail`, `product_info`, `ranking` ... |
| `craigslist` | `ecommerce` | 5 | `$0.56` | `areas`, `categories`, `posting_detail`, `search`, `search_suggest` |
| `crexi` | `knowledge` | 2 | `$1.39` | `property_detail`, `search` |
| `crypto_market` | `finance` | 38 | `$0.56` | `bitcoin_network`, `chain_tvl_history`, `defi_chains`, `defi_fees`, `defi_hacks`, `defi_protocols` ... |
| `crypto_news` | `finance` | 2 | `$4.81` | `feed`, `search` |
| `dailymotion` | `video` | 9 | `$1.39` | `channel`, `channel_videos`, `comments`, `playlist`, `related_videos`, `search` ... |
| `deviantart` | `social` | 8 | `$1.39` | `artwork_detail`, `gallery`, `popular`, `profile`, `search`, `search_artworks` ... |
| `dewu` | `ecommerce` | 3 | `$1.22` | `product_detail`, `product_summary`, `search` |
| `dianping` | `maps` | 11 | `$3.00` | `hot_rank_areas`, `hot_rank_list`, `must_eat_cities`, `must_eat_list`, `must_play_cities`, `must_play_list` ... |
| `dice` | `jobs` | 1 | `$1.39` | `search` |
| `discord` | `social` | 6 | `$0.56` | `directory`, `search`, `search_users`, `server`, `server_info`, `server_widget` |
| `discourse` | `social` | 3 | `$3.36` | `latest_topics`, `search_posts`, `topic_detail` |
| `dongchedi` | `ecommerce` | 4 | `$3.00` | `new_cars`, `series_prices`, `video_categories`, `videos` |
| `douban` | `social` | 11 | `$0.56` | `celebrity_detail`, `comments`, `group_info`, `group_topic`, `group_topics`, `reviews` ... |
| `douyin` | `social` | 64 | `$0.56` | `billboard_account_search`, `billboard_challenge_hot`, `billboard_high_completion`, `billboard_low_fan_explosion`, `billboard_rise_list`, `billboard_search_hot` ... |
| `douyu` | `video` | 3 | `$0.83` | `live_categories`, `live_rooms`, `room_detail` |
| `dribbble` | `social` | 8 | `$1.39` | `jobs`, `profile`, `search`, `services`, `shots`, `showcase` ... |
| `duckduckgo` | `ai_seo` | 1 | `$0.56` | `search` |
| `duckduckgo_maps` | `maps` | 1 | `$0.56` | `search` |
| `ebay` | `ecommerce` | 10 | `$0.67` | `categories`, `product_detail`, `reviews`, `search`, `search_suggest`, `seller_feedback` ... |
| `economic_data` | `business` | 15 | `$0.79` | `country_snapshot`, `currencies`, `eu_dataset`, `eu_dataset_search`, `eu_inflation`, `exchange_rates` ... |
| `etsy` | `ecommerce` | 6 | `$0.56` | `product_detail`, `profile`, `reviews`, `search`, `shop`, `shop_listings` |
| `eventbrite` | `knowledge` | 17 | `$0.56` | `city_events`, `city_featured_events`, `city_venues`, `event_categories`, `event_detail`, `events_by_date` ... |
| `expedia` | `travel` | 4 | `$1.39` | `car_rental`, `profile`, `reviews`, `search` |
| `facebook` | `social` | 21 | `$0.56` | `ad_detail`, `ads`, `advertiser_search`, `comment_replies`, `comments`, `event_detail` ... |
| `fanqie` | `video` | 3 | `$3.00` | `book_detail`, `categories`, `ranking` |
| `fda` | `business` | 8 | `$18.39` | `device_clearances`, `device_recalls`, `device_registry`, `drug_approvals`, `drug_recalls`, `drug_shortages` ... |
| `flickr` | `social` | 10 | `$0.56` | `contact_photos`, `group_discussions`, `group_photos`, `multi_user_posts`, `photo_detail`, `related_tags` ... |
| `g2` | `lead_gen` | 7 | `$1.39` | `alternatives`, `category`, `compare`, `profile`, `reviews`, `search` ... |
| `gab` | `social` | 4 | `$1.39` | `post`, `profile`, `replies`, `user_posts` |
| `gemini` | `ai_seo` | 1 | `$1.25` | `answer` |
| `github` | `knowledge` | 29 | `$0.56` | `commit_detail`, `contributors`, `discussion_detail`, `forks`, `issue_comments`, `mcp_servers` ... |
| `glassdoor` | `jobs` | 6 | `$1.39` | `interviews`, `jobs`, `profile`, `reviews`, `salaries`, `search` |
| `google_ads_transparency` | `ai_seo` | 9 | `$0.68` | `ad_detail`, `ads`, `advertiser_detail`, `advertiser_search`, `political_ads`, `political_stats` ... |
| `google_ai_mode` | `ai_seo` | 1 | `$1.25` | `answer` |
| `google_ai_overview` | `ai_seo` | 1 | `$1.25` | `answer` |
| `google_jobs` | `jobs` | 2 | `$0.60` | `job_detail`, `search` |
| `google_maps_reviews` | `maps` | 7 | `$0.56` | `business_listings`, `business_posts`, `contributor_reviews`, `profile`, `reviews`, `search` ... |
| `google_news` | `ai_seo` | 13 | `$0.60` | `article_link`, `breaking_news`, `editions`, `entity_news`, `local_news`, `publication_news` ... |
| `google_play` | `ecommerce` | 20 | `$0.56` | `app_data_safety`, `app_permissions`, `book_author`, `book_categories`, `book_detail`, `book_reviews` ... |
| `google_shopping` | `ai_seo` | 1 | `$0.79` | `search` |
| `google_trends` | `ai_seo` | 3 | `$0.56` | `interest_by_region`, `interest_over_time`, `related_queries` |
| `gov_contracts` | `business` | 23 | `$0.96` | `au_contracts`, `cl_tender_detail`, `cl_tenders`, `eu_awards`, `eu_tender_detail`, `eu_tenders` ... |
| `grokipedia` | `knowledge` | 1 | `$1.19` | `article` |
| `guba` | `finance` | 2 | `$16.67` | `post_detail`, `stock_posts` |
| `hackernews` | `social` | 7 | `$0.56` | `ask_stories`, `front_page`, `search_stories`, `show_stories`, `story_comments`, `story_detail` ... |
| `hongguo` | `video` | 27 | `$1.60` | `categories`, `category_series`, `comment_replies`, `community_feed`, `community_video`, `community_videos` ... |
| `huggingface` | `knowledge` | 7 | `$0.56` | `daily_papers`, `dataset_detail`, `model_detail`, `search_datasets`, `search_models`, `search_spaces` ... |
| `hupu` | `social` | 3 | `$16.67` | `board_threads`, `thread_detail`, `thread_replies` |
| `huya` | `video` | 1 | `$0.83` | `profile` |
| `indeed` | `jobs` | 6 | `$0.67` | `company_reviews`, `interviews`, `job_detail`, `profile`, `salaries`, `search` |
| `instagram` | `social` | 40 | `$0.56` | `audio_posts`, `city_locations`, `comment_replies`, `comment_translations`, `comments`, `coordinate_locations` ... |
| `iqiyi` | `video` | 10 | `$0.56` | `album`, `album_episodes`, `hot_lists`, `library`, `search`, `search_suggest` ... |
| `jd` | `ecommerce` | 16 | `$2.44` | `answers`, `description_images`, `hot_search_words`, `product_detail`, `product_price`, `product_review_overview` ... |
| `juejin` | `social` | 4 | `$14.39` | `article_detail`, `articles`, `comments`, `search` |
| `kalshi` | `finance` | 27 | `$0.56` | `candlesticks`, `category_tags`, `combo_collections`, `combo_events`, `event_detail`, `events` ... |
| `keeta` | `maps` | 1 | `$30.00` | `restaurants` |
| `keywords` | `ai_seo` | 5 | `$40.81` | `difficulty`, `ideas`, `intent`, `overview`, `search_volume` |
| `kleinanzeigen` | `ecommerce` | 1 | `$8.46` | `search` |
| `kuaishou` | `social` | 18 | `$0.56` | `brand_rank`, `comment_replies`, `comments`, `hot_boards`, `hot_person_board`, `live_rank` ... |
| `lazada` | `ecommerce` | 2 | `$0.56` | `product_detail`, `search` |
| `lemmy` | `social` | 14 | `$0.56` | `comment_detail`, `comment_replies`, `comments`, `communities`, `community`, `community_detail` ... |
| `linkedin` | `jobs, lead_gen` | 18 | `$0.56` | `ad_detail`, `ads`, `comment_replies`, `comments`, `company_posts`, `company_profile` ... |
| `lobsters` | `social` | 9 | `$0.79` | `active_stories`, `comments`, `domain_stories`, `latest_posts`, `post_detail`, `profile` ... |
| `lowendtalk` | `social` | 4 | `$0.79` | `category_posts`, `comments`, `latest_posts`, `post_detail` |
| `maoyan` | `video` | 16 | `$3.00` | `box_office_daily`, `box_office_realtime`, `cinema_detail`, `cinema_filters`, `cinemas`, `cities` ... |
| `mastodon` | `social` | 22 | `$0.56` | `custom_emojis`, `featured_tags`, `fediverse_stats`, `followers`, `following`, `hashtag` ... |
| `mcp_registry` | `knowledge` | 10 | `$0.56` | `mcp_spaces`, `namespace_servers`, `package_servers`, `recent_servers`, `registry_stats`, `remote_servers` ... |
| `medium` | `social` | 15 | `$0.56` | `article_detail`, `comments`, `followers`, `following`, `profile`, `publication` ... |
| `meituan` | `maps` | 9 | `$3.00` | `cities`, `city_areas`, `food_filters`, `must_eat_cities`, `must_eat_list`, `must_play_cities` ... |
| `mercari` | `ecommerce` | 2 | `$0.56` | `product_detail`, `search` |
| `natural_hazards` | `knowledge` | 20 | `$0.56` | `airport_briefing`, `airport_weather`, `airports`, `aviation_hazards`, `earthquake_detail`, `earthquake_stats` ... |
| `naukri` | `jobs` | 2 | `$1.39` | `company_jobs`, `search` |
| `naver` | `ai_seo` | 11 | `$1.19` | `blog_posts`, `blog_profile`, `comments`, `news_by_section`, `news_comments`, `news_rankings` ... |
| `netease_music` | `video` | 35 | `$0.56` | `album_detail`, `artist_bio`, `artist_detail`, `artist_list`, `artist_mvs`, `artist_ranking` ... |
| `nextdoor` | `social` | 3 | `$1.39` | `directory`, `profile`, `search_businesses` |
| `nodeseek` | `social` | 5 | `$0.79` | `category_posts`, `comments`, `latest_posts`, `post_detail`, `profile` |
| `odysee` | `video` | 14 | `$0.56` | `category_videos`, `channel_search`, `comments`, `livestreams`, `playlists`, `related_videos` ... |
| `olx` | `ecommerce` | 1 | `$1.19` | `product_detail` |
| `owler` | `lead_gen` | 1 | `$1.19` | `company` |
| `ozon` | `ecommerce` | 2 | `$1.43` | `product_detail`, `search` |
| `package_registry` | `knowledge` | 14 | `$0.56` | `crate_dependents`, `crate_downloads`, `crate_rankings`, `docker_image`, `docker_publisher`, `docker_search` ... |
| `patreon` | `social` | 4 | `$1.39` | `explore`, `profile`, `search`, `user_posts` |
| `perplexity` | `ai_seo` | 1 | `$1.25` | `answer` |
| `pinduoduo` | `ecommerce` | 17 | `$3.00` | `categories`, `category_products`, `channel_feed`, `channels`, `flash_sales`, `home_feed` ... |
| `pinterest` | `social` | 56 | `$0.56` | `ad_detail`, `ads`, `advertiser_search`, `board_collaborators`, `board_detail`, `board_pins` ... |
| `polymarket` | `finance` | 13 | `$0.56` | `event_detail`, `events`, `leaderboard`, `market_detail`, `market_holders`, `markets` ... |
| `product_recalls` | `business` | 10 | `$0.56` | `eu_recall_detail`, `eu_recall_stats`, `eu_recalls`, `identifier_search`, `recall_totals`, `search` ... |
| `producthunt` | `social` | 7 | `$0.60` | `category_posts`, `comments`, `leaderboard`, `post_detail`, `profile`, `reviews` ... |
| `ptt` | `social` | 6 | `$0.64` | `board_categories`, `board_posts`, `comments`, `hot_boards`, `post_detail`, `search` |
| `quora` | `social` | 6 | `$1.39` | `answers`, `posts`, `profiles`, `questions`, `search`, `topics` |
| `realtor` | `knowledge` | 3 | `$1.39` | `property_detail`, `property_search`, `search` |
| `reddit` | `social` | 26 | `$0.56` | `comment_replies`, `comments`, `comments_lookup`, `explore`, `games_posts`, `news_posts` ... |
| `roblox` | `ecommerce` | 4 | `$0.56` | `catalog_items`, `game_stats`, `search`, `top_chart` |
| `rumble` | `video` | 6 | `$1.39` | `comments`, `profile`, `search`, `trending`, `user_posts`, `video` |
| `seek` | `jobs` | 5 | `$0.56` | `company`, `company_jobs`, `company_reviews`, `job_detail`, `search` |
| `seo_domains` | `ai_seo` | 4 | `$20.61` | `competitors`, `keyword_intersection`, `overview`, `ranked_keywords` |
| `shopee` | `ecommerce` | 13 | `$0.56` | `categories`, `flash_sales`, `home_feed`, `official_shops`, `product_detail`, `product_specs` ... |
| `shopify` | `ecommerce` | 5 | `$0.67` | `collections`, `product_detail`, `products`, `search`, `shop_info` |
| `similarweb` | `ai_seo` | 4 | `$0.64` | `audience`, `competitors`, `search`, `site_traffic` |
| `snapchat` | `social` | 5 | `$1.39` | `highlights`, `profile`, `stories`, `user_posts`, `video` |
| `soundcloud` | `video` | 28 | `$0.83` | `artist`, `artist_albums`, `artist_feed`, `artist_likes`, `artist_links`, `artist_playlists` ... |
| `spotify` | `video` | 13 | `$0.96` | `album`, `artist`, `artist_albums`, `episode`, `lyrics`, `playlist` ... |
| `sspai` | `social` | 4 | `$8.00` | `feed`, `post_detail`, `search`, `tag_posts` |
| `stackoverflow` | `social` | 5 | `$0.64` | `answers`, `post_detail`, `profile`, `search`, `trending` |
| `steam` | `ecommerce` | 3 | `$0.56` | `game_detail`, `news`, `search` |
| `stepstone` | `jobs` | 4 | `$0.56` | `company`, `company_jobs`, `job_detail`, `search` |
| `substack` | `social` | 8 | `$1.39` | `comments`, `notes`, `post`, `post_search`, `profile`, `publication` ... |
| `taobao` | `ecommerce` | 10 | `$3.00` | `category_products`, `product_detail`, `questions`, `questions_v2`, `reviews`, `reviews_v2` ... |
| `taptap` | `ecommerce` | 3 | `$1.54` | `app_detail`, `reviews`, `top_chart` |
| `telegram` | `social` | 10 | `$0.56` | `channel_posts`, `channels_batch`, `group`, `members`, `post_comments`, `post_detail` ... |
| `temu` | `ecommerce` | 2 | `$1.39` | `profile`, `search` |
| `thomasnet` | `lead_gen` | 2 | `$1.39` | `company`, `search` |
| `threads` | `social` | 25 | `$0.56` | `comments`, `communities`, `discover_profiles`, `engagement`, `feed`, `followers` ... |
| `tieba` | `social` | 3 | `$16.04` | `comments`, `forum_posts`, `search` |
| `tiktok` | `social` | 51 | `$0.56` | `ad_library_advertisers`, `ad_library_detail`, `ad_library_search`, `comment_replies`, `comments`, `explore` ... |
| `tokopedia` | `ecommerce` | 17 | `$0.56` | `categories`, `category_products`, `deals`, `product_detail`, `product_rating_summary`, `related_products` ... |
| `toutiao` | `social` | 10 | `$0.56` | `article`, `comment_replies`, `comments`, `hot`, `profile`, `profile_search` ... |
| `trendyol` | `ecommerce` | 17 | `$0.60` | `bought_together`, `categories`, `category_products`, `category_rankings`, `price_history`, `product_detail` ... |
| `tripadvisor` | `travel` | 5 | `$1.39` | `attractions`, `profile`, `restaurants`, `reviews`, `search` |
| `trustpilot` | `lead_gen` | 3 | `$1.39` | `profile`, `reviews`, `search` |
| `truth_social` | `social` | 5 | `$1.39` | `post`, `profile`, `replies`, `trending`, `user_posts` |
| `tumblr` | `social` | 8 | `$0.56` | `community_search`, `post_detail`, `post_notes`, `profile`, `search`, `tag` ... |
| `twitch` | `video` | 7 | `$1.39` | `clips`, `profile`, `search`, `streams`, `top_games`, `top_streams` ... |
| `twitter` | `social` | 40 | `$0.56` | `check_follow`, `check_retweet`, `comments`, `community_info`, `community_members`, `community_moderators` ... |
| `upwork` | `jobs` | 3 | `$0.79` | `freelancers`, `job_detail`, `search` |
| `us_regulations` | `business` | 20 | `$1.11` | `agencies`, `agency_stats`, `cfr_changes`, `cfr_counts`, `cfr_part`, `cfr_search` ... |
| `v2ex` | `social` | 7 | `$0.79` | `comments`, `latest_posts`, `node_posts`, `post_detail`, `profile`, `search` ... |
| `vehicle_data` | `business` | 19 | `$0.56` | `complaint_stats`, `complaints`, `dimensions`, `investigations`, `makes`, `manufacturer_detail` ... |
| `vk` | `social` | 4 | `$1.19` | `community_info`, `community_posts`, `user_posts`, `video_search` |
| `vulnerabilities` | `knowledge` | 16 | `$0.56` | `advisory_detail`, `cve_detail`, `cve_history`, `cve_search`, `cve_triage`, `epss_history` ... |
| `walmart` | `ecommerce` | 11 | `$0.56` | `bestsellers`, `categories`, `category_products`, `product_detail`, `profile`, `ratings` ... |
| `web` | `ai_seo` | 1 | `$1.39` | `search` |
| `web_reader` | `knowledge` | 4 | `$0.56` | `check_robots`, `crawl_site`, `read_url`, `read_urls` |
| `wechat_channels` | `social` | 5 | `$6.81` | `comments`, `profile`, `search`, `user_posts`, `video` |
| `wechat_minigame` | `ecommerce` | 4 | `$0.81` | `app_detail`, `featured`, `search`, `top_chart` |
| `wechat_oa` | `social` | 13 | `$5.56` | `account_articles`, `account_principal`, `account_profile`, `account_search`, `account_today_articles`, `article_comments` ... |
| `weibo` | `social` | 65 | `$0.56` | `ai_search_index`, `article_detail`, `channel_videos`, `checkin_search`, `collection_videos`, `comment_replies` ... |
| `weidian` | `ecommerce` | 4 | `$0.56` | `product_detail`, `reviews`, `shop_info`, `shop_products` |
| `wikipedia` | `knowledge` | 5 | `$0.56` | `article`, `article_search`, `category_members`, `langlinks`, `summary` |
| `wildberries` | `ecommerce` | 6 | `$0.83` | `categories`, `product_detail`, `questions`, `reviews`, `seller_info`, `similar_queries` |
| `xianyu` | `ecommerce` | 9 | `$0.81` | `channel_feed`, `home_feed`, `item_detail`, `search`, `search_suggest`, `seller_info` ... |
| `xiaohongshu` | `social` | 23 | `$5.56` | `comments`, `comments_batch`, `feed_categories`, `followers_list`, `following_list`, `hashtag` ... |
| `xing` | `jobs` | 6 | `$1.39` | `company`, `company_directory`, `company_posts`, `job_detail`, `jobs`, `profile` |
| `yahoo_finance` | `finance` | 11 | `$0.56` | `analyst`, `earnings`, `financials`, `history`, `institutional_holdings`, `news` ... |
| `yandex` | `ai_seo` | 4 | `$1.11` | `image_search`, `market`, `reviews`, `search` |
| `yelp` | `maps` | 3 | `$1.39` | `profile`, `reviews`, `search` |
| `youku` | `video` | 7 | `$1.39` | `channel_feed`, `episodes`, `profile`, `search`, `search_suggest`, `transcript` ... |
| `youtube` | `video` | 32 | `$0.56` | `channel_lives`, `channel_playlists`, `comment_replies`, `comments`, `community_post`, `community_post_comments` ... |
| `zhihu` | `social` | 33 | `$0.56` | `article_comment_config`, `article_relationship`, `collection_contents`, `column_articles`, `column_search`, `comment_replies` ... |
| `zhuanzhuan` | `ecommerce` | 21 | `$3.00` | `bestsellers`, `categories`, `gold_price`, `item_detail`, `market_price`, `model_deals` ... |
| `zillow` | `knowledge` | 6 | `$0.56` | `agent_detail`, `agents`, `profile`, `property_detail`, `search`, `zip_search` |
