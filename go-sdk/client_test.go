package everyinfra

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"sync/atomic"
	"testing"
	"time"
)

func TestNewClientRequiresAPIKey(t *testing.T) {
	t.Setenv("EVERYINFRA_API_KEY", "")
	if _, err := NewClient(""); err == nil {
		t.Fatalf("expected error when API key is empty")
	}
}

func TestSearchStrictParamRouting(t *testing.T) {
	var bodies []map[string]any
	var sawIdem atomic.Int32

	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("Idempotency-Key") != "" {
			sawIdem.Add(1)
		}
		var b map[string]any
		if err := json.NewDecoder(r.Body).Decode(&b); err != nil {
			t.Fatalf("decode body: %v", err)
		}
		bodies = append(bodies, b)
		_ = json.NewEncoder(w).Encode(map[string]any{"results": []any{}})
	}))
	defer srv.Close()

	c, err := NewClient("ei_test_key", WithBaseURL(srv.URL), WithRetryDelays(nil))
	if err != nil {
		t.Fatal(err)
	}

	ctx := context.Background()
	if _, err := c.Search(ctx, "web", "everyinfra go sdk", map[string]any{"num": 5}); err != nil {
		t.Fatal(err)
	}
	if _, err := c.Search(ctx, "read", "https://everyinfra.com/en/docs", nil); err != nil {
		t.Fatal(err)
	}
	if _, err := c.Search(ctx, "harvest", "https://example.com", nil); err != nil {
		t.Fatal(err)
	}

	if sawIdem.Load() != 3 {
		t.Fatalf("expected 3 Idempotency-Key headers, got %d", sawIdem.Load())
	}
	p0 := bodies[0]["params"].(map[string]any)
	if p0["q"] != "everyinfra go sdk" {
		t.Fatalf("expected q param for web, got %+v", p0)
	}
	p1 := bodies[1]["params"].(map[string]any)
	if p1["url"] != "https://everyinfra.com/en/docs" {
		t.Fatalf("expected url param for read, got %+v", p1)
	}
	p2 := bodies[2]["params"].(map[string]any)
	if p2["target"] != "https://example.com" {
		t.Fatalf("expected target param for harvest, got %+v", p2)
	}
}

func TestReadWebpageAndValidation(t *testing.T) {
	var lastBody map[string]any
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		_ = json.NewDecoder(r.Body).Decode(&lastBody)
		_ = json.NewEncoder(w).Encode(map[string]any{"results": []any{map[string]any{"content": "# Docs"}}})
	}))
	defer srv.Close()

	c, _ := NewClient("ei_test_key", WithBaseURL(srv.URL))
	if _, err := c.ReadWebpage(context.Background(), "https://everyinfra.com/en/docs", "scrape", 0, ""); err != nil {
		t.Fatal(err)
	}
	if lastBody["tool"] != "read" {
		t.Fatalf("expected scrape alias -> read, got %v", lastBody["tool"])
	}
	if _, err := c.ReadWebpage(context.Background(), "https://everyinfra.com/en/docs", "crawl", 5, "pricing"); err != nil {
		t.Fatal(err)
	}
	params := lastBody["params"].(map[string]any)
	if lastBody["tool"] != "crawl" || params["instructions"] != "pricing" {
		t.Fatalf("unexpected crawl payload: %+v", lastBody)
	}
	if _, err := c.ReadWebpage(context.Background(), "https://example.com", "invalid", 0, ""); err == nil {
		t.Fatalf("expected error on invalid mode")
	}
}

func TestRetry503AndAsyncJobPolling(t *testing.T) {
	var calls atomic.Int32
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		n := calls.Add(1)
		if n == 1 {
			w.WriteHeader(http.StatusServiceUnavailable)
			_, _ = w.Write([]byte(`{"detail":"transient"}`))
			return
		}
		if n == 2 && r.URL.Path == "/api/v1/social" {
			w.WriteHeader(http.StatusAccepted)
			_ = json.NewEncoder(w).Encode(map[string]any{"job_id": "job_99", "status": "queued"})
			return
		}
		if r.URL.Path == "/api/v1/jobs/job_99" {
			_ = json.NewEncoder(w).Encode(map[string]any{"job_id": "job_99", "status": "succeeded", "data": []any{"ok"}})
			return
		}
		w.WriteHeader(http.StatusNotFound)
	}))
	defer srv.Close()

	c, _ := NewClient(
		"ei_test_key",
		WithBaseURL(srv.URL),
		WithPollInterval(5*time.Millisecond),
		WithAsyncTimeout(2*time.Second),
		WithRetryDelays([]time.Duration{5 * time.Millisecond}),
	)

	res, err := c.CallData(context.Background(), "xiaohongshu", "search", map[string]any{"keyword": "camping"}, "")
	if err != nil {
		t.Fatal(err)
	}
	if res["status"] != "succeeded" || calls.Load() != 3 {
		t.Fatalf("expected 3 calls and succeeded status, got calls=%d res=%+v", calls.Load(), res)
	}
}

func TestExtractVideoTranscriptVerticalRouting(t *testing.T) {
	if len(TranscriptPlatformActions) != 9 {
		t.Fatalf("expected 9 transcript platforms, got %d", len(TranscriptPlatformActions))
	}
	var got map[string]any
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		_ = json.NewDecoder(r.Body).Decode(&got)
		_ = json.NewEncoder(w).Encode(map[string]any{"data": map[string]any{"transcript": "hello"}})
	}))
	defer srv.Close()

	c, _ := NewClient("ei_test_key", WithBaseURL(srv.URL))
	if _, err := c.ExtractVideoTranscript(context.Background(), "bilibili", "https://www.bilibili.com/video/BV1xx"); err != nil {
		t.Fatal(err)
	}
	if got["platform"] != "bilibili" || got["action"] != "subtitles" {
		t.Fatalf("unexpected transcript call: %+v", got)
	}
	if _, err := c.ExtractVideoTranscript(context.Background(), "unknown", "https://example.com"); err == nil {
		t.Fatalf("expected error on unsupported transcript platform")
	}
}
