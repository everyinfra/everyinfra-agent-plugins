import Foundation

public enum EveryInfraError: Error, LocalizedError, Sendable {
    case missingAPIKey
    case unsupportedTranscriptPlatform(String)
    case httpError(statusCode: Int, body: String)
    case timeout(jobID: String)

    public var errorDescription: String? {
        switch self {
        case .missingAPIKey:
            return "Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-swift-sdk-b1"
        case .unsupportedTranscriptPlatform(let platform):
            return "Unsupported transcript platform '\(platform)'. Supported: bilibili, douyin, facebook, linkedin, reddit, tiktok, twitter, youku, youtube."
        case .httpError(let code, let body):
            return "EveryInfra HTTP \(code): \(body)"
        case .timeout(let jobID):
            return "EveryInfra async job '\(jobID)' timed out"
        }
    }
}

public final class EveryInfraClient: @unchecked Sendable {
    public static let defaultBaseURL = URL(string: "https://api.everyinfra.com")!
    public static let transcriptActions: [String: String] = [
        "youtube": "transcript",
        "tiktok": "transcript",
        "douyin": "transcript",
        "bilibili": "subtitles",
        "twitter": "video_transcript",
        "reddit": "post_transcript",
        "facebook": "post_transcript",
        "linkedin": "transcript",
        "youku": "transcript",
    ]

    private static let retryableStatuses: Set<Int> = [429, 502, 503, 504]
    private static let inProgressStatuses: Set<String> = ["queued", "pending", "running", "in_progress", "processing"]

    private let apiKey: String
    private let baseURL: URL
    private let session: URLSession
    private let retryDelaysNanoseconds: [UInt64]
    private let pollIntervalNanoseconds: UInt64
    private let pollTimeoutSeconds: TimeInterval

    public init(
        apiKey: String? = nil,
        baseURL: URL = EveryInfraClient.defaultBaseURL,
        session: URLSession = .shared,
        retryDelaysSeconds: [Double] = [2.0, 5.0, 12.0],
        pollIntervalSeconds: Double = 3.0,
        pollTimeoutSeconds: TimeInterval = 240.0
    ) {
        self.apiKey = apiKey ?? ProcessInfo.processInfo.environment["EVERYINFRA_API_KEY"] ?? ""
        self.baseURL = baseURL
        self.session = session
        self.retryDelaysNanoseconds = retryDelaysSeconds.map { UInt64($0 * 1_000_000_000) }
        self.pollIntervalNanoseconds = UInt64(pollIntervalSeconds * 1_000_000_000)
        self.pollTimeoutSeconds = pollTimeoutSeconds
    }

    public func social(platform: String, action: String, params: [String: Any] = [:], autoPoll: Bool = true) async throws -> [String: Any] {
        try await request(
            method: "POST",
            path: "/api/v1/social",
            body: ["platform": platform, "action": action, "params": params],
            autoPoll: autoPoll
        )
    }

    public func search(tool: String = "web", params: [String: Any]) async throws -> [String: Any] {
        try await request(
            method: "POST",
            path: "/api/v1/search",
            body: ["tool": tool, "params": params],
            autoPoll: true
        )
    }

    public func readWebpage(url: String, mode: String = "read") async throws -> [String: Any] {
        let key = mode == "crawl" ? "target" : "url"
        return try await search(tool: mode, params: [key: url])
    }

    public func searchX(keyword: String) async throws -> [String: Any] {
        try await social(platform: "twitter", action: "search", params: ["keyword": keyword])
    }

    public func videoTranscript(platform: String, url: String) async throws -> [String: Any] {
        let normalized = platform.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        guard let action = Self.transcriptActions[normalized] else {
            throw EveryInfraError.unsupportedTranscriptPlatform(platform)
        }
        return try await social(platform: normalized, action: action, params: ["url": url])
    }

    public func request(method: String, path: String, body: [String: Any]? = nil, autoPoll: Bool = true) async throws -> [String: Any] {
        guard !apiKey.isEmpty else { throw EveryInfraError.missingAPIKey }
        let idem = method.uppercased() == "POST" ? "swift-\(UUID().uuidString.replacingOccurrences(of: "-", with: "").prefix(16).lowercased())" : nil
        let initial = try await sendWithRetry(method: method, path: path, body: body, idempotencyKey: idem)
        guard autoPoll else { return initial }

        let dataObj = initial["data"] as? [String: Any]
        let jobID = (initial["job_id"] as? String) ?? (dataObj?["job_id"] as? String)
        let status = ((initial["status"] as? String) ?? (dataObj?["status"] as? String) ?? "").lowercased()

        if let jobID, !jobID.isEmpty, status.isEmpty || Self.inProgressStatuses.contains(status) {
            let deadline = Date().addingTimeInterval(pollTimeoutSeconds)
            let encoded = jobID.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? jobID
            while Date() < deadline {
                try await Task.sleep(nanoseconds: pollIntervalNanoseconds)
                let poll = try await sendWithRetry(method: "GET", path: "/api/v1/jobs/\(encoded)", body: nil, idempotencyKey: nil)
                let pData = poll["data"] as? [String: Any]
                let pStatus = ((poll["status"] as? String) ?? (pData?["status"] as? String) ?? "").lowercased()
                if !pStatus.isEmpty && !Self.inProgressStatuses.contains(pStatus) {
                    return poll
                }
            }
            throw EveryInfraError.timeout(jobID: jobID)
        }
        return initial
    }

    private func sendWithRetry(method: String, path: String, body: [String: Any]?, idempotencyKey: String?) async throws -> [String: Any] {
        var lastError: Error?
        for attempt in 0...retryDelaysNanoseconds.count {
            var req = URLRequest(url: baseURL.appendingPathComponent(path))
            req.httpMethod = method
            req.setValue("Bearer \(apiKey)", forHTTPHeaderField: "Authorization")
            req.setValue("application/json", forHTTPHeaderField: "Content-Type")
            req.setValue("everyinfra-swift/0.1.0", forHTTPHeaderField: "User-Agent")
            if let idempotencyKey {
                req.setValue(idempotencyKey, forHTTPHeaderField: "Idempotency-Key")
            }
            if let body {
                req.httpBody = try JSONSerialization.data(withJSONObject: body)
            }

            let (data, response) = try await session.data(for: req)
            guard let http = response as? HTTPURLResponse else {
                throw EveryInfraError.httpError(statusCode: 0, body: "Invalid response")
            }
            if Self.retryableStatuses.contains(http.statusCode), attempt < retryDelaysNanoseconds.count {
                try await Task.sleep(nanoseconds: retryDelaysNanoseconds[attempt])
                continue
            }
            guard (200..<300).contains(http.statusCode) else {
                let text = String(data: data, encoding: .utf8) ?? ""
                lastError = EveryInfraError.httpError(statusCode: http.statusCode, body: String(text.prefix(300)))
                throw lastError!
            }
            if data.isEmpty { return [:] }
            return (try JSONSerialization.jsonObject(with: data) as? [String: Any]) ?? [:]
        }
        throw lastError ?? EveryInfraError.httpError(statusCode: 0, body: "Request failed")
    }
}
