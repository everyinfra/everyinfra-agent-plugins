<?php

namespace EveryInfra\Sdk\Models;

use Microsoft\Kiota\Abstractions\Serialization\AdditionalDataHolder;
use Microsoft\Kiota\Abstractions\Serialization\Parsable;
use Microsoft\Kiota\Abstractions\Serialization\ParseNode;
use Microsoft\Kiota\Abstractions\Serialization\SerializationWriter;

class ApiEnvelope implements AdditionalDataHolder, Parsable 
{
    /**
     * @var array<string, mixed>|null $additionalData Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    */
    private ?array $additionalData = null;
    
    /**
     * @var float|null $cost_usd The cost_usd property
    */
    private ?float $cost_usd = null;
    
    /**
     * @var ApiEnvelope_data|null $data The data property
    */
    private ?ApiEnvelope_data $data = null;
    
    /**
     * @var bool|null $ok The ok property
    */
    private ?bool $ok = null;
    
    /**
     * @var string|null $request_id The request_id property
    */
    private ?string $request_id = null;
    
    /**
     * @var string|null $status The status property
    */
    private ?string $status = null;
    
    /**
     * Instantiates a new ApiEnvelope and sets the default values.
    */
    public function __construct() {
        $this->setAdditionalData([]);
    }

    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param ParseNode $parseNode The parse node to use to read the discriminator value and create the object
     * @return ApiEnvelope
    */
    public static function createFromDiscriminatorValue(ParseNode $parseNode): ApiEnvelope {
        return new ApiEnvelope();
    }

    /**
     * Gets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @return array<string, mixed>|null
    */
    public function getAdditionalData(): ?array {
        return $this->additionalData;
    }

    /**
     * Gets the cost_usd property value. The cost_usd property
     * @return float|null
    */
    public function getCostUsd(): ?float {
        return $this->cost_usd;
    }

    /**
     * Gets the data property value. The data property
     * @return ApiEnvelope_data|null
    */
    public function getData(): ?ApiEnvelope_data {
        return $this->data;
    }

    /**
     * The deserialization information for the current model
     * @return array<string, callable(ParseNode): void>
    */
    public function getFieldDeserializers(): array {
        $o = $this;
        return  [
            'cost_usd' => fn(ParseNode $n) => $o->setCostUsd($n->getFloatValue()),
            'data' => fn(ParseNode $n) => $o->setData($n->getObjectValue([ApiEnvelope_data::class, 'createFromDiscriminatorValue'])),
            'ok' => fn(ParseNode $n) => $o->setOk($n->getBooleanValue()),
            'request_id' => fn(ParseNode $n) => $o->setRequestId($n->getStringValue()),
            'status' => fn(ParseNode $n) => $o->setStatus($n->getStringValue()),
        ];
    }

    /**
     * Gets the ok property value. The ok property
     * @return bool|null
    */
    public function getOk(): ?bool {
        return $this->ok;
    }

    /**
     * Gets the request_id property value. The request_id property
     * @return string|null
    */
    public function getRequestId(): ?string {
        return $this->request_id;
    }

    /**
     * Gets the status property value. The status property
     * @return string|null
    */
    public function getStatus(): ?string {
        return $this->status;
    }

    /**
     * Serializes information the current object
     * @param SerializationWriter $writer Serialization writer to use to serialize this model
    */
    public function serialize(SerializationWriter $writer): void {
        $writer->writeFloatValue('cost_usd', $this->getCostUsd());
        $writer->writeObjectValue('data', $this->getData());
        $writer->writeBooleanValue('ok', $this->getOk());
        $writer->writeStringValue('request_id', $this->getRequestId());
        $writer->writeStringValue('status', $this->getStatus());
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
     * Sets the cost_usd property value. The cost_usd property
     * @param float|null $value Value to set for the cost_usd property.
    */
    public function setCostUsd(?float $value): void {
        $this->cost_usd = $value;
    }

    /**
     * Sets the data property value. The data property
     * @param ApiEnvelope_data|null $value Value to set for the data property.
    */
    public function setData(?ApiEnvelope_data $value): void {
        $this->data = $value;
    }

    /**
     * Sets the ok property value. The ok property
     * @param bool|null $value Value to set for the ok property.
    */
    public function setOk(?bool $value): void {
        $this->ok = $value;
    }

    /**
     * Sets the request_id property value. The request_id property
     * @param string|null $value Value to set for the request_id property.
    */
    public function setRequestId(?string $value): void {
        $this->request_id = $value;
    }

    /**
     * Sets the status property value. The status property
     * @param string|null $value Value to set for the status property.
    */
    public function setStatus(?string $value): void {
        $this->status = $value;
    }

}
