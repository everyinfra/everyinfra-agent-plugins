<?php

namespace EveryInfra\Sdk\Models;

use Microsoft\Kiota\Abstractions\Serialization\AdditionalDataHolder;
use Microsoft\Kiota\Abstractions\Serialization\Parsable;
use Microsoft\Kiota\Abstractions\Serialization\ParseNode;
use Microsoft\Kiota\Abstractions\Serialization\SerializationWriter;
use Microsoft\Kiota\Abstractions\Types\TypeUtils;

class CatalogResponse implements AdditionalDataHolder, Parsable 
{
    /**
     * @var array<string, mixed>|null $additionalData Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    */
    private ?array $additionalData = null;
    
    /**
     * @var CatalogResponse_capabilities|null $capabilities The capabilities property
    */
    private ?CatalogResponse_capabilities $capabilities = null;
    
    /**
     * @var array<string>|null $platforms The platforms property
    */
    private ?array $platforms = null;
    
    /**
     * Instantiates a new CatalogResponse and sets the default values.
    */
    public function __construct() {
        $this->setAdditionalData([]);
    }

    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param ParseNode $parseNode The parse node to use to read the discriminator value and create the object
     * @return CatalogResponse
    */
    public static function createFromDiscriminatorValue(ParseNode $parseNode): CatalogResponse {
        return new CatalogResponse();
    }

    /**
     * Gets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @return array<string, mixed>|null
    */
    public function getAdditionalData(): ?array {
        return $this->additionalData;
    }

    /**
     * Gets the capabilities property value. The capabilities property
     * @return CatalogResponse_capabilities|null
    */
    public function getCapabilities(): ?CatalogResponse_capabilities {
        return $this->capabilities;
    }

    /**
     * The deserialization information for the current model
     * @return array<string, callable(ParseNode): void>
    */
    public function getFieldDeserializers(): array {
        $o = $this;
        return  [
            'capabilities' => fn(ParseNode $n) => $o->setCapabilities($n->getObjectValue([CatalogResponse_capabilities::class, 'createFromDiscriminatorValue'])),
            'platforms' => function (ParseNode $n) {
                $val = $n->getCollectionOfPrimitiveValues();
                if (is_array($val)) {
                    TypeUtils::validateCollectionValues($val, 'string');
                }
                /** @var array<string>|null $val */
                $this->setPlatforms($val);
            },
        ];
    }

    /**
     * Gets the platforms property value. The platforms property
     * @return array<string>|null
    */
    public function getPlatforms(): ?array {
        return $this->platforms;
    }

    /**
     * Serializes information the current object
     * @param SerializationWriter $writer Serialization writer to use to serialize this model
    */
    public function serialize(SerializationWriter $writer): void {
        $writer->writeObjectValue('capabilities', $this->getCapabilities());
        $writer->writeCollectionOfPrimitiveValues('platforms', $this->getPlatforms());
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
     * Sets the capabilities property value. The capabilities property
     * @param CatalogResponse_capabilities|null $value Value to set for the capabilities property.
    */
    public function setCapabilities(?CatalogResponse_capabilities $value): void {
        $this->capabilities = $value;
    }

    /**
     * Sets the platforms property value. The platforms property
     * @param array<string>|null $value Value to set for the platforms property.
    */
    public function setPlatforms(?array $value): void {
        $this->platforms = $value;
    }

}
