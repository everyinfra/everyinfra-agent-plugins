package com.everyinfra.sdk.api.v1.social.amazon;

import com.everyinfra.sdk.api.v1.social.amazon.product_detail.ProductDetailRequestBuilder;
import com.everyinfra.sdk.api.v1.social.amazon.search.SearchRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/amazon
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class AmazonRequestBuilder extends BaseRequestBuilder {
    /**
     * The product_detail property
     * @return a {@link ProductDetailRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ProductDetailRequestBuilder productDetail() {
        return new ProductDetailRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The search property
     * @return a {@link SearchRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public SearchRequestBuilder search() {
        return new SearchRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link AmazonRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public AmazonRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/amazon", pathParameters);
    }
    /**
     * Instantiates a new {@link AmazonRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public AmazonRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/amazon", rawUrl);
    }
}
