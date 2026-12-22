# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./search/search_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Google_maps_reviews
          # Builds and executes requests for operations under #api#v1#social#google_maps_reviews
          class GoogleMapsReviewsRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The search property
            def search
              EveryInfraSdk::Api::V1::Social::Google_maps_reviews::Search::SearchRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new GoogleMapsReviewsRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/google_maps_reviews")
            end
          end
        end
      end
    end
  end
end
