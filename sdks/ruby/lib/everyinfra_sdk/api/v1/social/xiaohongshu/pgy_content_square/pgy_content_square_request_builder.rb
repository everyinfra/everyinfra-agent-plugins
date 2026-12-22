# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "../../../../../models/models"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Xiaohongshu
          module Pgy_content_square
            # Builds and executes requests for operations under #api#v1#social#xiaohongshu#pgy_content_square
            class PgyContentSquareRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
              # Instantiates a new PgyContentSquareRequestBuilder and sets the default values.
              # @param path_parameters Path parameters for the request
              # @param request_adapter The request adapter to use to execute the requests.
              # @return a void
              def initialize(path_parameters, request_adapter)
                super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/xiaohongshu/pgy_content_square")
              end

              # Screen Xiaohongshu Pugongying creator square ($16.00/1K)
              # @param body Endpoint-specific JSON parameters.
              # @param request_configuration Configuration for the request such as headers, query parameters, and middleware options.
              # @return a Fiber of api_envelope
              def post(body, request_configuration = nil)
                raise StandardError, "body cannot be null" if body.nil?

                request_info = to_post_request_information(body, request_configuration)
                @request_adapter.send_async(request_info, ->(pn) { EveryInfraSdk::Models::ApiEnvelope.create_from_discriminator_value(pn) }, nil)
              end

              # Screen Xiaohongshu Pugongying creator square ($16.00/1K)
              # @param body Endpoint-specific JSON parameters.
              # @param request_configuration Configuration for the request such as headers, query parameters, and middleware options.
              # @return a request_information
              def to_post_request_information(body, request_configuration = nil)
                raise StandardError, "body cannot be null" if body.nil?

                request_info = MicrosoftKiotaAbstractions::RequestInformation.new
                unless request_configuration.nil?
                  request_info.add_headers_from_raw_object(request_configuration.headers)
                  request_info.add_request_options(request_configuration.options)
                end
                request_info.set_content_from_parsable(@request_adapter, "application/json", body)
                request_info.url_template = @url_template
                request_info.path_parameters = @path_parameters
                request_info.http_method = :POST
                request_info.headers.try_add("Accept", "application/json")
                request_info
              end

              # Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
              # @param raw_url The raw URL to use for the request builder.
              # @return a pgy_content_square_request_builder
              def with_url(raw_url)
                raise StandardError, "raw_url cannot be null" if raw_url.nil?

                PgyContentSquareRequestBuilder.new(raw_url, @request_adapter)
              end
            end
          end
        end
      end
    end
  end
end
