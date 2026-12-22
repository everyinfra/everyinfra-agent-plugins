package com.everyinfra.sdk.api.v1.social.tiktok;

import com.everyinfra.sdk.api.v1.social.tiktok.search.SearchRequestBuilder;
import com.everyinfra.sdk.api.v1.social.tiktok.transcript.TranscriptRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/tiktok
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class TiktokRequestBuilder extends BaseRequestBuilder {
    /**
     * The search property
     * @return a {@link SearchRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public SearchRequestBuilder search() {
        return new SearchRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The transcript property
     * @return a {@link TranscriptRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public TranscriptRequestBuilder transcript() {
        return new TranscriptRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link TiktokRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public TiktokRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/tiktok", pathParameters);
    }
    /**
     * Instantiates a new {@link TiktokRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public TiktokRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/tiktok", rawUrl);
    }
}
