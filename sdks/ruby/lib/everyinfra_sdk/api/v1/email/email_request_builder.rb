# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./send/send_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Email
        # Builds and executes requests for operations under #api#v1#email
        class EmailRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
          # The send property
          def send
            EveryInfraSdk::Api::V1::Email::Send::SendRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # Instantiates a new EmailRequestBuilder and sets the default values.
          # @param path_parameters Path parameters for the request
          # @param request_adapter The request adapter to use to execute the requests.
          # @return a void
          def initialize(path_parameters, request_adapter)
            super(path_parameters, request_adapter, "{+baseurl}/api/v1/email")
          end
        end
      end
    end
  end
end
