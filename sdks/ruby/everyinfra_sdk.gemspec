Gem::Specification.new do |spec|
  spec.name          = "everyinfra_sdk"
  spec.version       = "0.1.0"
  spec.authors       = ["EveryInfra LLC"]
  spec.email         = ["hello@everyinfra.com"]
  spec.summary       = "Official OpenAPI-generated Ruby SDK for EveryInfra (139 platforms / 1,151 APIs)."
  spec.description   = "Strongly-typed Ruby SDK for EveryInfra covering 139 platforms (1,151 APIs), 17 live search tools, and 9-platform video transcripts."
  spec.homepage      = "https://everyinfra.com/en/mcp-server?utm_source=rubygems&utm_medium=sdk&utm_campaign=d1-ruby-kiota&arm=b1"
  spec.license       = "MIT"
  spec.required_ruby_version = ">= 3.1"
  spec.metadata      = {
    "homepage_uri" => spec.homepage,
    "source_code_uri" => "https://github.com/everyinfra/everyinfra-agent-plugins/tree/main/sdks/ruby",
    "documentation_uri" => "https://everyinfra.com/en/docs?utm_source=rubygems&utm_medium=sdk&utm_campaign=d1-ruby-kiota&arm=b1",
    "bug_tracker_uri" => "https://github.com/everyinfra/everyinfra-agent-plugins/issues"
  }

  spec.files         = Dir["lib/**/*.rb"]
  spec.require_paths = ["lib"]

  spec.add_dependency "microsoft_kiota_abstractions", "~> 0.25.0"
  spec.add_dependency "microsoft_kiota_faraday", "~> 0.25.0"
  spec.add_dependency "microsoft_kiota_serialization_json", "~> 0.25.0"
  spec.add_dependency "microsoft_kiota_serialization_text", "~> 0.25.0"
  spec.add_dependency "microsoft_kiota_serialization_form", "~> 0.25.0"
  spec.add_dependency "microsoft_kiota_serialization_multipart", "~> 0.25.0"
end
