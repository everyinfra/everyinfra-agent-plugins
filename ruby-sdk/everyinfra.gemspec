# frozen_string_literal: true

Gem::Specification.new do |spec|
  spec.name          = "everyinfra"
  spec.version       = "0.1.0"
  spec.authors       = ["EveryInfra"]
  spec.email         = ["hello@everyinfra.com"]
  spec.summary       = "Official zero-dependency Ruby client for EveryInfra (138 platforms / 1,142 APIs, 17 search tools, 9 video transcript platforms)"
  spec.homepage      = "https://everyinfra.com/en/docs?ref=d1-ruby-sdk-b1"
  spec.license       = "MIT"
  spec.required_ruby_version = ">= 3.0"
  spec.files         = ["lib/everyinfra.rb", "README.md"]
  spec.require_paths = ["lib"]
  spec.metadata = {
    "documentation_uri" => "https://everyinfra.com/en/docs?ref=d1-ruby-sdk-b1",
    "source_code_uri"   => "https://github.com/everyinfra/everyinfra-agent-plugins/tree/main/ruby-sdk",
    "homepage_uri"      => "https://everyinfra.com/en/docs?ref=d1-ruby-sdk-b1"
  }
end
