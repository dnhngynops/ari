// swift-tools-version: 5.7
import PackageDescription

let package = Package(
    name: "SchedulingAssistant",
    platforms: [
        .macOS(.v12)
    ],
    products: [
        .executable(name: "SchedulingAssistant", targets: ["SchedulingAssistant"])
    ],
    dependencies: [
        // Add dependencies here later
    ],
    targets: [
        .executableTarget(
            name: "SchedulingAssistant",
            dependencies: [],
            path: "Sources"
        )
    ]
)