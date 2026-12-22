# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class SupportTicketRequest
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # The category property
      attr_accessor :category

      # The message property
      attr_accessor :message

      # The subject property
      attr_accessor :subject

      # Instantiates a new SupportTicketRequest and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a support_ticket_request
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        SupportTicketRequest.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "category" => ->(n) { @category = n.get_string_value },
          "message" => ->(n) { @message = n.get_string_value },
          "subject" => ->(n) { @subject = n.get_string_value }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_string_value("category", @category)
        writer.write_string_value("message", @message)
        writer.write_string_value("subject", @subject)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
