package com.everyinfra.sdk.api.v1.social;

import com.everyinfra.sdk.api.v1.social.amazon.AmazonRequestBuilder;
import com.everyinfra.sdk.api.v1.social.availability.AvailabilityRequestBuilder;
import com.everyinfra.sdk.api.v1.social.bilibili.BilibiliRequestBuilder;
import com.everyinfra.sdk.api.v1.social.catalog.CatalogRequestBuilder;
import com.everyinfra.sdk.api.v1.social.douyin.DouyinRequestBuilder;
import com.everyinfra.sdk.api.v1.social.fields.FieldsRequestBuilder;
import com.everyinfra.sdk.api.v1.social.google_maps_reviews.GoogleMapsReviewsRequestBuilder;
import com.everyinfra.sdk.api.v1.social.pinduoduo.PinduoduoRequestBuilder;
import com.everyinfra.sdk.api.v1.social.tiktok.TiktokRequestBuilder;
import com.everyinfra.sdk.api.v1.social.twitter.TwitterRequestBuilder;
import com.everyinfra.sdk.api.v1.social.xiaohongshu.XiaohongshuRequestBuilder;
import com.everyinfra.sdk.api.v1.social.youtube.YoutubeRequestBuilder;
import com.everyinfra.sdk.models.ApiEnvelope;
import com.everyinfra.sdk.models.SocialCallRequest;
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
 * Builds and executes requests for operations under /api/v1/social
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class SocialRequestBuilder extends BaseRequestBuilder {
    /**
     * The amazon property
     * @return a {@link AmazonRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public AmazonRequestBuilder amazon() {
        return new AmazonRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The availability property
     * @return a {@link AvailabilityRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public AvailabilityRequestBuilder availability() {
        return new AvailabilityRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The bilibili property
     * @return a {@link BilibiliRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public BilibiliRequestBuilder bilibili() {
        return new BilibiliRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The catalog property
     * @return a {@link CatalogRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public CatalogRequestBuilder catalog() {
        return new CatalogRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The douyin property
     * @return a {@link DouyinRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public DouyinRequestBuilder douyin() {
        return new DouyinRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The fields property
     * @return a {@link FieldsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public FieldsRequestBuilder fields() {
        return new FieldsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The google_maps_reviews property
     * @return a {@link GoogleMapsReviewsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public GoogleMapsReviewsRequestBuilder googleMapsReviews() {
        return new GoogleMapsReviewsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The pinduoduo property
     * @return a {@link PinduoduoRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public PinduoduoRequestBuilder pinduoduo() {
        return new PinduoduoRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The tiktok property
     * @return a {@link TiktokRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public TiktokRequestBuilder tiktok() {
        return new TiktokRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The twitter property
     * @return a {@link TwitterRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public TwitterRequestBuilder twitter() {
        return new TwitterRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The xiaohongshu property
     * @return a {@link XiaohongshuRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public XiaohongshuRequestBuilder xiaohongshu() {
        return new XiaohongshuRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The youtube property
     * @return a {@link YoutubeRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public YoutubeRequestBuilder youtube() {
        return new YoutubeRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link SocialRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public SocialRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social", pathParameters);
    }
    /**
     * Instantiates a new {@link SocialRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public SocialRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/social", rawUrl);
    }
    /**
     * Call any of 139 platforms (1,151 structured data endpoints)
     * @param body The request body
     * @return a {@link ApiEnvelope}
     */
    @jakarta.annotation.Nullable
    public ApiEnvelope post(@jakarta.annotation.Nonnull final SocialCallRequest body) {
        return post(body, null);
    }
    /**
     * Call any of 139 platforms (1,151 structured data endpoints)
     * @param body The request body
     * @param requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return a {@link ApiEnvelope}
     */
    @jakarta.annotation.Nullable
    public ApiEnvelope post(@jakarta.annotation.Nonnull final SocialCallRequest body, @jakarta.annotation.Nullable final java.util.function.Consumer<PostRequestConfiguration> requestConfiguration) {
        Objects.requireNonNull(body);
        final RequestInformation requestInfo = toPostRequestInformation(body, requestConfiguration);
        return this.requestAdapter.send(requestInfo, null, ApiEnvelope::createFromDiscriminatorValue);
    }
    /**
     * Call any of 139 platforms (1,151 structured data endpoints)
     * @param body The request body
     * @return a {@link RequestInformation}
     */
    @jakarta.annotation.Nonnull
    public RequestInformation toPostRequestInformation(@jakarta.annotation.Nonnull final SocialCallRequest body) {
        return toPostRequestInformation(body, null);
    }
    /**
     * Call any of 139 platforms (1,151 structured data endpoints)
     * @param body The request body
     * @param requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return a {@link RequestInformation}
     */
    @jakarta.annotation.Nonnull
    public RequestInformation toPostRequestInformation(@jakarta.annotation.Nonnull final SocialCallRequest body, @jakarta.annotation.Nullable final java.util.function.Consumer<PostRequestConfiguration> requestConfiguration) {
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
     * @return a {@link SocialRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public SocialRequestBuilder withUrl(@jakarta.annotation.Nonnull final String rawUrl) {
        Objects.requireNonNull(rawUrl);
        return new SocialRequestBuilder(rawUrl, requestAdapter);
    }
    /**
     * Configuration for the request such as headers, query parameters, and middleware options.
     */
    @jakarta.annotation.Generated("com.microsoft.kiota")
    public class PostRequestConfiguration extends BaseRequestConfiguration {
    }
}
