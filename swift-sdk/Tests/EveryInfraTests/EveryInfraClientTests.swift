import Foundation
import XCTest
@testable import EveryInfra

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

final class EveryInfraClientTests: XCTestCase {
    private func makeClient() -> EveryInfraClient {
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

    func testSearchSendsBearerAndIdempotencyKey() async throws {
        var capturedAuth: String?
        var capturedIdem: String?
        var capturedPath: String?

        MockURLProtocol.handler = { req in
            capturedAuth = req.value(forHTTPHeaderField: "Authorization")
            capturedIdem = req.value(forHTTPHeaderField: "Idempotency-Key")
            capturedPath = req.url?.path
            return (200, Data(#"{"ok":true,"results":[{"title":"EveryInfra"}]}"#.utf8))
        }

        let out = try await makeClient().search(tool: "web", params: ["q": "everyinfra", "num": 5])
        XCTAssertEqual(out["ok"] as? Bool, true)
        XCTAssertEqual(capturedAuth, "Bearer ei_test_swift")
        XCTAssertTrue(capturedIdem?.hasPrefix("swift-") == true)
        XCTAssertEqual(capturedPath, "/api/v1/search")
    }

    func testSearchXRoutesToTwitterSearch() async throws {
        var capturedPath: String?
        MockURLProtocol.handler = { req in
            capturedPath = req.url?.path
            return (200, Data(#"{"ok":true,"data":{"results":[{"id":"1"}]}}"#.utf8))
        }
        let out = try await makeClient().searchX(keyword: "twitterapi 410")
        XCTAssertEqual(out["ok"] as? Bool, true)
        XCTAssertEqual(capturedPath, "/api/v1/social")
    }

    func testAsyncJobPollingAndRetryOn503() async throws {
        var count = 0
        MockURLProtocol.handler = { req in
            count += 1
            if count == 1 {
                return (503, Data("busy".utf8))
            }
            if count == 2 {
                return (202, Data(#"{"status":"running","job_id":"job_sw_1"}"#.utf8))
            }
            XCTAssertEqual(req.url?.path, "/api/v1/jobs/job_sw_1")
            return (200, Data(#"{"status":"completed","data":{"ok":true}}"#.utf8))
        }
        let out = try await makeClient().social(platform: "xiaohongshu", action: "search", params: ["keyword": "coffee"])
        XCTAssertEqual(out["status"] as? String, "completed")
        XCTAssertEqual(count, 3)
    }

    func testVideoTranscriptSupports9PlatformsAndRejectsUnknown() async throws {
        XCTAssertEqual(EveryInfraClient.transcriptActions.count, 9)
        XCTAssertEqual(EveryInfraClient.transcriptActions["bilibili"], "subtitles")
        do {
            _ = try await makeClient().videoTranscript(platform: "vimeo", url: "https://vimeo.com/1")
            XCTFail("Expected unsupported platform error")
        } catch EveryInfraError.unsupportedTranscriptPlatform {
            // expected
        }
    }

    func testMissingAPIKeyThrows() async throws {
        let client = EveryInfraClient(apiKey: "")
        do {
            _ = try await client.search(params: ["q": "test"])
            XCTFail("Expected missingAPIKey error")
        } catch EveryInfraError.missingAPIKey {
            // expected
        }
    }
}
