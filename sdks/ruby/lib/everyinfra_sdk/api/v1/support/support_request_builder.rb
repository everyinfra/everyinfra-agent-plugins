# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./tickets/tickets_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Support
        # Builds and executes requests for operations under #api#v1#support
        class SupportRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
          # The tickets property
          def tickets
            EveryInfraSdk::Api::V1::Support::Tickets::TicketsRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # Instantiates a new SupportRequestBuilder and sets the default values.
          # @param path_parameters Path parameters for the request
          # @param request_adapter The request adapter to use to execute the requests.
          # @return a void
          def initialize(path_parameters, request_adapter)
            super(path_parameters, request_adapter, "{+baseurl}/api/v1/support")
          end
        end
      end
    end
  end
end
