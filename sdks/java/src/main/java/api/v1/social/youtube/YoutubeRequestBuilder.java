package com.everyinfra.sdk.api.v1.social.youtube;

import com.everyinfra.sdk.api.v1.social.youtube.transcript.TranscriptRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/youtube
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class YoutubeRequestBuilder extends BaseRequestBuilder {
    /**
     * The transcript property
     * @return a {@link TranscriptRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public TranscriptRequestBuilder transcript() {
        return new TranscriptRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link YoutubeRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public YoutubeRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/youtube", pathParameters);
    }
    /**
     * Instantiates a new {@link YoutubeRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public YoutubeRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/youtube", rawUrl);
    }
}
