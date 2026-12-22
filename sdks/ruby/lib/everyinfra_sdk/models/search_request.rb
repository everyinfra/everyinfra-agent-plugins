# frozen_string_literal: true

require "microsoft_kiota_abstractions"

module EveryInfraSdk
  module Models
    class SearchRequest
      include MicrosoftKiotaAbstractions::Parsable
      include MicrosoftKiotaAbstractions::AdditionalDataHolder

      # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
      attr_accessor :additional_data

      # Tool parameters (e.g. q and num for web search, url for read/map, target for crawl).
      attr_accessor :params

      # Search, extraction, or crawl tool ID.
      attr_accessor :tool

      # Instantiates a new SearchRequest and sets the default values.
      # @return a void
      def initialize
        @additional_data = {}
      end

      # Creates a new instance of the appropriate class based on discriminator value
      # @param parse_node The parse node to use to read the discriminator value and create the object
      # @return a search_request
      def self.create_from_discriminator_value(parse_node)
        raise StandardError, "parse_node cannot be null" if parse_node.nil?

        SearchRequest.new
      end

      # The deserialization information for the current model
      # @return a i_dictionary
      def get_field_deserializers
        {
          "params" => ->(n) { @params = n.get_object_value(->(pn) { EveryInfraSdk::Models::SearchRequestParams.create_from_discriminator_value(pn) }) },
          "tool" => ->(n) { @tool = n.get_enum_value(EveryInfraSdk::Models::SearchRequestTool) }
        }
      end

      # Serializes information the current object
      # @param writer Serialization writer to use to serialize this model
      # @return a void
      def serialize(writer)
        raise StandardError, "writer cannot be null" if writer.nil?

        writer.write_object_value("params", @params)
        writer.write_enum_value("tool", @tool)
        writer.write_additional_data(@additional_data)
      end
    end
  end
end
