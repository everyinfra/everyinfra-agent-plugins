# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "../../../models/models"
require_relative "./amazon/amazon_request_builder"
require_relative "./availability/availability_request_builder"
require_relative "./bilibili/bilibili_request_builder"
require_relative "./catalog/catalog_request_builder"
require_relative "./douyin/douyin_request_builder"
require_relative "./fields/fields_request_builder"
require_relative "./google_maps_reviews/google_maps_reviews_request_builder"
require_relative "./pinduoduo/pinduoduo_request_builder"
require_relative "./tiktok/tiktok_request_builder"
require_relative "./twitter/twitter_request_builder"
require_relative "./xiaohongshu/xiaohongshu_request_builder"
require_relative "./youtube/youtube_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        # Builds and executes requests for operations under #api#v1#social
        class SocialRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
          # The amazon property
          def amazon
            EveryInfraSdk::Api::V1::Social::Amazon::AmazonRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The availability property
          def availability
            EveryInfraSdk::Api::V1::Social::Availability::AvailabilityRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The bilibili property
          def bilibili
            EveryInfraSdk::Api::V1::Social::Bilibili::BilibiliRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The catalog property
          def catalog
            EveryInfraSdk::Api::V1::Social::Catalog::CatalogRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The douyin property
          def douyin
            EveryInfraSdk::Api::V1::Social::Douyin::DouyinRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The fields property
          def fields
            EveryInfraSdk::Api::V1::Social::Fields::FieldsRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The google_maps_reviews property
          def google_maps_reviews
            EveryInfraSdk::Api::V1::Social::Google_maps_reviews::GoogleMapsReviewsRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The pinduoduo property
          def pinduoduo
            EveryInfraSdk::Api::V1::Social::Pinduoduo::PinduoduoRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The tiktok property
          def tiktok
            EveryInfraSdk::Api::V1::Social::Tiktok::TiktokRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The twitter property
          def twitter
            EveryInfraSdk::Api::V1::Social::Twitter::TwitterRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The xiaohongshu property
          def xiaohongshu
            EveryInfraSdk::Api::V1::Social::Xiaohongshu::XiaohongshuRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # The youtube property
          def youtube
            EveryInfraSdk::Api::V1::Social::Youtube::YoutubeRequestBuilder.new(@path_parameters, @request_adapter)
          end

          # Instantiates a new SocialRequestBuilder and sets the default values.
          # @param path_parameters Path parameters for the request
          # @param request_adapter The request adapter to use to execute the requests.
          # @return a void
          def initialize(path_parameters, request_adapter)
            super(path_parameters, request_adapter, "{+baseurl}/api/v1/social")
          end

          # Call any of 139 platforms (1,151 structured data endpoints)
          # @param body The request body
          # @param request_configuration Configuration for the request such as headers, query parameters, and middleware options.
          # @return a Fiber of api_envelope
          def post(body, request_configuration = nil)
            raise StandardError, "body cannot be null" if body.nil?

            request_info = to_post_request_information(body, request_configuration)
            @request_adapter.send_async(request_info, ->(pn) { EveryInfraSdk::Models::ApiEnvelope.create_from_discriminator_value(pn) }, nil)
          end

          # Call any of 139 platforms (1,151 structured data endpoints)
          # @param body The request body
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
          # @return a social_request_builder
          def with_url(raw_url)
            raise StandardError, "raw_url cannot be null" if raw_url.nil?

            SocialRequestBuilder.new(raw_url, @request_adapter)
          end
        end
      end
    end
  end
end
