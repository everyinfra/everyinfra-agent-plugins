package com.everyinfra.sdk.api.v1.social.xiaohongshu;

import com.everyinfra.sdk.api.v1.social.xiaohongshu.comments_batch.CommentsBatchRequestBuilder;
import com.everyinfra.sdk.api.v1.social.xiaohongshu.pgy_content_square.PgyContentSquareRequestBuilder;
import com.everyinfra.sdk.api.v1.social.xiaohongshu.search.SearchRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/xiaohongshu
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class XiaohongshuRequestBuilder extends BaseRequestBuilder {
    /**
     * The comments_batch property
     * @return a {@link CommentsBatchRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public CommentsBatchRequestBuilder commentsBatch() {
        return new CommentsBatchRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The pgy_content_square property
     * @return a {@link PgyContentSquareRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public PgyContentSquareRequestBuilder pgyContentSquare() {
        return new PgyContentSquareRequestBuilder(pathParameters, requestAdapter);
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
     * Instantiates a new {@link XiaohongshuRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public XiaohongshuRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/xiaohongshu", pathParameters);
    }
    /**
     * Instantiates a new {@link XiaohongshuRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public XiaohongshuRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/xiaohongshu", rawUrl);
    }
}
