# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./account/account_request_builder"
require_relative "./chat/chat_request_builder"
require_relative "./email/email_request_builder"
require_relative "./jobs/jobs_request_builder"
require_relative "./market/market_request_builder"
require_relative "./models_requests/models_request_builder"
require_relative "./proxy/proxy_request_builder"
require_relative "./search/search_request_builder"
require_relative "./social/social_request_builder"
require_relative "./support/support_request_builder"

module EveryInfraSdk
  module Api
    module V1
      # Builds and executes requests for operations under #api#v1
      class V1RequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
        # The account property
        def account
          EveryInfraSdk::Api::V1::Account::AccountRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The chat property
        def chat
          EveryInfraSdk::Api::V1::Chat::ChatRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The email property
        def email
          EveryInfraSdk::Api::V1::Email::EmailRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The jobs property
        def jobs
          EveryInfraSdk::Api::V1::Jobs::JobsRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The market property
        def market
          EveryInfraSdk::Api::V1::Market::MarketRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The models property
        def models
          EveryInfraSdk::Api::V1::ModelsRequests::ModelsRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The proxy property
        def proxy
          EveryInfraSdk::Api::V1::Proxy::ProxyRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The search property
        def search
          EveryInfraSdk::Api::V1::Search::SearchRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The social property
        def social
          EveryInfraSdk::Api::V1::Social::SocialRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # The support property
        def support
          EveryInfraSdk::Api::V1::Support::SupportRequestBuilder.new(@path_parameters, @request_adapter)
        end

        # Instantiates a new V1RequestBuilder and sets the default values.
        # @param path_parameters Path parameters for the request
        # @param request_adapter The request adapter to use to execute the requests.
        # @return a void
        def initialize(path_parameters, request_adapter)
          super(path_parameters, request_adapter, "{+baseurl}/api/v1")
        end
      end
    end
  end
end
