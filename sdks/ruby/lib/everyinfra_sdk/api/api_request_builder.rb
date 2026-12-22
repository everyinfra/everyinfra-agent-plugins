# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./v1/v1_request_builder"

module EveryInfraSdk
  module Api
    # Builds and executes requests for operations under #api
    class ApiRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
      # The v1 property
      def v1
        EveryInfraSdk::Api::V1::V1RequestBuilder.new(@path_parameters, @request_adapter)
      end

      # Instantiates a new ApiRequestBuilder and sets the default values.
      # @param path_parameters Path parameters for the request
      # @param request_adapter The request adapter to use to execute the requests.
      # @return a void
      def initialize(path_parameters, request_adapter)
        super(path_parameters, request_adapter, "{+baseurl}/api")
      end
    end
  end
end
