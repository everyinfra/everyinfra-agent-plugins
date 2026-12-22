# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class ApiEnvelope
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # The cost_usd property
      attr_accessor :cost_usd

      # The data property
      attr_accessor :data

      # The ok property
      attr_accessor :ok

      # The request_id property
      attr_accessor :request_id

      # The status property
      attr_accessor :status

      # Instantiates a new ApiEnvelope and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a api_envelope
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        ApiEnvelope.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "cost_usd" => ->(n) { @cost_usd = n.get_float_value },
          "data" => ->(n) { @data = n.get_object_value(->(pn) { EveryInfraSdk::Models::ApiEnvelopeData.create_from_discriminator_value(pn) }) },
          "ok" => ->(n) { @ok = n.get_boolean_value },
          "request_id" => ->(n) { @request_id = n.get_string_value },
          "status" => ->(n) { @status = n.get_string_value }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_float_value("cost_usd", @cost_usd)
        writer.write_object_value("data", @data)
        writer.write_boolean_value("ok", @ok)
        writer.write_string_value("request_id", @request_id)
        writer.write_string_value("status", @status)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
