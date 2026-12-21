// Package everyinfra provides a zero-dependency official Go client for the EveryInfra Gateway:
// 138 structured public-data platforms (1,142 APIs), 17 live web search & Markdown crawl tools,
// and 9 per-platform video transcript endpoints behind one API key.
package everyinfra

import (
	"bytes"
	"context"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

const (
	DefaultBaseURL      = "https://api.everyinfra.com"
	UserAgent           = "everyinfra-go/0.1.0"
	DefaultTimeout      = 60 * time.Second
	DefaultPollInterval = 3 * time.Second
	DefaultAsyncTimeout = 240 * time.Second
)

// TranscriptPlatformActions maps each supported video platform to its native vertical endpoint action.
var TranscriptPlatformActions = map[string]string{
	"youtube":  "transcript",
	"tiktok":   "transcript",
	"douyin":   "transcript",
	"bilibili": "subtitles",
	"twitter":  "video_transcript",
	"reddit":   "post_transcript",
	"facebook": "post_transcript",
	"linkedin": "transcript",
	"youku":    "transcript",
}

var searchURLTools = map[string]bool{
	"read":    true,
	"map":     true,
	"crawl":   true,
	"lens":    true,
	"similar": true,
}

var searchTargetTools = map[string]bool{
	"harvest": true,
}

var terminalJobStatuses = map[string]bool{
	"succeeded": true,
	"completed": true,
	"failed":    true,
	"cancelled": true,
	"canceled":  true,
	"expired":   true,
	"refunded":  true,
}

var retryableStatusCodes = map[int]bool{
	429: true,
	502: true,
	503: true,
	504: true,
}

// APIError represents an HTTP error returned by the EveryInfra Gateway.
type APIError struct {
	StatusCode int
	Path       string
	Body       string
}

func (e *APIError) Error() string {
	return fmt.Sprintf("everyinfra HTTP %d on %s: %s", e.StatusCode, e.Path, e.Body)
}

// Option configures a Client instance.
type Option func(*Client)

// WithBaseURL overrides the default gateway base URL (https://api.everyinfra.com).
func WithBaseURL(baseURL string) Option {
	return func(c *Client) {
		if trimmed := strings.TrimRight(strings.TrimSpace(baseURL), "/"); trimmed != "" {
			c.baseURL = trimmed
		}
	}
}

// WithHTTPClient supplies a custom *http.Client (useful for proxies or unit testing).
func WithHTTPClient(hc *http.Client) Option {
	return func(c *Client) {
		if hc != nil {
			c.httpClient = hc
		}
	}
}

// WithPollInterval overrides the interval between async job status polls.
func WithPollInterval(d time.Duration) Option {
	return func(c *Client) {
		if d > 0 {
			c.pollInterval = d
		}
	}
}

// WithAsyncTimeout overrides the maximum wait time for async job completion.
func WithAsyncTimeout(d time.Duration) Option {
	return func(c *Client) {
		if d > 0 {
			c.asyncTimeout = d
		}
	}
}

// WithRetryDelays overrides the exponential backoff schedule for 429/502/503/504 responses.
func WithRetryDelays(delays []time.Duration) Option {
	return func(c *Client) {
		c.retryDelays = append([]time.Duration(nil), delays...)
	}
}

// Client is a zero-dependency EveryInfra API client with automatic Idempotency-Key,
// exponential backoff on transient errors, and async job polling.
type Client struct {
	apiKey       string
	baseURL      string
	httpClient   *http.Client
	pollInterval time.Duration
	asyncTimeout time.Duration
	retryDelays  []time.Duration
}

// NewClient constructs a Client using apiKey, falling back to EVERYINFRA_API_KEY env var.
func NewClient(apiKey string, opts ...Option) (*Client, error) {
	key := strings.TrimSpace(apiKey)
	if key == "" {
		key = strings.TrimSpace(os.Getenv("EVERYINFRA_API_KEY"))
	}
	if key == "" {
		return nil, errors.New("missing EVERYINFRA_API_KEY; create one at https://everyinfra.com/app?ref=d1-go-sdk-b1")
	}
	c := &Client{
		apiKey:       key,
		baseURL:      DefaultBaseURL,
		httpClient:   &http.Client{Timeout: DefaultTimeout},
		pollInterval: DefaultPollInterval,
		asyncTimeout: DefaultAsyncTimeout,
		retryDelays:  []time.Duration{2 * time.Second, 5 * time.Second, 12 * time.Second},
	}
	for _, opt := range opts {
		opt(c)
	}
	return c, nil
}

func makeIdempotencyKey() string {
	var b [8]byte
	_, _ = rand.Read(b[:])
	return "go-" + hex.EncodeToString(b[:])
}

func sleepCtx(ctx context.Context, d time.Duration) error {
	if d <= 0 {
		return nil
	}
	t := time.NewTimer(d)
	defer t.Stop()
	select {
	case <-ctx.Done():
		return ctx.Err()
	case <-t.C:
		return nil
	}
}

func (c *Client) doJSON(ctx context.Context, method, path string, body any, idemKey string) (map[string]any, error) {
	var payload []byte
	var err error
	if body != nil {
		payload, err = json.Marshal(body)
		if err != nil {
			return nil, fmt.Errorf("marshal request body: %w", err)
		}
	}

	maxAttempts := len(c.retryDelays) + 1
	var lastErr error

	for attempt := 0; attempt < maxAttempts; attempt++ {
		var bodyReader io.Reader
		if payload != nil {
			bodyReader = bytes.NewReader(payload)
		}
		req, err := http.NewRequestWithContext(ctx, method, c.baseURL+path, bodyReader)
		if err != nil {
			return nil, err
		}
		req.Header.Set("Authorization", "Bearer "+c.apiKey)
		req.Header.Set("Accept", "application/json")
		req.Header.Set("User-Agent", UserAgent)
		if payload != nil {
			req.Header.Set("Content-Type", "application/json")
		}
		if idemKey != "" {
			req.Header.Set("Idempotency-Key", idemKey)
		}

		resp, err := c.httpClient.Do(req)
		if err != nil {
			lastErr = err
			if attempt < len(c.retryDelays) {
				if sErr := sleepCtx(ctx, c.retryDelays[attempt]); sErr != nil {
					return nil, sErr
				}
				continue
			}
			return nil, fmt.Errorf("everyinfra network error on %s: %w", path, err)
		}

		raw, readErr := io.ReadAll(resp.Body)
		_ = resp.Body.Close()
		if readErr != nil {
			return nil, fmt.Errorf("read response on %s: %w", path, readErr)
		}

		if retryableStatusCodes[resp.StatusCode] && attempt < len(c.retryDelays) {
			lastErr = &APIError{StatusCode: resp.StatusCode, Path: path, Body: truncate(string(raw), 400)}
			if sErr := sleepCtx(ctx, c.retryDelays[attempt]); sErr != nil {
				return nil, sErr
			}
			continue
		}

		if resp.StatusCode >= 400 {
			return nil, &APIError{
				StatusCode: resp.StatusCode,
				Path:       path,
				Body:       truncate(string(raw), 400),
			}
		}

		if len(bytes.TrimSpace(raw)) == 0 {
			return map[string]any{}, nil
		}
		var out map[string]any
		if err := json.Unmarshal(raw, &out); err != nil {
			return nil, fmt.Errorf("decode JSON on %s: %w", path, err)
		}
		return out, nil
	}
	return nil, lastErr
}

func truncate(s string, max int) string {
	if len(s) <= max {
		return s
	}
	return s[:max]
}

func extractJobIDAndStatus(resp map[string]any) (string, string) {
	jobID, _ := resp["job_id"].(string)
	status, _ := resp["status"].(string)
	if data, ok := resp["data"].(map[string]any); ok {
		if jobID == "" {
			jobID, _ = data["job_id"].(string)
		}
		if status == "" {
			status, _ = data["status"].(string)
		}
	}
	return jobID, strings.ToLower(strings.TrimSpace(status))
}

func (c *Client) maybePoll(ctx context.Context, resp map[string]any) (map[string]any, error) {
	jobID, status := extractJobIDAndStatus(resp)
	if jobID == "" || terminalJobStatuses[status] {
		return resp, nil
	}

	deadline := time.Now().Add(c.asyncTimeout)
	pollPath := "/api/v1/jobs/" + url.PathEscape(jobID)

	for time.Now().Before(deadline) {
		if err := sleepCtx(ctx, c.pollInterval); err != nil {
			return nil, err
		}
		pollResp, err := c.doJSON(ctx, http.MethodGet, pollPath, nil, "")
		if err != nil {
			return nil, err
		}
		_, pStatus := extractJobIDAndStatus(pollResp)
		if terminalJobStatuses[pStatus] {
			return pollResp, nil
		}
	}
	return nil, fmt.Errorf("everyinfra async job %q timed out after %s", jobID, c.asyncTimeout)
}

// CallData invokes any of EveryInfra's 1,142 structured data capabilities across 138 platforms.
// Pass mode="" (default), "sync", or "async". Async jobs are automatically polled to completion.
func (c *Client) CallData(ctx context.Context, platform, action string, params map[string]any, mode string) (map[string]any, error) {
	if params == nil {
		params = map[string]any{}
	}
	body := map[string]any{
		"platform": strings.ToLower(strings.TrimSpace(platform)),
		"action":   strings.TrimSpace(action),
		"params":   params,
	}
	if m := strings.TrimSpace(mode); m != "" {
		body["mode"] = m
	}
	resp, err := c.doJSON(ctx, http.MethodPost, "/api/v1/social", body, makeIdempotencyKey())
	if err != nil {
		return nil, err
	}
	if strings.EqualFold(strings.TrimSpace(mode), "sync") {
		return resp, nil
	}
	return c.maybePoll(ctx, resp)
}

// Search invokes one of EveryInfra's 17 live search & page-retrieval tools.
// Primary input is automatically routed to strict OpenAPI keys:
// q (web/deep/news/forum/scholar/shopping/places/media/suggest/semantic/crosscheck),
// url (read/map/crawl/lens/similar), or target (harvest).
func (c *Client) Search(ctx context.Context, tool, queryOrURL string, extra map[string]any) (map[string]any, error) {
	t := strings.ToLower(strings.TrimSpace(tool))
	if t == "" {
		t = "web"
	}
	params := map[string]any{}
	for k, v := range extra {
		params[k] = v
	}
	if trimmed := strings.TrimSpace(queryOrURL); trimmed != "" {
		switch {
		case searchURLTools[t]:
			if _, ok := params["url"]; !ok {
				params["url"] = trimmed
			}
		case searchTargetTools[t]:
			if _, ok := params["target"]; !ok {
				params["target"] = trimmed
			}
		default:
			if _, ok := params["q"]; !ok {
				params["q"] = trimmed
			}
		}
	}
	resp, err := c.doJSON(ctx, http.MethodPost, "/api/v1/search", map[string]any{
		"tool":   t,
		"params": params,
	}, makeIdempotencyKey())
	if err != nil {
		return nil, err
	}
	return c.maybePoll(ctx, resp)
}

// ReadWebpage extracts clean Markdown (mode="read" or "scrape"), lists site URLs (mode="map"),
// or crawls multiple pages (mode="crawl") at $0.69/1K — drop-in replacement for Firecrawl v1 HTTP 410.
func (c *Client) ReadWebpage(ctx context.Context, targetURL, mode string, num int, instructions string) (map[string]any, error) {
	m := strings.ToLower(strings.TrimSpace(mode))
	if m == "" || m == "scrape" {
		m = "read"
	}
	if m != "read" && m != "map" && m != "crawl" {
		return nil, fmt.Errorf("unsupported mode %q: use read, map, or crawl", mode)
	}
	extra := map[string]any{}
	if num > 0 && (m == "map" || m == "crawl") {
		extra["num"] = num
	}
	if strings.TrimSpace(instructions) != "" && m == "crawl" {
		extra["instructions"] = strings.TrimSpace(instructions)
	}
	return c.Search(ctx, m, targetURL, extra)
}

// ExtractVideoTranscript fetches platform-native video transcripts or subtitles across 9 platforms
// ($0.56/1K native captions; $2.50/1K min long-video ASR).
func (c *Client) ExtractVideoTranscript(ctx context.Context, platform, videoURL string) (map[string]any, error) {
	plat := strings.ToLower(strings.TrimSpace(platform))
	action, ok := TranscriptPlatformActions[plat]
	if !ok {
		return nil, fmt.Errorf("unsupported transcript platform %q", platform)
	}
	return c.CallData(ctx, plat, action, map[string]any{"url": strings.TrimSpace(videoURL)}, "")
}

// ListCatalog lists all 138 platforms (when platform=="") or inspects a single platform's actions and USD prices.
func (c *Client) ListCatalog(ctx context.Context, platform string) (map[string]any, error) {
	path := "/api/v1/social/catalog?compact=1"
	if p := strings.ToLower(strings.TrimSpace(platform)); p != "" {
		path = "/api/v1/social/catalog?platform=" + url.QueryEscape(p)
	}
	return c.doJSON(ctx, http.MethodGet, path, nil, "")
}

// GetAccount returns USD balance, rate limit, and recent 24-hour usage ($0).
func (c *Client) GetAccount(ctx context.Context) (map[string]any, error) {
	return c.doJSON(ctx, http.MethodGet, "/api/v1/account", nil, "")
}
