# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./catalog/catalog_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Proxy
        # Builds and executes requests for operations under #api#v1#proxy
        class ProxyRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
          # The catalog property
          def catalog
            EveryInfraSdk::Api::V1::Proxy::Catalog::CatalogRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # Instantiates a new ProxyRequestBuilder and sets the default values.
          # @param path_parameters Path parameters for the request
          # @param request_adapter The request adapter to use to execute the requests.
          # @return a void
          def initialize(path_parameters, request_adapter)
            super(path_parameters, request_adapter, "{+baseurl}/api/v1/proxy")
          end
        end
      end
    end
  end
end
