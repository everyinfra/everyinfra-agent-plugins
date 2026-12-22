# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./comments/comments_request_builder"
require_relative "./profile/profile_request_builder"
require_relative "./search/search_request_builder"
require_relative "./user_posts/user_posts_request_builder"
require_relative "./video_transcript/video_transcript_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Social
        module Twitter
          # Builds and executes requests for operations under #api#v1#social#twitter
          class TwitterRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
            # The comments property
            def comments
              EveryInfraSdk::Api::V1::Social::Twitter::Comments::CommentsRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The profile property
            def profile
              EveryInfraSdk::Api::V1::Social::Twitter::Profile::ProfileRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The search property
            def search
              EveryInfraSdk::Api::V1::Social::Twitter::Search::SearchRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The user_posts property
            def user_posts
              EveryInfraSdk::Api::V1::Social::Twitter::User_posts::UserPostsRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # The video_transcript property
            def video_transcript
              EveryInfraSdk::Api::V1::Social::Twitter::Video_transcript::VideoTranscriptRequestBuilder.new(@path_parameters, @request_adapter)
            end

            # Instantiates a new TwitterRequestBuilder and sets the default values.
            # @param path_parameters Path parameters for the request
            # @param request_adapter The request adapter to use to execute the requests.
            # @return a void
            def initialize(path_parameters, request_adapter)
              super(path_parameters, request_adapter, "{+baseurl}/api/v1/social/twitter")
            end
          end
        end
      end
    end
  end
end
