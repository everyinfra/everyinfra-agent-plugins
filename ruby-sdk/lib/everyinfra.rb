# frozen_string_literal: true

require "json"
require "net/http"
require "securerandom"
require "uri"

module EveryInfra
  VERSION = "0.1.0"
  DEFAULT_BASE_URL = "https://api.everyinfra.com"
  USER_AGENT = "everyinfra-ruby/#{VERSION}"
  RETRYABLE_STATUS_CODES = [429, 502, 503, 504].freeze
  DEFAULT_RETRY_DELAYS = [2.0, 5.0, 12.0].freeze
  TERMINAL_JOB_STATUSES = %w[succeeded completed failed cancelled canceled expired refunded].freeze
  SEARCH_URL_TOOLS = %w[read map crawl lens similar].freeze
  SEARCH_TARGET_TOOLS = %w[harvest].freeze

  TRANSCRIPT_PLATFORM_ACTIONS = {
    "youtube" => "transcript",
    "tiktok" => "transcript",
    "douyin" => "transcript",
    "bilibili" => "subtitles",
    "twitter" => "video_transcript",
    "reddit" => "post_transcript",
    "facebook" => "post_transcript",
    "linkedin" => "transcript",
    "youku" => "transcript"
  }.freeze

  class APIError < StandardError
    attr_reader :status_code, :path, :body

    def initialize(message, status_code: nil, path: nil, body: nil)
      super(message)
      @status_code = status_code
      @path = path
      @body = body
    end
  end

  # Zero-dependency official Ruby client for the EveryInfra Gateway:
  # 138 structured public-data platforms (1,142 APIs), 17 live web search & Markdown crawl tools,
  # and 9 per-platform video transcript endpoints behind one API key.
  class Client
    def initialize(
      api_key: nil,
      base_url: DEFAULT_BASE_URL,
      timeout: 60,
      poll_interval: 3.0,
      async_timeout: 240.0,
      retry_delays: DEFAULT_RETRY_DELAYS,
      http_runner: nil
    )
      key = (api_key || ENV["EVERYINFRA_API_KEY"] || "").strip
      if key.empty?
        raise ArgumentError, "Missing EVERYINFRA_API_KEY; create one at https://everyinfra.com/app?ref=d1-ruby-sdk-b1"
      end

      @api_key = key
      @base_url = base_url.to_s.sub(%r{/+\z}, "")
      @timeout = timeout
      @poll_interval = poll_interval
      @async_timeout = async_timeout
      @retry_delays = Array(retry_delays)
      @http_runner = http_runner
    end

    # Call any of EveryInfra's 1,142 structured data APIs across 138 platforms.
    def call_data(platform:, action:, params: {}, mode: nil)
      body = {
        "platform" => platform.to_s.strip.downcase,
        "action" => action.to_s.strip,
        "params" => params || {}
      }
      body["mode"] = mode.to_s.strip if mode && !mode.to_s.strip.empty?

      resp = request("POST", "/api/v1/social", body: body, idempotency_key: make_idempotency_key)
      return resp if mode.to_s.strip.casecmp("sync").zero?

      maybe_poll(resp)
    end

    # Run any of EveryInfra's 17 live search & page-retrieval tools with strict OpenAPI key routing.
    def search(query_or_url, tool: "web", extra: {})
      t = tool.to_s.strip.downcase
      t = "web" if t.empty?
      params = (extra || {}).transform_keys(&:to_s)
      val = query_or_url.to_s.strip
      unless val.empty?
        if SEARCH_URL_TOOLS.include?(t)
          params["url"] ||= val
        elsif SEARCH_TARGET_TOOLS.include?(t)
          params["target"] ||= val
        else
          params["q"] ||= val
        end
      end

      resp = request(
        "POST",
        "/api/v1/search",
        body: { "tool" => t, "params" => params },
        idempotency_key: make_idempotency_key
      )
      maybe_poll(resp)
    end

    # Clean Markdown extraction (read/scrape), site URL mapping (map), or multi-page crawl (crawl) at $0.69/1K.
    def read_webpage(url:, mode: "read", num: nil, instructions: nil)
      m = mode.to_s.strip.downcase
      m = "read" if m.empty? || m == "scrape"
      unless %w[read map crawl].include?(m)
        raise ArgumentError, "Unsupported mode '#{mode}'. Use 'read', 'map', or 'crawl'."
      end

      extra = {}
      extra["num"] = num.to_i if num && %w[map crawl].include?(m)
      extra["instructions"] = instructions.to_s.strip if instructions && !instructions.to_s.strip.empty? && m == "crawl"
      search(url, tool: m, extra: extra)
    end

    # Extract platform-native video transcripts/subtitles across 9 video platforms.
    def extract_video_transcript(platform:, url:)
      plat = platform.to_s.strip.downcase
      action = TRANSCRIPT_PLATFORM_ACTIONS[plat]
      unless action
        raise ArgumentError, "Unsupported transcript platform '#{platform}'. Supported: #{TRANSCRIPT_PLATFORM_ACTIONS.keys.sort.join(', ')}"
      end

      call_data(platform: plat, action: action, params: { "url" => url.to_s.strip })
    end

    # List all 138 platforms (compact) or inspect one platform's actions and USD prices.
    def list_catalog(platform: nil)
      p = platform.to_s.strip.downcase
      path = p.empty? ? "/api/v1/social/catalog?compact=1" : "/api/v1/social/catalog?platform=#{URI.encode_www_form_component(p)}"
      request("GET", path)
    end

    # Inspect USD balance, rate limit, and 24-hour usage ($0).
    def account
      request("GET", "/api/v1/account")
    end

    private

    def make_idempotency_key
      "rb-#{SecureRandom.hex(8)}"
    end

    def request(method, path, body: nil, idempotency_key: nil)
      headers = {
        "Authorization" => "Bearer #{@api_key}",
        "Accept" => "application/json",
        "User-Agent" => USER_AGENT
      }
      headers["Content-Type"] = "application/json" if body
      headers["Idempotency-Key"] = idempotency_key if idempotency_key

      payload = body ? JSON.generate(body) : nil
      max_attempts = @retry_delays.length + 1
      last_err = nil

      max_attempts.times do |attempt|
        status, raw = perform_http(method, "#{@base_url}#{path}", headers, payload)
        if RETRYABLE_STATUS_CODES.include?(status) && attempt < @retry_delays.length
          sleep(@retry_delays[attempt]) if @retry_delays[attempt].positive?
          next
        end
        if status >= 400
          raise APIError.new(
            "EveryInfra HTTP #{status} on #{path}: #{raw.to_s[0, 400]}",
            status_code: status,
            path: path,
            body: raw.to_s[0, 400]
          )
        end

        return raw.to_s.strip.empty? ? {} : JSON.parse(raw)
      rescue APIError
        raise
      rescue StandardError => e
        last_err = e
        if attempt < @retry_delays.length
          sleep(@retry_delays[attempt]) if @retry_delays[attempt].positive?
          next
        end
        raise APIError.new("EveryInfra network error on #{path}: #{e.message}", path: path)
      end

      raise APIError.new("EveryInfra request failed on #{path}: #{last_err}", path: path)
    end

    def perform_http(method, full_url, headers, payload)
      return @http_runner.call(method, full_url, headers, payload) if @http_runner

      uri = URI.parse(full_url)
      http = Net::HTTP.new(uri.host, uri.port)
      http.use_ssl = uri.scheme == "https"
      http.open_timeout = @timeout
      http.read_timeout = @timeout

      req = case method
            when "POST" then Net::HTTP::Post.new(uri.request_uri)
            when "GET" then Net::HTTP::Get.new(uri.request_uri)
            else raise ArgumentError, "Unsupported HTTP method: #{method}"
            end
      headers.each { |k, v| req[k] = v }
      req.body = payload if payload

      resp = http.request(req)
      [resp.code.to_i, resp.body.to_s]
    end

    def maybe_poll(resp)
      return resp unless resp.is_a?(Hash)

      data = resp["data"].is_a?(Hash) ? resp["data"] : {}
      job_id = resp["job_id"] || data["job_id"]
      status = (resp["status"] || data["status"] || "").to_s.strip.downcase
      return resp if job_id.to_s.empty? || TERMINAL_JOB_STATUSES.include?(status)

      deadline = Process.clock_gettime(Process::CLOCK_MONOTONIC) + @async_timeout
      poll_path = "/api/v1/jobs/#{URI.encode_www_form_component(job_id.to_s)}"

      while Process.clock_gettime(Process::CLOCK_MONOTONIC) < deadline
        sleep(@poll_interval) if @poll_interval.positive?
        poll = request("GET", poll_path)
        pdata = poll["data"].is_a?(Hash) ? poll["data"] : {}
        pstatus = (poll["status"] || pdata["status"] || "").to_s.strip.downcase
        return poll if TERMINAL_JOB_STATUSES.include?(pstatus)
      end

      raise APIError.new("EveryInfra async job '#{job_id}' timed out after #{@async_timeout}s", path: poll_path)
    end
  end
end
