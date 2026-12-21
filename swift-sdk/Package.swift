// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "EveryInfra",
    platforms: [
        .macOS(.v13),
        .iOS(.v16),
    ],
    products: [
        .library(name: "EveryInfra", targets: ["EveryInfra"]),
    ],
    targets: [
        .target(name: "EveryInfra"),
        .executableTarget(name: "EveryInfraSelfTest", dependencies: ["EveryInfra"]),
        .testTarget(name: "EveryInfraTests", dependencies: ["EveryInfra"]),
    ]
)
