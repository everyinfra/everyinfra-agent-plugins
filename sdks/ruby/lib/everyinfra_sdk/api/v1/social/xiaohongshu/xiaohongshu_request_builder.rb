# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./comments_batch/comments_batch_request_builder"
require_relative "./pgy_content_square/pgy_content_square_request_builder"
require_relative "./search/search_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Xiaohongshu
          # Builds and executes requests for operations under #api#v1#social#xiaohongshu
          class XiaohongshuRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The comments_batch property
            def comments_batch
              EveryInfraSdk::Api::V1::Social::Xiaohongshu::Comments_batch::CommentsBatchRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The pgy_content_square property
            def pgy_content_square
              EveryInfraSdk::Api::V1::Social::Xiaohongshu::Pgy_content_square::PgyContentSquareRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The search property
            def search
              EveryInfraSdk::Api::V1::Social::Xiaohongshu::Search::SearchRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new XiaohongshuRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/xiaohongshu")
            end
          end
        end
      end
    end
  end
end
