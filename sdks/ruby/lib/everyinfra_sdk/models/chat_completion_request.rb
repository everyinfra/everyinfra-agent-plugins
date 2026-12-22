# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class ChatCompletionRequest
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # The max_tokens property
      attr_accessor :max_tokens

      # The messages property
      attr_accessor :messages

      # Model ID returned by GET /api/v1/models.
      attr_accessor :model

      # The temperature property
      attr_accessor :temperature

      # Instantiates a new ChatCompletionRequest and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a chat_completion_request
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        ChatCompletionRequest.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "max_tokens" => ->(n) { @max_tokens = n.get_number_value },
          "messages" => ->(n) { @messages = n.get_collection_of_object_values(->(pn) { EveryInfraSdk::Models::ChatCompletionRequestMessages.create_from_discriminator_value(pn) }) },
          "model" => ->(n) { @model = n.get_string_value },
          "temperature" => ->(n) { @temperature = n.get_float_value }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_number_value("max_tokens", @max_tokens)
        writer.write_collection_of_object_values("messages", @messages)
        writer.write_string_value("model", @model)
        writer.write_float_value("temperature", @temperature)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
