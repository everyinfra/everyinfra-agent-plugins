package com.everyinfra.sdk.api.v1.social.pinduoduo.shop_products;

import com.everyinfra.sdk.models.ApiEnvelope;
import com.everyinfra.sdk.models.GenericParamsRequest;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.BaseRequestConfiguration;
import com.microsoft.kiota.HttpMethod;
import com.microsoft.kiota.RequestAdapter;
import com.microsoft.kiota.RequestInformation;
import com.microsoft.kiota.RequestOption;
import com.microsoft.kiota.serialization.Parsable;
import com.microsoft.kiota.serialization.ParsableFactory;
import java.util.Collection;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/pinduoduo/shop_products
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class ShopProductsRequestBuilder extends BaseRequestBuilder {
    /**
     * Instantiates a new {@link ShopProductsRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public ShopProductsRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/pinduoduo/shop_products", pathParameters);
    }
    /**
     * Instantiates a new {@link ShopProductsRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public ShopProductsRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/pinduoduo/shop_products", rawUrl);
    }
    /**
     * List products in a Pinduoduo store ($5.56/1K)
     * @param body Endpoint-specific JSON parameters.
     * @return a {@link ApiEnvelope}
     */
    @jakarta.annotation.Nullable
    public ApiEnvelope post(@jakarta.annotation.Nonnull final GenericParamsRequest body) {
        return post(body, null);
    }
    /**
     * List products in a Pinduoduo store ($5.56/1K)
     * @param body Endpoint-specific JSON parameters.
     * @param requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return a {@link ApiEnvelope}
     */
    @jakarta.annotation.Nullable
    public ApiEnvelope post(@jakarta.annotation.Nonnull final GenericParamsRequest body, @jakarta.annotation.Nullable final java.util.function.Consumer<PostRequestConfiguration> requestConfiguration) {
        Objects.requireNonNull(body);
        final RequestInformation requestInfo = toPostRequestInformation(body, requestConfiguration);
        return this.requestAdapter.send(requestInfo, null, ApiEnvelope::createFromDiscriminatorValue);
    }
    /**
     * List products in a Pinduoduo store ($5.56/1K)
     * @param body Endpoint-specific JSON parameters.
     * @return a {@link RequestInformation}
     */
    @jakarta.annotation.Nonnull
    public RequestInformation toPostRequestInformation(@jakarta.annotation.Nonnull final GenericParamsRequest body) {
        return toPostRequestInformation(body, null);
    }
    /**
     * List products in a Pinduoduo store ($5.56/1K)
     * @param body Endpoint-specific JSON parameters.
     * @param requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return a {@link RequestInformation}
     */
    @jakarta.annotation.Nonnull
    public RequestInformation toPostRequestInformation(@jakarta.annotation.Nonnull final GenericParamsRequest body, @jakarta.annotation.Nullable final java.util.function.Consumer<PostRequestConfiguration> requestConfiguration) {
        Objects.requireNonNull(body);
        final RequestInformation requestInfo = new RequestInformation(HttpMethod.POST, urlTemplate, pathParameters);
        requestInfo.configure(requestConfiguration, PostRequestConfiguration::new);
        requestInfo.headers.tryAdd("Accept", "application/json");
        requestInfo.setContentFromParsable(requestAdapter, "application/json", body);
        return requestInfo;
    }
    /**
     * Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
     * @param rawUrl The raw URL to use for the request builder.
     * @return a {@link ShopProductsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ShopProductsRequestBuilder withUrl(@jakarta.annotation.Nonnull final String rawUrl) {
        Objects.requireNonNull(rawUrl);
        return new ShopProductsRequestBuilder(rawUrl, requestAdapter);
    }
    /**
     * Configuration for the request such as headers, query parameters, and middleware options.
     */
    @jakarta.annotation.Generated("com.microsoft.kiota")
    public class PostRequestConfiguration extends BaseRequestConfiguration {
    }
}
