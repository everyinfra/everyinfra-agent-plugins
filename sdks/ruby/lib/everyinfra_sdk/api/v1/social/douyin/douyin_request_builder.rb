# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./transcript/transcript_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Douyin
          # Builds and executes requests for operations under #api#v1#social#douyin
          class DouyinRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The transcript property
            def transcript
              EveryInfraSdk::Api::V1::Social::Douyin::Transcript::TranscriptRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new DouyinRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/douyin")
            end
          end
        end
      end
    end
  end
end
