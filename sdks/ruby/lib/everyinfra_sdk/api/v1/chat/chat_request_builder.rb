# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./completions/completions_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Chat
        # Builds and executes requests for operations under #api#v1#chat
        class ChatRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
          # The completions property
          def completions
            EveryInfraSdk::Api::V1::Chat::Completions::CompletionsRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # Instantiates a new ChatRequestBuilder and sets the default values.
          # @param path_parameters Path parameters for the request
          # @param request_adapter The request adapter to use to execute the requests.
          # @return a void
          def initialize(path_parameters, request_adapter)
            super(path_parameters, request_adapter, "{+baseurl}/api/v1/chat")
          end
        end
      end
    end
  end
end
