package com.everyinfra.sdk.api.v1.social.bilibili;

import com.everyinfra.sdk.api.v1.social.bilibili.subtitles.SubtitlesRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/bilibili
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class BilibiliRequestBuilder extends BaseRequestBuilder {
    /**
     * The subtitles property
     * @return a {@link SubtitlesRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public SubtitlesRequestBuilder subtitles() {
        return new SubtitlesRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link BilibiliRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public BilibiliRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/bilibili", pathParameters);
    }
    /**
     * Instantiates a new {@link BilibiliRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public BilibiliRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/bilibili", rawUrl);
    }
}
