package com.everyinfra.sdk.api.v1.chat;

import com.everyinfra.sdk.api.v1.chat.completions.CompletionsRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/chat
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class ChatRequestBuilder extends BaseRequestBuilder {
    /**
     * The completions property
     * @return a {@link CompletionsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public CompletionsRequestBuilder completions() {
        return new CompletionsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link ChatRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public ChatRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/chat", pathParameters);
    }
    /**
     * Instantiates a new {@link ChatRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public ChatRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/chat", rawUrl);
    }
}
