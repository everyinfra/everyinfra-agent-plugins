package com.everyinfra.sdk.api.v1.social.pinduoduo;

import com.everyinfra.sdk.api.v1.social.pinduoduo.reviews.ReviewsRequestBuilder;
import com.everyinfra.sdk.api.v1.social.pinduoduo.search.SearchRequestBuilder;
import com.everyinfra.sdk.api.v1.social.pinduoduo.shop_products.ShopProductsRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/pinduoduo
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class PinduoduoRequestBuilder extends BaseRequestBuilder {
    /**
     * The reviews property
     * @return a {@link ReviewsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ReviewsRequestBuilder reviews() {
        return new ReviewsRequestBuilder(pathParameters, requestAdapter);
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
     * The shop_products property
     * @return a {@link ShopProductsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ShopProductsRequestBuilder shopProducts() {
        return new ShopProductsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link PinduoduoRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public PinduoduoRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/pinduoduo", pathParameters);
    }
    /**
     * Instantiates a new {@link PinduoduoRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public PinduoduoRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/pinduoduo", rawUrl);
    }
}
