package com.everyinfra.sdk.api.v1.social.google_maps_reviews;

import com.everyinfra.sdk.api.v1.social.google_maps_reviews.search.SearchRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/google_maps_reviews
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class GoogleMapsReviewsRequestBuilder extends BaseRequestBuilder {
    /**
     * The search property
     * @return a {@link SearchRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public SearchRequestBuilder search() {
        return new SearchRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link GoogleMapsReviewsRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public GoogleMapsReviewsRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/google_maps_reviews", pathParameters);
    }
    /**
     * Instantiates a new {@link GoogleMapsReviewsRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public GoogleMapsReviewsRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/google_maps_reviews", rawUrl);
    }
}
