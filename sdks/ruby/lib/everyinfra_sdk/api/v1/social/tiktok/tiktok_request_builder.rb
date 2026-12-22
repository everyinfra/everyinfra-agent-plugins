# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./search/search_request_builder"
require_relative "./transcript/transcript_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Tiktok
          # Builds and executes requests for operations under #api#v1#social#tiktok
          class TiktokRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The search property
            def search
              EveryInfraSdk::Api::V1::Social::Tiktok::Search::SearchRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The transcript property
            def transcript
              EveryInfraSdk::Api::V1::Social::Tiktok::Transcript::TranscriptRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new TiktokRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/tiktok")
            end
          end
        end
      end
    end
  end
end
