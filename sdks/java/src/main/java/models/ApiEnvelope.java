package com.everyinfra.sdk.models;

import com.microsoft.kiota.serialization.AdditionalDataHolder;
import com.microsoft.kiota.serialization.Parsable;
import com.microsoft.kiota.serialization.ParseNode;
import com.microsoft.kiota.serialization.SerializationWriter;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
@jakarta.annotation.Generated("com.microsoft.kiota")
public class ApiEnvelope implements AdditionalDataHolder, Parsable {
    /**
     * Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     */
    private Map<String, Object> additionalData;
    /**
     * The cost_usd property
     */
    private Double costUsd;
    /**
     * The data property
     */
    private ApiEnvelopeData data;
    /**
     * The ok property
     */
    private Boolean ok;
    /**
     * The request_id property
     */
    private String requestId;
    /**
     * The status property
     */
    private String status;
    /**
     * Instantiates a new {@link ApiEnvelope} and sets the default values.
     */
    public ApiEnvelope() {
        this.setAdditionalData(new HashMap<>());
    }
    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param parseNode The parse node to use to read the discriminator value and create the object
     * @return a {@link ApiEnvelope}
     */
    @jakarta.annotation.Nonnull
    public static ApiEnvelope createFromDiscriminatorValue(@jakarta.annotation.Nonnull final ParseNode parseNode) {
        Objects.requireNonNull(parseNode);
        return new ApiEnvelope();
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
     * Gets the cost_usd property value. The cost_usd property
     * @return a {@link Double}
     */
    @jakarta.annotation.Nullable
    public Double getCostUsd() {
        return this.costUsd;
    }
    /**
     * Gets the data property value. The data property
     * @return a {@link ApiEnvelopeData}
     */
    @jakarta.annotation.Nullable
    public ApiEnvelopeData getData() {
        return this.data;
    }
    /**
     * The deserialization information for the current model
     * @return a {@link Map<String, java.util.function.Consumer<ParseNode>>}
     */
    @jakarta.annotation.Nonnull
    public Map<String, java.util.function.Consumer<ParseNode>> getFieldDeserializers() {
        final HashMap<String, java.util.function.Consumer<ParseNode>> deserializerMap = new HashMap<String, java.util.function.Consumer<ParseNode>>(5);
        deserializerMap.put("cost_usd", (n) -> { this.setCostUsd(n.getDoubleValue()); });
        deserializerMap.put("data", (n) -> { this.setData(n.getObjectValue(ApiEnvelopeData::createFromDiscriminatorValue)); });
        deserializerMap.put("ok", (n) -> { this.setOk(n.getBooleanValue()); });
        deserializerMap.put("request_id", (n) -> { this.setRequestId(n.getStringValue()); });
        deserializerMap.put("status", (n) -> { this.setStatus(n.getStringValue()); });
        return deserializerMap;
    }
    /**
     * Gets the ok property value. The ok property
     * @return a {@link Boolean}
     */
    @jakarta.annotation.Nullable
    public Boolean getOk() {
        return this.ok;
    }
    /**
     * Gets the request_id property value. The request_id property
     * @return a {@link String}
     */
    @jakarta.annotation.Nullable
    public String getRequestId() {
        return this.requestId;
    }
    /**
     * Gets the status property value. The status property
     * @return a {@link String}
     */
    @jakarta.annotation.Nullable
    public String getStatus() {
        return this.status;
    }
    /**
     * Serializes information the current object
     * @param writer Serialization writer to use to serialize this model
     */
    public void serialize(@jakarta.annotation.Nonnull final SerializationWriter writer) {
        Objects.requireNonNull(writer);
        writer.writeDoubleValue("cost_usd", this.getCostUsd());
        writer.writeObjectValue("data", this.getData());
        writer.writeBooleanValue("ok", this.getOk());
        writer.writeStringValue("request_id", this.getRequestId());
        writer.writeStringValue("status", this.getStatus());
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
     * Sets the cost_usd property value. The cost_usd property
     * @param value Value to set for the cost_usd property.
     */
    public void setCostUsd(@jakarta.annotation.Nullable final Double value) {
        this.costUsd = value;
    }
    /**
     * Sets the data property value. The data property
     * @param value Value to set for the data property.
     */
    public void setData(@jakarta.annotation.Nullable final ApiEnvelopeData value) {
        this.data = value;
    }
    /**
     * Sets the ok property value. The ok property
     * @param value Value to set for the ok property.
     */
    public void setOk(@jakarta.annotation.Nullable final Boolean value) {
        this.ok = value;
    }
    /**
     * Sets the request_id property value. The request_id property
     * @param value Value to set for the request_id property.
     */
    public void setRequestId(@jakarta.annotation.Nullable final String value) {
        this.requestId = value;
    }
    /**
     * Sets the status property value. The status property
     * @param value Value to set for the status property.
     */
    public void setStatus(@jakarta.annotation.Nullable final String value) {
        this.status = value;
    }
}
