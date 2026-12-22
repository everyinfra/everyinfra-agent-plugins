<?php

namespace EveryInfra\Sdk\Models;

use Microsoft\Kiota\Abstractions\Serialization\AdditionalDataHolder;
use Microsoft\Kiota\Abstractions\Serialization\Parsable;
use Microsoft\Kiota\Abstractions\Serialization\ParseNode;
use Microsoft\Kiota\Abstractions\Serialization\SerializationWriter;

class ChatCompletionRequest implements AdditionalDataHolder, Parsable 
{
    /**
     * @var array<string, mixed>|null $additionalData Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    */
    private ?array $additionalData = null;
    
    /**
     * @var int|null $max_tokens The max_tokens property
    */
    private ?int $max_tokens = null;
    
    /**
     * @var array<ChatCompletionRequest_messages>|null $messages The messages property
    */
    private ?array $messages = null;
    
    /**
     * @var string|null $model Model ID returned by GET /api/v1/models.
    */
    private ?string $model = null;
    
    /**
     * @var float|null $temperature The temperature property
    */
    private ?float $temperature = null;
    
    /**
     * Instantiates a new ChatCompletionRequest and sets the default values.
    */
    public function __construct() {
        $this->setAdditionalData([]);
    }

    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param ParseNode $parseNode The parse node to use to read the discriminator value and create the object
     * @return ChatCompletionRequest
    */
    public static function createFromDiscriminatorValue(ParseNode $parseNode): ChatCompletionRequest {
        return new ChatCompletionRequest();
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
            'max_tokens' => fn(ParseNode $n) => $o->setMaxTokens($n->getIntegerValue()),
            'messages' => fn(ParseNode $n) => $o->setMessages($n->getCollectionOfObjectValues([ChatCompletionRequest_messages::class, 'createFromDiscriminatorValue'])),
            'model' => fn(ParseNode $n) => $o->setModel($n->getStringValue()),
            'temperature' => fn(ParseNode $n) => $o->setTemperature($n->getFloatValue()),
        ];
    }

    /**
     * Gets the max_tokens property value. The max_tokens property
     * @return int|null
    */
    public function getMaxTokens(): ?int {
        return $this->max_tokens;
    }

    /**
     * Gets the messages property value. The messages property
     * @return array<ChatCompletionRequest_messages>|null
    */
    public function getMessages(): ?array {
        return $this->messages;
    }

    /**
     * Gets the model property value. Model ID returned by GET /api/v1/models.
     * @return string|null
    */
    public function getModel(): ?string {
        return $this->model;
    }

    /**
     * Gets the temperature property value. The temperature property
     * @return float|null
    */
    public function getTemperature(): ?float {
        return $this->temperature;
    }

    /**
     * Serializes information the current object
     * @param SerializationWriter $writer Serialization writer to use to serialize this model
    */
    public function serialize(SerializationWriter $writer): void {
        $writer->writeIntegerValue('max_tokens', $this->getMaxTokens());
        $writer->writeCollectionOfObjectValues('messages', $this->getMessages());
        $writer->writeStringValue('model', $this->getModel());
        $writer->writeFloatValue('temperature', $this->getTemperature());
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
     * Sets the max_tokens property value. The max_tokens property
     * @param int|null $value Value to set for the max_tokens property.
    */
    public function setMaxTokens(?int $value): void {
        $this->max_tokens = $value;
    }

    /**
     * Sets the messages property value. The messages property
     * @param array<ChatCompletionRequest_messages>|null $value Value to set for the messages property.
    */
    public function setMessages(?array $value): void {
        $this->messages = $value;
    }

    /**
     * Sets the model property value. Model ID returned by GET /api/v1/models.
     * @param string|null $value Value to set for the model property.
    */
    public function setModel(?string $value): void {
        $this->model = $value;
    }

    /**
     * Sets the temperature property value. The temperature property
     * @param float|null $value Value to set for the temperature property.
    */
    public function setTemperature(?float $value): void {
        $this->temperature = $value;
    }

}
