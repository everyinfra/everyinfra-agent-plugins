package com.everyinfra.sdk.models;

import com.microsoft.kiota.serialization.AdditionalDataHolder;
import com.microsoft.kiota.serialization.Parsable;
import com.microsoft.kiota.serialization.ParseNode;
import com.microsoft.kiota.serialization.SerializationWriter;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
@jakarta.annotation.Generated("com.microsoft.kiota")
public class SocialCallRequest implements AdditionalDataHolder, Parsable {
    /**
     * Action ID (e.g. search, profile, comments, transcript, reviews, shop_products).
     */
    private String action;
    /**
     * Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     */
    private Map<String, Object> additionalData;
    /**
     * Endpoint-specific parameters.
     */
    private SocialCallRequestParams params;
    /**
     * Platform ID from the 139-platform catalog (e.g. tiktok, youtube, twitter, xiaohongshu, amazon, pinduoduo).
     */
    private String platform;
    /**
     * Instantiates a new {@link SocialCallRequest} and sets the default values.
     */
    public SocialCallRequest() {
        this.setAdditionalData(new HashMap<>());
    }
    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param parseNode The parse node to use to read the discriminator value and create the object
     * @return a {@link SocialCallRequest}
     */
    @jakarta.annotation.Nonnull
    public static SocialCallRequest createFromDiscriminatorValue(@jakarta.annotation.Nonnull final ParseNode parseNode) {
        Objects.requireNonNull(parseNode);
        return new SocialCallRequest();
    }
    /**
     * Gets the action property value. Action ID (e.g. search, profile, comments, transcript, reviews, shop_products).
     * @return a {@link String}
     */
    @jakarta.annotation.Nullable
    public String getAction() {
        return this.action;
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
        final HashMap<String, java.util.function.Consumer<ParseNode>> deserializerMap = new HashMap<String, java.util.function.Consumer<ParseNode>>(3);
        deserializerMap.put("action", (n) -> { this.setAction(n.getStringValue()); });
        deserializerMap.put("params", (n) -> { this.setParams(n.getObjectValue(SocialCallRequestParams::createFromDiscriminatorValue)); });
        deserializerMap.put("platform", (n) -> { this.setPlatform(n.getStringValue()); });
        return deserializerMap;
    }
    /**
     * Gets the params property value. Endpoint-specific parameters.
     * @return a {@link SocialCallRequestParams}
     */
    @jakarta.annotation.Nullable
    public SocialCallRequestParams getParams() {
        return this.params;
    }
    /**
     * Gets the platform property value. Platform ID from the 139-platform catalog (e.g. tiktok, youtube, twitter, xiaohongshu, amazon, pinduoduo).
     * @return a {@link String}
     */
    @jakarta.annotation.Nullable
    public String getPlatform() {
        return this.platform;
    }
    /**
     * Serializes information the current object
     * @param writer Serialization writer to use to serialize this model
     */
    public void serialize(@jakarta.annotation.Nonnull final SerializationWriter writer) {
        Objects.requireNonNull(writer);
        writer.writeStringValue("action", this.getAction());
        writer.writeObjectValue("params", this.getParams());
        writer.writeStringValue("platform", this.getPlatform());
        writer.writeAdditionalData(this.getAdditionalData());
    }
    /**
     * Sets the action property value. Action ID (e.g. search, profile, comments, transcript, reviews, shop_products).
     * @param value Value to set for the action property.
     */
    public void setAction(@jakarta.annotation.Nullable final String value) {
        this.action = value;
    }
    /**
     * Sets the AdditionalData property value. Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     * @param value Value to set for the AdditionalData property.
     */
    public void setAdditionalData(@jakarta.annotation.Nullable final Map<String, Object> value) {
        this.additionalData = value;
    }
    /**
     * Sets the params property value. Endpoint-specific parameters.
     * @param value Value to set for the params property.
     */
    public void setParams(@jakarta.annotation.Nullable final SocialCallRequestParams value) {
        this.params = value;
    }
    /**
     * Sets the platform property value. Platform ID from the 139-platform catalog (e.g. tiktok, youtube, twitter, xiaohongshu, amazon, pinduoduo).
     * @param value Value to set for the platform property.
     */
    public void setPlatform(@jakarta.annotation.Nullable final String value) {
        this.platform = value;
    }
}
