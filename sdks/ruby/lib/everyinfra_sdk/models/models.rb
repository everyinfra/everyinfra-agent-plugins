# frozen_string_literal: true

module EveryInfraSdk
  module Models
    autoload :ChatCompletionRequestMessagesRole, ::File.expand_path("chat_completion_request_messages_role", __dir__)
    autoload :SearchRequestTool, ::File.expand_path("search_request_tool", __dir__)
    autoload :ApiEnvelope, ::File.expand_path("api_envelope", __dir__)
    autoload :ApiEnvelopeData, ::File.expand_path("api_envelope_data", __dir__)
    autoload :AsyncJobEnvelope, ::File.expand_path("async_job_envelope", __dir__)
    autoload :AsyncJobEnvelopeData, ::File.expand_path("async_job_envelope_data", __dir__)
    autoload :CatalogResponse, ::File.expand_path("catalog_response", __dir__)
    autoload :CatalogResponseCapabilities, ::File.expand_path("catalog_response_capabilities", __dir__)
    autoload :ChatCompletionRequest, ::File.expand_path("chat_completion_request", __dir__)
    autoload :ChatCompletionRequestMessages, ::File.expand_path("chat_completion_request_messages", __dir__)
    autoload :GenericParamsRequest, ::File.expand_path("generic_params_request", __dir__)
    autoload :IdRequest, ::File.expand_path("id_request", __dir__)
    autoload :KeywordRequest, ::File.expand_path("keyword_request", __dir__)
    autoload :SearchRequest, ::File.expand_path("search_request", __dir__)
    autoload :SearchRequestParams, ::File.expand_path("search_request_params", __dir__)
    autoload :SocialCallRequest, ::File.expand_path("social_call_request", __dir__)
    autoload :SocialCallRequestParams, ::File.expand_path("social_call_request_params", __dir__)
    autoload :SupportTicketRequest, ::File.expand_path("support_ticket_request", __dir__)
    autoload :UrlRequest, ::File.expand_path("url_request", __dir__)
    autoload :UsernameRequest, ::File.expand_path("username_request", __dir__)
  end
end
