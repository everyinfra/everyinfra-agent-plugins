<?php

namespace EveryInfra\Sdk\Models;

use Microsoft\Kiota\Abstractions\Serialization\AdditionalDataHolder;
use Microsoft\Kiota\Abstractions\Serialization\Parsable;
use Microsoft\Kiota\Abstractions\Serialization\ParseNode;
use Microsoft\Kiota\Abstractions\Serialization\SerializationWriter;

class SearchRequest implements AdditionalDataHolder, Parsable 
{
    /**
     * @var array<string, mixed>|null $additionalData Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    */
    private ?array $additionalData = null;
    
    /**
     * @var SearchRequest_params|null $params Tool parameters (e.g. q and num for web search, url for read/map, target for crawl).
    */
    private ?SearchRequest_params $params = null;
    
    /**
     * @var SearchRequest_tool|null $tool Search, extraction, or crawl tool ID.
    */
    private ?SearchRequest_tool $tool = null;
    
    /**
     * Instantiates a new SearchRequest and sets the default values.
    */
    public function __construct() {
        $this->setAdditionalData([]);
    }

    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param ParseNode $parseNode The parse node to use to read the discriminator value and create the object
     * @return SearchRequest
    */
    public static function createFromDiscriminatorValue(ParseNode $parseNode): SearchRequest {
        return new SearchRequest();
    }

    /**
     * Gets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @return array<string, mixed>|null
    */
    public function getAdditionalData(): ?array {
        return $this->additionalData;
    }

    /**
     * The deserialization information for the current model
     * @return array<string, callable(ParseNode): void>
    */
    public function getFieldDeserializers(): array {
        $o = $this;
        return  [
            'params' => fn(ParseNode $n) => $o->setParams($n->getObjectValue([SearchRequest_params::class, 'createFromDiscriminatorValue'])),
            'tool' => fn(ParseNode $n) => $o->setTool($n->getEnumValue(SearchRequest_tool::class)),
        ];
    }

    /**
     * Gets the params property value. Tool parameters (e.g. q and num for web search, url for read/map, target for crawl).
     * @return SearchRequest_params|null
    */
    public function getParams(): ?SearchRequest_params {
        return $this->params;
    }

    /**
     * Gets the tool property value. Search, extraction, or crawl tool ID.
     * @return SearchRequest_tool|null
    */
    public function getTool(): ?SearchRequest_tool {
        return $this->tool;
    }

    /**
     * Serializes information the current object
     * @param SerializationWriter $writer Serialization writer to use to serialize this model
    */
    public function serialize(SerializationWriter $writer): void {
        $writer->writeObjectValue('params', $this->getParams());
        $writer->writeEnumValue('tool', $this->getTool());
        $writer->writeAdditionalData($this->getAdditionalData());
    }

    /**
     * Sets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @param array<string,mixed> $value Value to set for the AdditionalData property.
    */
    public function setAdditionalData(?array $value): void {
        $this->additionalData = $value;
    }

    /**
     * Sets the params property value. Tool parameters (e.g. q and num for web search, url for read/map, target for crawl).
     * @param SearchRequest_params|null $value Value to set for the params property.
    */
    public function setParams(?SearchRequest_params $value): void {
        $this->params = $value;
    }

    /**
     * Sets the tool property value. Search, extraction, or crawl tool ID.
     * @param SearchRequest_tool|null $value Value to set for the tool property.
    */
    public function setTool(?SearchRequest_tool $value): void {
        $this->tool = $value;
    }

}
