# frozen_string_literal: true

require "microsoft_kiota_abstractions"
require_relative "./item/with_job_item_request_builder"

module EveryInfraSdk
  module Api
    module V1
      module Jobs
        # Builds and executes requests for operations under #api#v1#jobs
        class JobsRequestBuilder < MicrosoftKiotaAbstractions::BaseRequestBuilder
          # Gets an item from the EveryInfraSdk.api.v1.jobs.item collection
          # @param job_id Job ID returned by an async API call
          # @return a with_job_item_request_builder
          def by_job_id(job_id)
            raise StandardError, "job_id cannot be null" if job_id.nil?

            url_tpl_params = @path_parameters.clone
            url_tpl_params["job_id"] = job_id
            EveryInfraSdk::Api::V1::Jobs::Item::WithJobItemRequestBuilder.new(url_tpl_params, @request_adapter)
          end

          # Instantiates a new JobsRequestBuilder and sets the default values.
          # @param path_parameters Path parameters for the request
          # @param request_adapter The request adapter to use to execute the requests.
          # @return a void
          def initialize(path_parameters, request_adapter)
            super(path_parameters, request_adapter, "{+baseurl}/api/v1/jobs")
          end
        end
      end
    end
  end
end
