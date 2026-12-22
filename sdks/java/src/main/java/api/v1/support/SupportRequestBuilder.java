package com.everyinfra.sdk.api.v1.support;

import com.everyinfra.sdk.api.v1.support.tickets.TicketsRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/support
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class SupportRequestBuilder extends BaseRequestBuilder {
    /**
     * The tickets property
     * @return a {@link TicketsRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public TicketsRequestBuilder tickets() {
        return new TicketsRequestBuilder(pathParameters, requestAdapter);
    }
    /**
     * Instantiates a new {@link SupportRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public SupportRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/support", pathParameters);
    }
    /**
     * Instantiates a new {@link SupportRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public SupportRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/support", rawUrl);
    }
}
