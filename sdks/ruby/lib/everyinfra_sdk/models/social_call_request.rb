# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class SocialCallRequest
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Action ID (e.g. search, profile, comments, transcript, reviews, shop_products).
      attr_accessor :action

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # Endpoint-specific parameters.
      attr_accessor :params

      # Platform ID from the 139-platform catalog (e.g. tiktok, youtube, twitter, xiaohongshu, amazon, pinduoduo).
      attr_accessor :platform

      # Instantiates a new SocialCallRequest and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a social_call_request
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        SocialCallRequest.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "action" => ->(n) { @action = n.get_string_value },
          "params" => ->(n) { @params = n.get_object_value(->(pn) { EveryInfraSdk::Models::SocialCallRequestParams.create_from_discriminator_value(pn) }) },
          "platform" => ->(n) { @platform = n.get_string_value }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_string_value("action", @action)
        writer.write_object_value("params", @params)
        writer.write_string_value("platform", @platform)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
