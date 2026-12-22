<?php

namespace EveryInfra\Sdk\Api\V1\Social\Xiaohongshu\Pgy_content_square;

use EveryInfra\Sdk\Models\ApiEnvelope;
use EveryInfra\Sdk\Models\GenericParamsRequest;
use Exception;
use Http\Promise\Promise;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\HttpMethod;
use Microsoft\Kiota\Abstractions\RequestAdapter;
use Microsoft\Kiota\Abstractions\RequestInformation;

/**
 * Builds and executes requests for operations under /api/v1/social/xiaohongshu/pgy_content_square
*/
class Pgy_content_squareRequestBuilder extends BaseRequestBuilder 
{
    /**
     * Instantiates a new Pgy_content_squareRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/social/xiaohongshu/pgy_content_square');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

    /**
     * Screen Xiaohongshu Pugongying creator square ($16.00/1K)
     * @param GenericParamsRequest $body Endpoint-specific JSON parameters.
     * @param Pgy_content_squareRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return Promise<ApiEnvelope|null>
     * @throws Exception
    */
    public function post(GenericParamsRequest $body, ?Pgy_content_squareRequestBuilderPostRequestConfiguration $requestConfiguration = null): Promise {
        $requestInfo = $this->toPostRequestInformation($body, $requestConfiguration);
        return $this->requestAdapter->sendAsync($requestInfo, [ApiEnvelope::class, 'createFromDiscriminatorValue'], null);
    }

    /**
     * Screen Xiaohongshu Pugongying creator square ($16.00/1K)
     * @param GenericParamsRequest $body Endpoint-specific JSON parameters.
     * @param Pgy_content_squareRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return RequestInformation
    */
    public function toPostRequestInformation(GenericParamsRequest $body, ?Pgy_content_squareRequestBuilderPostRequestConfiguration $requestConfiguration = null): RequestInformation {
        $requestInfo = new RequestInformation();
        $requestInfo->urlTemplate = $this->urlTemplate;
        $requestInfo->pathParameters = $this->pathParameters;
        $requestInfo->httpMethod = HttpMethod::POST;
        if ($requestConfiguration !== null) {
            $requestInfo->addHeaders($requestConfiguration->headers);
            $requestInfo->addRequestOptions(...$requestConfiguration->options);
        }
        $requestInfo->tryAddHeader('Accept', "application/json");
        $requestInfo->setContentFromParsable($this->requestAdapter, "application/json", $body);
        return $requestInfo;
    }

    /**
     * Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
     * @param string $rawUrl The raw URL to use for the request builder.
     * @return Pgy_content_squareRequestBuilder
    */
    public function withUrl(string $rawUrl): Pgy_content_squareRequestBuilder {
        return new Pgy_content_squareRequestBuilder($rawUrl, $this->requestAdapter);
    }

}
