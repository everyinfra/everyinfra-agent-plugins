# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class UrlRequest
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # Full public video, post, or webpage URL.
      attr_accessor :url

      # Instantiates a new UrlRequest and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a url_request
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        UrlRequest.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "url" => ->(n) { @url = n.get_string_value }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_string_value("url", @url)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
