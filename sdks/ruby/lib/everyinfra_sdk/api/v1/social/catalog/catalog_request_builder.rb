# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "../../../../models/models"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Catalog
          # Builds and executes requests for operations under #api#v1#social#catalog
          class CatalogRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # Instantiates a new CatalogRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/catalog")
            end

            # List all 139 live platforms and 1,151 capabilities
            # @param request_configuration Configuration for the request such as headers, query parameters, and middleware options.
            # @return a Fiber of catalog_response
            def get(request_configuration = nil)
              request_info = to_get_request_information(request_configuration)
              @request_adapter.send_async(request_info, ->(pn) { EveryInfraSdk::Models::CatalogResponse.create_from_discriminator_value(pn) }, nil)
            end

            # List all 139 live platforms and 1,151 capabilities
            # @param request_configuration Configuration for the request such as headers, query parameters, and middleware options.
            # @return a request_information
            def to_get_request_information(request_configuration = nil)
              request_info = MicrosoftKiotaAbstractions::RequestInformation.new
              unless request_configuration.nil?
                request_info.add_headers_from_raw_object(request_configuration.headers)
                request_info.add_request_options(request_configuration.options)
              end
              request_info.url_template = @url_template
              request_info.path_parameters = @path_parameters
              request_info.http_method = :GET
              request_info.headers.try_add("Accept", "application/json")
              request_info
            end

            # Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
            # @param raw_url The raw URL to use for the request builder.
            # @return a catalog_request_builder
            def with_url(raw_url)
              raise StandardError, "raw_url cannot be null" if raw_url.nil?

              CatalogRequestBuilder.new(raw_url, @request_adapter)
            end
          end
        end
      end
    end
  end
end
