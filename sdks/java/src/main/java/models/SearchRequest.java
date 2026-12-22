package com.everyinfra.sdk.models;

import com.microsoft.kiota.serialization.AdditionalDataHolder;
import com.microsoft.kiota.serialization.Parsable;
import com.microsoft.kiota.serialization.ParseNode;
import com.microsoft.kiota.serialization.SerializationWriter;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
@jakarta.annotation.Generated("com.microsoft.kiota")
public class SearchRequest implements AdditionalDataHolder, Parsable {
    /**
     * Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
     */
    private Map<String, Object> additionalData;
    /**
     * Tool parameters (e.g. q and num for web search, url for read/map, target for crawl).
     */
    private SearchRequestParams params;
    /**
     * Search, extraction, or crawl tool ID.
     */
    private SearchRequestTool tool;
    /**
     * Instantiates a new {@link SearchRequest} and sets the default values.
     */
    public SearchRequest() {
        this.setAdditionalData(new HashMap<>());
    }
    /**
     * Creates a new instance of the appropriate class based on discriminator value
     * @param parseNode The parse node to use to read the discriminator value and create the object
     * @return a {@link SearchRequest}
     */
    @jakarta.annotation.Nonnull
    public static SearchRequest createFromDiscriminatorValue(@jakarta.annotation.Nonnull final ParseNode parseNode) {
        Objects.requireNonNull(parseNode);
        return new SearchRequest();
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
        final HashMap<String, java.util.function.Consumer<ParseNode>> deserializerMap = new HashMap<String, java.util.function.Consumer<ParseNode>>(2);
        deserializerMap.put("params", (n) -> { this.setParams(n.getObjectValue(SearchRequestParams::createFromDiscriminatorValue)); });
        deserializerMap.put("tool", (n) -> { this.setTool(n.getEnumValue(SearchRequestTool::forValue)); });
        return deserializerMap;
    }
    /**
     * Gets the params property value. Tool parameters (e.g. q and num for web search, url for read/map, target for crawl).
     * @return a {@link SearchRequestParams}
     */
    @jakarta.annotation.Nullable
    public SearchRequestParams getParams() {
        return this.params;
    }
    /**
     * Gets the tool property value. Search, extraction, or crawl tool ID.
     * @return a {@link SearchRequestTool}
     */
    @jakarta.annotation.Nullable
    public SearchRequestTool getTool() {
        return this.tool;
    }
    /**
     * Serializes information the current object
     * @param writer Serialization writer to use to serialize this model
     */
    public void serialize(@jakarta.annotation.Nonnull final SerializationWriter writer) {
        Objects.requireNonNull(writer);
        writer.writeObjectValue("params", this.getParams());
        writer.writeEnumValue("tool", this.getTool());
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
     * Sets the params property value. Tool parameters (e.g. q and num for web search, url for read/map, target for crawl).
     * @param value Value to set for the params property.
     */
    public void setParams(@jakarta.annotation.Nullable final SearchRequestParams value) {
        this.params = value;
    }
    /**
     * Sets the tool property value. Search, extraction, or crawl tool ID.
     * @param value Value to set for the tool property.
     */
    public void setTool(@jakarta.annotation.Nullable final SearchRequestTool value) {
        this.tool = value;
    }
}
