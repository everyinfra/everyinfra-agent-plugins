# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class AsyncJobEnvelope
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # The data property
      attr_accessor :data

      # The job_id property
      attr_accessor :job_id

      # The status property
      attr_accessor :status

      # Instantiates a new AsyncJobEnvelope and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a async_job_envelope
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        AsyncJobEnvelope.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "data" => ->(n) { @data = n.get_object_value(->(pn) { EveryInfraSdk::Models::AsyncJobEnvelopeData.create_from_discriminator_value(pn) }) },
          "job_id" => ->(n) { @job_id = n.get_string_value },
          "status" => ->(n) { @status = n.get_string_value }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_object_value("data", @data)
        writer.write_string_value("job_id", @job_id)
        writer.write_string_value("status", @status)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
