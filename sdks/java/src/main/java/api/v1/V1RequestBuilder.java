package com.everyinfra.sdk.api.v1;

import com.everyinfra.sdk.api.v1.account.AccountRequestBuilder;
import com.everyinfra.sdk.api.v1.chat.ChatRequestBuilder;
import com.everyinfra.sdk.api.v1.email.EmailRequestBuilder;
import com.everyinfra.sdk.api.v1.jobs.JobsRequestBuilder;
import com.everyinfra.sdk.api.v1.market.MarketRequestBuilder;
import com.everyinfra.sdk.api.v1.modelsrequests.ModelsRequestBuilder;
import com.everyinfra.sdk.api.v1.proxy.ProxyRequestBuilder;
import com.everyinfra.sdk.api.v1.search.SearchRequestBuilder;
import com.everyinfra.sdk.api.v1.social.SocialRequestBuilder;
import com.everyinfra.sdk.api.v1.support.SupportRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class V1RequestBuilder extends BaseRequestBuilder {
    /**
     * The account property
     * @return a {@link AccountRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public AccountRequestBuilder account() {
        return new AccountRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The chat property
     * @return a {@link ChatRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ChatRequestBuilder chat() {
        return new ChatRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The email property
     * @return a {@link EmailRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public EmailRequestBuilder email() {
        return new EmailRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The jobs property
     * @return a {@link JobsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public JobsRequestBuilder jobs() {
        return new JobsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The market property
     * @return a {@link MarketRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public MarketRequestBuilder market() {
        return new MarketRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The models property
     * @return a {@link ModelsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ModelsRequestBuilder models() {
        return new ModelsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The proxy property
     * @return a {@link ProxyRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public ProxyRequestBuilder proxy() {
        return new ProxyRequestBuilder(pathParameters, requestAdapter);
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
     * The social property
     * @return a {@link SocialRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public SocialRequestBuilder social() {
        return new SocialRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * The support property
     * @return a {@link SupportRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public SupportRequestBuilder support() {
        return new SupportRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link V1RequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public V1RequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1", pathParameters);
    }
    /**
     * Instantiates a new {@link V1RequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public V1RequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1", rawUrl);
    }
}
