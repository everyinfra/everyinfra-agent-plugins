import Foundation
import EveryInfra

private final class MockURLProtocol: URLProtocol, @unchecked Sendable {
    nonisolated(unsafe) static var handler: ((URLRequest) throws -> (Int, Data))?
    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
    override func startLoading() {
        guard let handler = Self.handler else {
            client?.urlProtocol(self, didFailWithError: NSError(domain: "Mock", code: -1))
            return
        }
        do {
            let (status, data) = try handler(request)
            let response = HTTPURLResponse(url: request.url!, statusCode: status, httpVersion: nil, headerFields: ["Content-Type": "application/json"])!
            client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
            client?.urlProtocol(self, didLoad: data)
            client?.urlProtocolDidFinishLoading(self)
        } catch {
            client?.urlProtocol(self, didFailWithError: error)
        }
    }
    override func stopLoading() {}
}

@main
struct EveryInfraSelfTest {
    static func makeClient() -> EveryInfraClient {
        let cfg = URLSessionConfiguration.ephemeral
        cfg.protocolClasses = [MockURLProtocol.self]
        return EveryInfraClient(
            apiKey: "ei_test_swift",
            session: URLSession(configuration: cfg),
            retryDelaysSeconds: [0.01, 0.01],
            pollIntervalSeconds: 0.01,
            pollTimeoutSeconds: 5.0
        )
    }

    static func main() async throws {
        // 1. Search sends Bearer + Idempotency-Key
        var auth: String?; var idem: String?; var path: String?
        MockURLProtocol.handler = { req in
            auth = req.value(forHTTPHeaderField: "Authorization")
            idem = req.value(forHTTPHeaderField: "Idempotency-Key")
            path = req.url?.path
            return (200, Data(#"{"ok":true,"results":[{"title":"EveryInfra"}]}"#.utf8))
        }
        let s = try await makeClient().search(tool: "web", params: ["q": "everyinfra", "num": 5])
        precondition(s["ok"] as? Bool == true && auth == "Bearer ei_test_swift" && idem?.hasPrefix("swift-") == true && path == "/api/v1/search")

        // 2. X search drop-in
        MockURLProtocol.handler = { req in
            path = req.url?.path
            return (200, Data(#"{"ok":true,"data":{"results":[{"id":"1"}]}}"#.utf8))
        }
        let x = try await makeClient().searchX(keyword: "twitterapi 410")
        precondition(x["ok"] as? Bool == true && path == "/api/v1/social")

        // 3. 503 retry + async job_id polling
        var count = 0
        MockURLProtocol.handler = { req in
            count += 1
            if count == 1 { return (503, Data("busy".utf8)) }
            if count == 2 { return (202, Data(#"{"status":"running","job_id":"job_sw_1"}"#.utf8)) }
            precondition(req.url?.path == "/api/v1/jobs/job_sw_1")
            return (200, Data(#"{"status":"completed","data":{"ok":true}}"#.utf8))
        }
        let p = try await makeClient().social(platform: "xiaohongshu", action: "search", params: ["keyword": "coffee"])
        precondition(p["status"] as? String == "completed" && count == 3)

        // 4. 9 transcript platforms + unsupported error
        precondition(EveryInfraClient.transcriptActions.count == 9 && EveryInfraClient.transcriptActions["bilibili"] == "subtitles")
        var caughtUnsupported = false
        do { _ = try await makeClient().videoTranscript(platform: "vimeo", url: "https://vimeo.com/1") }
        catch EveryInfraError.unsupportedTranscriptPlatform { caughtUnsupported = true }
        precondition(caughtUnsupported)

        // 5. Missing API key throws
        var caughtKey = false
        do { _ = try await EveryInfraClient(apiKey: "").search(params: ["q": "test"]) }
        catch EveryInfraError.missingAPIKey { caughtKey = true }
        precondition(caughtKey)

        print("SWIFT_SDK_5_OF_5_ASYNC_TESTS_PASSED")
    }
}
