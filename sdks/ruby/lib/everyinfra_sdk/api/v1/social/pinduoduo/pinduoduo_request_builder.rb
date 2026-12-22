# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./reviews/reviews_request_builder"
require_relative "./search/search_request_builder"
require_relative "./shop_products/shop_products_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Pinduoduo
          # Builds and executes requests for operations under #api#v1#social#pinduoduo
          class PinduoduoRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The reviews property
            def reviews
              EveryInfraSdk::Api::V1::Social::Pinduoduo::Reviews::ReviewsRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The search property
            def search
              EveryInfraSdk::Api::V1::Social::Pinduoduo::Search::SearchRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The shop_products property
            def shop_products
              EveryInfraSdk::Api::V1::Social::Pinduoduo::Shop_products::ShopProductsRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new PinduoduoRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/pinduoduo")
            end
          end
        end
      end
    end
  end
end
