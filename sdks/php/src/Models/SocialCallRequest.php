<?php

namespace EveryInfra\Sdk\Models;

use Microsoft\Kiota\Abstractions\Serialization\AdditionalDataHolder;
use Microsoft\Kiota\Abstractions\Serialization\Parsable;
use Microsoft\Kiota\Abstractions\Serialization\ParseNode;
use Microsoft\Kiota\Abstractions\Serialization\SerializationWriter;

class SocialCallRequest implements AdditionalDataHolder, Parsable 
{
    /**
     * @var string|null $action Action ID (e.g. search, profile, comments, transcript, reviews, shop_products).
    */
    private ?string $action = null;
    
    /**
     * @var array<string, mixed>|null $additionalData Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    */
    private ?array $additionalData = null;
    
    /**
     * @var SocialCallRequest_params|null $params Endpoint-specific parameters.
    */
    private ?SocialCallRequest_params $params = null;
    
    /**
     * @var string|null $platform Platform ID from the 139-platform catalog (e.g. tiktok, youtube, twitter, xiaohongshu, amazon, pinduoduo).
    */
    private ?string $platform = null;
    
    /**
     * Instantiates a new SocialCallRequest and sets the default values.
    */
    public function __construct() {
        $this->setAdditionalData([]);
    }

    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param ParseNode $parseNode The parse node to use to read the discriminator value and create the object
     * @return SocialCallRequest
    */
    public static function createFromDiscriminatorValue(ParseNode $parseNode): SocialCallRequest {
        return new SocialCallRequest();
    }

    /**
     * Gets the action property value. Action ID (e.g. search, profile, comments, transcript, reviews, shop_products).
     * @return string|null
    */
    public function getAction(): ?string {
        return $this->action;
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
            'action' => fn(ParseNode $n) => $o->setAction($n->getStringValue()),
            'params' => fn(ParseNode $n) => $o->setParams($n->getObjectValue([SocialCallRequest_params::class, 'createFromDiscriminatorValue'])),
            'platform' => fn(ParseNode $n) => $o->setPlatform($n->getStringValue()),
        ];
    }

    /**
     * Gets the params property value. Endpoint-specific parameters.
     * @return SocialCallRequest_params|null
    */
    public function getParams(): ?SocialCallRequest_params {
        return $this->params;
    }

    /**
     * Gets the platform property value. Platform ID from the 139-platform catalog (e.g. tiktok, youtube, twitter, xiaohongshu, amazon, pinduoduo).
     * @return string|null
    */
    public function getPlatform(): ?string {
        return $this->platform;
    }

    /**
     * Serializes information the current object
     * @param SerializationWriter $writer Serialization writer to use to serialize this model
    */
    public function serialize(SerializationWriter $writer): void {
        $writer->writeStringValue('action', $this->getAction());
        $writer->writeObjectValue('params', $this->getParams());
        $writer->writeStringValue('platform', $this->getPlatform());
        $writer->writeAdditionalData($this->getAdditionalData());
    }

    /**
     * Sets the action property value. Action ID (e.g. search, profile, comments, transcript, reviews, shop_products).
     * @param string|null $value Value to set for the action property.
    */
    public function setAction(?string $value): void {
        $this->action = $value;
    }

    /**
     * Sets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @param array<string,mixed> $value Value to set for the AdditionalData property.
    */
    public function setAdditionalData(?array $value): void {
        $this->additionalData = $value;
    }

    /**
     * Sets the params property value. Endpoint-specific parameters.
     * @param SocialCallRequest_params|null $value Value to set for the params property.
    */
    public function setParams(?SocialCallRequest_params $value): void {
        $this->params = $value;
    }

    /**
     * Sets the platform property value. Platform ID from the 139-platform catalog (e.g. tiktok, youtube, twitter, xiaohongshu, amazon, pinduoduo).
     * @param string|null $value Value to set for the platform property.
    */
    public function setPlatform(?string $value): void {
        $this->platform = $value;
    }

}
