package com.everyinfra.sdk.api.v1.jobs;

import com.everyinfra.sdk.api.v1.jobs.item.WithJobItemRequestBuilder;
import com.microsoft.kiota.BaseRequestBuilder;
import com.microsoft.kiota.RequestAdapter;
import java.util.HashMap;
import java.util.Objects;
/**
 * Builds and executes requests for operations under /api/v1/jobs
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public class JobsRequestBuilder extends BaseRequestBuilder {
    /**
     * Gets an item from the com.everyinfra.sdk.api.v1.jobs.item collection
     * @param job_id Job ID returned by an async API call
     * @return a {@link WithJobItemRequestBuilder}
     */
    @jakarta.annotation.Nonnull
    public WithJobItemRequestBuilder byJob_id(@jakarta.annotation.Nonnull final String job_id) {
        Objects.requireNonNull(job_id);
        final HashMap<String, Object> urlTplParams = new HashMap<String, Object>(this.pathParameters);
        urlTplParams.put("job_id", job_id);
        return new WithJobItemRequestBuilder(urlTplParams, requestAdapter);
    }
    /**
     * Instantiates a new {@link JobsRequestBuilder} and sets the default values.
     * @param pathParameters Path parameters for the request
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public JobsRequestBuilder(@jakarta.annotation.Nonnull final HashMap<String, Object> pathParameters, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/jobs", pathParameters);
    }
    /**
     * Instantiates a new {@link JobsRequestBuilder} and sets the default values.
     * @param rawUrl The raw URL to use for the request builder.
     * @param requestAdapter The request adapter to use to execute the requests.
     */
    public JobsRequestBuilder(@jakarta.annotation.Nonnull final String rawUrl, @jakarta.annotation.Nonnull final RequestAdapter requestAdapter) {
        super(requestAdapter, "{+baseurl}/api/v1/jobs", rawUrl);
    }
}
