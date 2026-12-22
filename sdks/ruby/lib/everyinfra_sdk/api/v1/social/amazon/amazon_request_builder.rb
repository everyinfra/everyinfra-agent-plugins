# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./product_detail/product_detail_request_builder"
require_relative "./search/search_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Amazon
          # Builds and executes requests for operations under #api#v1#social#amazon
          class AmazonRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The product_detail property
            def product_detail
              EveryInfraSdk::Api::V1::Social::Amazon::Product_detail::ProductDetailRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The search property
            def search
              EveryInfraSdk::Api::V1::Social::Amazon::Search::SearchRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new AmazonRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/amazon")
            end
          end
        end
      end
    end
  end
end
