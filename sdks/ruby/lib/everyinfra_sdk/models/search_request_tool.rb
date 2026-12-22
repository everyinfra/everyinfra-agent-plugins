# frozen_string_literal: true

module EveryInfraSdk
  module Models
    # Search, extraction, or crawl tool ID.
    SearchRequestTool = {
      Web: "web",
      News: "news",
      Forum: "forum",
      Scholar: "scholar",
      Shopping: "shopping",
      Semantic: "semantic",
      Similar: "similar",
      Deep: "deep",
      Answer: "answer",
      Crosscheck: "crosscheck",
      Suggest: "suggest",
      Media: "media",
      Lens: "lens",
      Places: "places",
      Read: "read",
      Map: "map",
      Crawl: "crawl"
    }.freeze
  end
end
