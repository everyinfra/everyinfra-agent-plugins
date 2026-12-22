//! Official Rust SDK for EveryInfra (139 platforms / 1,151 APIs, 17 live search tools,
//! TwitterAPI.io HTTP 410 drop-in, Firecrawl v1 410 Markdown reader, and 9-platform video transcripts).

use std::time::Duration;
use reqwest::{Client, Method, StatusCode};
use serde_json::{json, Value};
use thiserror::Error;
use uuid::Uuid;

pub const DEFAULT_BASE_URL: &str = "https://api.everyinfra.com";

#[derive(Debug, Error)]
pub enum EveryInfraError {
    #[error("Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?utm_source=crates&utm_medium=sdk&utm_campaign=d1-rust-sdk&arm=b1")]
    MissingApiKey,
    #[error("Unsupported video transcript platform '{0}'. Supported: bilibili, douyin, facebook, linkedin, reddit, tiktok, twitter, youku, youtube")]
    UnsupportedTranscriptPlatform(String),
    #[error("EveryInfra HTTP {status}: {body}")]
    Http { status: u16, body: String },
    #[error("Async job '{0}' timed out")]
    JobTimeout(String),
    #[error("Transport error: {0}")]
    Transport(#[from] reqwest::Error),
}

pub fn transcript_action(platform: &str) -> Option<&'static str> {
    match platform.trim().to_ascii_lowercase().as_str() {
        "youtube" | "tiktok" | "douyin" | "linkedin" | "youku" => Some("transcript"),
        "bilibili" => Some("subtitles"),
        "twitter" => Some("video_transcript"),
        "reddit" | "facebook" => Some("post_transcript"),
        _ => None,
    }
}

#[derive(Clone, Debug)]
pub struct EveryInfraClient {
    api_key: String,
    base_url: String,
    http: Client,
    retry_delays_ms: Vec<u64>,
    poll_interval_ms: u64,
    max_polls: usize,
}

impl EveryInfraClient {
    pub fn new(api_key: impl Into<String>) -> Result<Self, EveryInfraError> {
        let key = api_key.into().trim().to_string();
        if key.is_empty() {
            return Err(EveryInfraError::MissingApiKey);
        }
        Ok(Self {
            api_key: key,
            base_url: DEFAULT_BASE_URL.to_string(),
            http: Client::builder()
                .user_agent("everyinfra-rust-sdk/0.1.0")
                .timeout(Duration::from_secs(90))
                .build()?,
            retry_delays_ms: vec![1000, 3000, 8000],
            poll_interval_ms: 2500,
            max_polls: 60,
        })
    }

    pub fn from_env() -> Result<Self, EveryInfraError> {
        let key = std::env::var("EVERYINFRA_API_KEY").unwrap_or_default();
        Self::new(key)
    }

    pub fn with_base_url(mut self, base_url: impl Into<String>) -> Self {
        self.base_url = base_url.into().trim_end_matches('/').to_string();
        self
    }

    pub async fn request(
        &self,
        method: Method,
        path: &str,
        body: Option<Value>,
        auto_poll: bool,
    ) -> Result<Value, EveryInfraError> {
        let idem = if method == Method::POST {
            Some(format!("rs-{}", Uuid::new_v4().simple()))
        } else {
            None
        };
        let initial = self.send_with_retry(method, path, body, idem.as_deref()).await?;
        if !auto_poll {
            return Ok(initial);
        }

        let job_id = initial
            .get("job_id")
            .and_then(Value::as_str)
            .or_else(|| initial.get("data").and_then(|d| d.get("job_id")).and_then(Value::as_str))
            .map(str::to_string);

        let status = initial
            .get("status")
            .and_then(Value::as_str)
            .or_else(|| initial.get("data").and_then(|d| d.get("status")).and_then(Value::as_str))
            .unwrap_or("")
            .to_ascii_lowercase();

        let in_progress = |s: &str| matches!(s, "" | "queued" | "pending" | "running" | "in_progress" | "processing");

        if let Some(jid) = job_id {
            if in_progress(&status) {
                for _ in 0..self.max_polls {
                    tokio::time::sleep(Duration::from_millis(self.poll_interval_ms)).await;
                    let poll = self
                        .send_with_retry(Method::GET, &format!("/api/v1/jobs/{jid}"), None, None)
                        .await?;
                    let p_status = poll
                        .get("status")
                        .and_then(Value::as_str)
                        .or_else(|| poll.get("data").and_then(|d| d.get("status")).and_then(Value::as_str))
                        .unwrap_or("")
                        .to_ascii_lowercase();
                    if !p_status.is_empty() && !in_progress(&p_status) {
                        return Ok(poll);
                    }
                }
                return Err(EveryInfraError::JobTimeout(jid));
            }
        }
        Ok(initial)
    }

