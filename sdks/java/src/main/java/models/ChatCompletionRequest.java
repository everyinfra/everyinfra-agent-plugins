package com.everyinfra.sdk.models;

import com.microsoft.kiota.serialization.AdditionalDataHolder;
import com.microsoft.kiota.serialization.Parsable;
import com.microsoft.kiota.serialization.ParseNode;
import com.microsoft.kiota.serialization.SerializationWriter;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
@jakarta.annotation.Generated("com.microsoft.kiota")
public class ChatCompletionRequest implements AdditionalDataHolder, Parsable {
    /**
     * Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     */
    private Map<String, Object> additionalData;
    /**
     * The max_tokens property
     */
    private Integer maxTokens;
    /**
     * The messages property
     */
    private java.util.List<ChatCompletionRequestMessages> messages;
    /**
     * Model ID returned by GET /api/v1/models.
     */
    private String model;
    /**
     * The temperature property
     */
    private Double temperature;
    /**
     * Instantiates a new {@link ChatCompletionRequest} and sets the default values.
     */
    public ChatCompletionRequest() {
        this.setAdditionalData(new HashMap<>());
    }
    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param parseNode The parse node to use to read the discriminator value and create the object
     * @return a {@link ChatCompletionRequest}
     */
    @jakarta.annotation.Nonnull
    public static ChatCompletionRequest createFromDiscriminatorValue(@jakarta.annotation.Nonnull final ParseNode parseNode) {
        Objects.requireNonNull(parseNode);
        return new ChatCompletionRequest();
    }
    /**
     * Gets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @return a {@link Map<String, Object>}
     */
    @jakarta.annotation.Nonnull
    public Map<String, Object> getAdditionalData() {
        return this.additionalData;
    }
    /**
     * The deserialization information for the current model
     * @return a {@link Map<String, java.util.function.Consumer<ParseNode>>}
     */
    @jakarta.annotation.Nonnull
    public Map<String, java.util.function.Consumer<ParseNode>> getFieldDeserializers() {
        final HashMap<String, java.util.function.Consumer<ParseNode>> deserializerMap = new HashMap<String, java.util.function.Consumer<ParseNode>>(4);
        deserializerMap.put("max_tokens", (n) -> { this.setMaxTokens(n.getIntegerValue()); });
        deserializerMap.put("messages", (n) -> { this.setMessages(n.getCollectionOfObjectValues(ChatCompletionRequestMessages::createFromDiscriminatorValue)); });
        deserializerMap.put("model", (n) -> { this.setModel(n.getStringValue()); });
        deserializerMap.put("temperature", (n) -> { this.setTemperature(n.getDoubleValue()); });
        return deserializerMap;
    }
    /**
     * Gets the max_tokens property value. The max_tokens property
     * @return a {@link Integer}
     */
    @jakarta.annotation.Nullable
    public Integer getMaxTokens() {
        return this.maxTokens;
    }
    /**
     * Gets the messages property value. The messages property
     * @return a {@link java.util.List<ChatCompletionRequestMessages>}
     */
    @jakarta.annotation.Nullable
    public java.util.List<ChatCompletionRequestMessages> getMessages() {
        return this.messages;
    }
    /**
     * Gets the model property value. Model ID returned by GET /api/v1/models.
     * @return a {@link String}
     */
    @jakarta.annotation.Nullable
    public String getModel() {
        return this.model;
    }
    /**
     * Gets the temperature property value. The temperature property
     * @return a {@link Double}
     */
    @jakarta.annotation.Nullable
    public Double getTemperature() {
        return this.temperature;
    }
    /**
     * Serializes information the current object
     * @param writer Serialization writer to use to serialize this model
     */
    public void serialize(@jakarta.annotation.Nonnull final SerializationWriter writer) {
        Objects.requireNonNull(writer);
        writer.writeIntegerValue("max_tokens", this.getMaxTokens());
        writer.writeCollectionOfObjectValues("messages", this.getMessages());
        writer.writeStringValue("model", this.getModel());
        writer.writeDoubleValue("temperature", this.getTemperature());
        writer.writeAdditionalData(this.getAdditionalData());
    }
    /**
     * Sets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @param value Value to set for the AdditionalData property.
     */
    public void setAdditionalData(@jakarta.annotation.Nullable final Map<String, Object> value) {
        this.additionalData = value;
    }
    /**
     * Sets the max_tokens property value. The max_tokens property
     * @param value Value to set for the max_tokens property.
     */
    public void setMaxTokens(@jakarta.annotation.Nullable final Integer value) {
        this.maxTokens = value;
    }
    /**
     * Sets the messages property value. The messages property
     * @param value Value to set for the messages property.
     */
    public void setMessages(@jakarta.annotation.Nullable final java.util.List<ChatCompletionRequestMessages> value) {
        this.messages = value;
    }
    /**
     * Sets the model property value. Model ID returned by GET /api/v1/models.
     * @param value Value to set for the model property.
     */
    public void setModel(@jakarta.annotation.Nullable final String value) {
        this.model = value;
    }
    /**
     * Sets the temperature property value. The temperature property
     * @param value Value to set for the temperature property.
     */
    public void setTemperature(@jakarta.annotation.Nullable final Double value) {
        this.temperature = value;
    }
}
