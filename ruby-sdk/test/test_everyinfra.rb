# frozen_string_literal: true

require "minitest/autorun"
require_relative "../lib/everyinfra"

class EveryInfraClientTest < Minitest::Test
  def test_requires_api_key
    prev = ENV.delete("EVERYINFRA_API_KEY")
    assert_raises(ArgumentError) { EveryInfra::Client.new }
  ensure
    ENV["EVERYINFRA_API_KEY"] = prev if prev
  end

  def test_search_strict_param_routing_and_idempotency_key
    calls = []
    runner = lambda do |method, url, headers, payload|
      calls << { method: method, url: url, headers: headers, body: JSON.parse(payload) }
      [200, JSON.generate({ "results" => [{ "title" => "Ruby OK" }] })]
    end

    c = EveryInfra::Client.new(api_key: "ei_test_key", retry_delays: [], http_runner: runner)
    c.search("everyinfra ruby sdk", tool: "web", extra: { num: 5 })
    c.search("https://everyinfra.com/en/docs", tool: "read")
    c.search("https://example.com", tool: "harvest")

    assert_equal 3, calls.length
    assert calls[0][:headers]["Idempotency-Key"]
    assert_equal({ "tool" => "web", "params" => { "num" => 5, "q" => "everyinfra ruby sdk" } }, calls[0][:body])
    assert_equal({ "tool" => "read", "params" => { "url" => "https://everyinfra.com/en/docs" } }, calls[1][:body])
    assert_equal({ "tool" => "harvest", "params" => { "target" => "https://example.com" } }, calls[2][:body])
  end

  def test_read_webpage_firecrawl_410_drop_in
    bodies = []
    runner = lambda do |_method, _url, _headers, payload|
      bodies << JSON.parse(payload)
      [200, JSON.generate({ "results" => [{ "content" => "# Docs" }] })]
    end

    c = EveryInfra::Client.new(api_key: "ei_test_key", http_runner: runner)
    c.read_webpage(url: "https://everyinfra.com/en/docs", mode: "scrape")
    c.read_webpage(url: "https://everyinfra.com/en/docs", mode: "crawl", num: 5, instructions: "pricing")

    assert_equal({ "tool" => "read", "params" => { "url" => "https://everyinfra.com/en/docs" } }, bodies[0])
    assert_equal(
      { "tool" => "crawl", "params" => { "url" => "https://everyinfra.com/en/docs", "num" => 5, "instructions" => "pricing" } },
      bodies[1]
    )
    assert_raises(ArgumentError) { c.read_webpage(url: "https://example.com", mode: "invalid") }
  end

  def test_retry_503_and_async_polling
    n = 0
    runner = lambda do |_method, url, _headers, _payload|
      n += 1
      return [503, '{"detail":"transient"}'] if n == 1
      return [202, '{"job_id":"job_rb","status":"queued"}'] if n == 2 && url.end_with?("/api/v1/social")
      return [200, '{"job_id":"job_rb","status":"succeeded","data":[{"ok":true}]}'] if url.end_with?("/api/v1/jobs/job_rb")

      [404, '{"detail":"not found"}']
    end

    c = EveryInfra::Client.new(
      api_key: "ei_test_key",
      poll_interval: 0.001,
      async_timeout: 2.0,
      retry_delays: [0.001],
      http_runner: runner
    )
    res = c.call_data(platform: "xiaohongshu", action: "search", params: { "keyword" => "camping" })
    assert_equal "succeeded", res["status"]
    assert_equal 3, n
  end

  def test_extract_video_transcript_vertical_routing
    assert_equal 9, EveryInfra::TRANSCRIPT_PLATFORM_ACTIONS.length
    last_body = nil
    runner = lambda do |_method, _url, _headers, payload|
      last_body = JSON.parse(payload)
      [200, '{"data":{"transcript":"hello"}}']
    end

    c = EveryInfra::Client.new(api_key: "ei_test_key", http_runner: runner)
    c.extract_video_transcript(platform: "bilibili", url: "https://www.bilibili.com/video/BV1xx")
    assert_equal(
      { "platform" => "bilibili", "action" => "subtitles", "params" => { "url" => "https://www.bilibili.com/video/BV1xx" } },
      last_body
    )
    assert_raises(ArgumentError) { c.extract_video_transcript(platform: "unsupported", url: "https://example.com") }
  end
end
