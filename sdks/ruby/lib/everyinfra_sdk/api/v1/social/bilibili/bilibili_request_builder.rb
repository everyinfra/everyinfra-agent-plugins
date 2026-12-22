# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./subtitles/subtitles_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Bilibili
          # Builds and executes requests for operations under #api#v1#social#bilibili
          class BilibiliRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The subtitles property
            def subtitles
              EveryInfraSdk::Api::V1::Social::Bilibili::Subtitles::SubtitlesRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new BilibiliRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/bilibili")
            end
          end
        end
      end
    end
  end
end
