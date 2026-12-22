package com.everyinfra.sdk.api.v1.social.twitter;

import com.everyinfra.sdk.api.v1.social.twitter.comments.CommentsRequestBuilder;
import com.everyinfra.sdk.api.v1.social.twitter.profile.ProfileRequestBuilder;
import com.everyinfra.sdk.api.v1.social.twitter.search.SearchRequestBuilder;
import com.everyinfra.sdk.api.v1.social.twitter.user_posts.UserPostsRequestBuilder;
import com.everyinfra.sdk.api.v1.social.twitter.video_transcript.VideoTranscriptRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/social/twitter
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class TwitterRequestBuilder extends BaseRequestBuilder {
    /**
     * The comments property
     * @return a {@link CommentsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public CommentsRequestBuilder comments() {
        return new CommentsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The profile property
     * @return a {@link ProfileRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ProfileRequestBuilder profile() {
        return new ProfileRequestBuilder(pathParameters, requestAdapter);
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
     * The user_posts property
     * @return a {@link UserPostsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public UserPostsRequestBuilder userPosts() {
        return new UserPostsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The video_transcript property
     * @return a {@link VideoTranscriptRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public VideoTranscriptRequestBuilder videoTranscript() {
        return new VideoTranscriptRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link TwitterRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public TwitterRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/twitter", pathParameters);
    }
    /**
     * Instantiates a new {@link TwitterRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public TwitterRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social/twitter", rawUrl);
    }
}