    async fn send_with_retry(
        &self,
        method: Method,
        path: &str,
        body: Option<Value>,
        idem: Option<&str>,
    ) -> Result<Value, EveryInfraError> {
        let url = format!("{}{}", self.base_url, path);
        let attempts = self.retry_delays_ms.len() + 1;
        for attempt in 0..attempts {
            let mut req = self.http.request(method.clone(), &url).bearer_auth(&self.api_key);
            if let Some(k) = idem {
                req = req.header("Idempotency-Key", k);
            }
            if let Some(ref b) = body {
                req = req.json(b);
            }
            let resp = req.send().await?;
            let status = resp.status();
            let retryable = matches!(
                status,
                StatusCode::TOO_MANY_REQUESTS
                    | StatusCode::BAD_GATEWAY
                    | StatusCode::SERVICE_UNAVAILABLE
                    | StatusCode::GATEWAY_TIMEOUT
            );
            if retryable && attempt < self.retry_delays_ms.len() {
                tokio::time::sleep(Duration::from_millis(self.retry_delays_ms[attempt])).await;
                continue;
            }
            let text = resp.text().await?;
            if !status.is_success() {
                return Err(EveryInfraError::Http {
                    status: status.as_u16(),
                    body: text.chars().take(300).collect(),
                });
            }
            if text.trim().is_empty() {
                return Ok(json!({}));
            }
            return Ok(serde_json::from_str(&text).unwrap_or_else(|_| json!({ "raw": text })));
        }
        Err(EveryInfraError::Http {
            status: 503,
            body: "Retries exhausted".to_string(),
        })
    }

    /// Call any of EveryInfra's 139 platforms (1,151 structured data APIs).
    pub async fn social(&self, platform: &str, action: &str, params: Value) -> Result<Value, EveryInfraError> {
        self.request(
            Method::POST,
            "/api/v1/social",
            Some(json!({ "platform": platform, "action": action, "params": params })),
            true,
        )
        .await
    }

    /// Execute any of 17 search tools (Google Custom Search JSON API Jan 1, 2027 EOL replacement).
    pub async fn search(&self, tool: &str, query: &str, num: u32) -> Result<Value, EveryInfraError> {
        self.request(
            Method::POST,
            "/api/v1/search",
            Some(json!({ "tool": tool, "params": { "q": query, "num": num } })),
            true,
        )
        .await
    }

    /// Read clean LLM-ready Markdown ('read'), discover sitemap ('map'), or crawl ('crawl').
    pub async fn web_reader(&self, url: &str, mode: &str) -> Result<Value, EveryInfraError> {
        let param_key = if mode == "crawl" { "target" } else { "url" };
        self.request(
            Method::POST,
            "/api/v1/search",
            Some(json!({ "tool": mode, "params": { param_key: url } })),
            true,
        )
        .await
    }

    /// Search public X (Twitter) posts ($0.79/1K; TwitterAPI.io HTTP 410 drop-in).
    pub async fn x_search(&self, keyword: &str) -> Result<Value, EveryInfraError> {
        self.social("twitter", "search", json!({ "keyword": keyword })).await
    }

    /// Fetch public X (Twitter) user timeline posts ($0.56/1K).
    pub async fn x_user_posts(&self, username: &str) -> Result<Value, EveryInfraError> {
        let clean = username.trim().trim_start_matches('@');
        self.social("twitter", "user_posts", json!({ "username": clean })).await
    }

    /// Extract platform-native video captions ($0.56/1K) or long-video ASR ($2.50/1K min) across 9 platforms.
    pub async fn video_transcript(&self, platform: &str, url: &str) -> Result<Value, EveryInfraError> {
        let action = transcript_action(platform)
            .ok_or_else(|| EveryInfraError::UnsupportedTranscriptPlatform(platform.to_string()))?;
        self.social(&platform.trim().to_ascii_lowercase(), action, json!({ "url": url }))
            .await
    }

    /// Retrieve current USD balance, spend caps, and rate limits.
    pub async fn account(&self) -> Result<Value, EveryInfraError> {
        self.request(Method::GET, "/api/v1/account", None, false).await
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn maps_all_9_vertical_transcript_platforms() {
        assert_eq!(transcript_action("youtube"), Some("transcript"));
        assert_eq!(transcript_action("tiktok"), Some("transcript"));
        assert_eq!(transcript_action("douyin"), Some("transcript"));
        assert_eq!(transcript_action("bilibili"), Some("subtitles"));
        assert_eq!(transcript_action("twitter"), Some("video_transcript"));
        assert_eq!(transcript_action("reddit"), Some("post_transcript"));
        assert_eq!(transcript_action("facebook"), Some("post_transcript"));
        assert_eq!(transcript_action("linkedin"), Some("transcript"));
        assert_eq!(transcript_action("youku"), Some("transcript"));
        assert_eq!(transcript_action("vimeo"), None);
    }

    #[test]
    fn rejects_empty_api_key() {
        assert!(matches!(EveryInfraClient::new("   "), Err(EveryInfraError::MissingApiKey)));
    }

    #[tokio::test]
    async fn rejects_unsupported_transcript_platform() {
        let client = EveryInfraClient::new("ei_test_rust").unwrap();
        let err = client.video_transcript("vimeo", "https://vimeo.com/1").await.unwrap_err();
        assert!(matches!(err, EveryInfraError::UnsupportedTranscriptPlatform(_)));
    }
}
