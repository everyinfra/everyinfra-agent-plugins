# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class ChatCompletionRequestMessages
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # The content property
      attr_accessor :content

      # The role property
      attr_accessor :role

      # Instantiates a new ChatCompletionRequestMessages and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a chat_completion_request_messages
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        ChatCompletionRequestMessages.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "content" => ->(n) { @content = n.get_string_value },
          "role" => ->(n) { @role = n.get_enum_value(EveryInfraSdk::Models::ChatCompletionRequestMessagesRole) }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_string_value("content", @content)
        writer.write_enum_value("role", @role)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
