<?php

namespace EveryInfra\Sdk\Api\V1\Jobs;

use EveryInfra\Sdk\Api\V1\Jobs\Item\WithJob_ItemRequestBuilder;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\RequestAdapter;

/**
 * Builds and executes requests for operations under /api/v1/jobs
*/
class JobsRequestBuilder extends BaseRequestBuilder 
{
    /**
     * Gets an item from the EveryInfra/Sdk.api.v1.jobs.item collection
     * @param string $job_id Job ID returned by an async API call
     * @return WithJob_ItemRequestBuilder
    */
    public function byJob_id(string $job_id): WithJob_ItemRequestBuilder {
        $urlTplParams = $this->pathParameters;
        $urlTplParams['job_id'] = $job_id;
        return new WithJob_ItemRequestBuilder($urlTplParams, $this->requestAdapter);
    }

    /**
     * Instantiates a new JobsRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/jobs');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

}
