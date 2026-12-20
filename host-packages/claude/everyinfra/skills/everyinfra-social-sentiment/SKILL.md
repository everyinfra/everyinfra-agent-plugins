---
name: everyinfra-social-sentiment
description: Monitor brand mentions, creator collaborations, and audience comment sentiment across Xiaohongshu (RedNote), Douyin, TikTok, Instagram, and Reddit via EveryInfra structured APIs. Use for brand crisis monitoring, KOL vetting, or campaign tracking.
---

# EveryInfra social sentiment & creator monitoring

Use `everyinfra_call` to gather structured posts, comments, and creator metrics across social platforms behind one API key.

1. For Xiaohongshu (RedNote) workflows, prefer the 6 high-signal sync actions without cookies:
   - `xiaohongshu/search` for keyword and brand mention discovery
   - `xiaohongshu/comments_batch` for batch comment export across note URLs
   - `xiaohongshu/pgy_content_square` for Pugongying creator and commercial collaboration vetting
   - `xiaohongshu/search_users`, `xiaohongshu/user_posts`, and `xiaohongshu/trending` for competitor and creator tracking
2. For global or short-video campaigns, pair with `tiktok`, `douyin`, `instagram`, `youtube`, or `reddit` actions verified against `everyinfra_list_capabilities`.
3. Cluster comments by sentiment polarity, recurring objection, and conversion intent, preserving original post/comment IDs and timestamps so alerts stay auditable.
4. Keep batch sizes explicit and confirm the desired page limit with the user before paginating deep comment threads.
