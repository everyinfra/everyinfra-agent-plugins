<?php

namespace EveryInfra\Sdk\Api\V1\Social\Amazon\Product_detail;

use EveryInfra\Sdk\Models\ApiEnvelope;
use EveryInfra\Sdk\Models\GenericParamsRequest;
use Exception;
use Http\Promise\Promise;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\HttpMethod;
use Microsoft\Kiota\Abstractions\RequestAdapter;
use Microsoft\Kiota\Abstractions\RequestInformation;

/**
 * Builds and executes requests for operations under /api/v1/social/amazon/product_detail
*/
class Product_detailRequestBuilder extends BaseRequestBuilder 
{
    /**
     * Instantiates a new Product_detailRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/social/amazon/product_detail');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

    /**
     * Fetch Amazon product detail by ASIN or URL
     * @param GenericParamsRequest $body Endpoint-specific JSON parameters.
     * @param Product_detailRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return Promise<ApiEnvelope|null>
     * @throws Exception
    */
    public function post(GenericParamsRequest $body, ?Product_detailRequestBuilderPostRequestConfiguration $requestConfiguration = null): Promise {
        $requestInfo = $this->toPostRequestInformation($body, $requestConfiguration);
        return $this->requestAdapter->sendAsync($requestInfo, [ApiEnvelope::class, 'createFromDiscriminatorValue'], null);
    }

    /**
     * Fetch Amazon product detail by ASIN or URL
     * @param GenericParamsRequest $body Endpoint-specific JSON parameters.
     * @param Product_detailRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return RequestInformation
    */
    public function toPostRequestInformation(GenericParamsRequest $body, ?Product_detailRequestBuilderPostRequestConfiguration $requestConfiguration = null): RequestInformation {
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
     * @return Product_detailRequestBuilder
    */
    public function withUrl(string $rawUrl): Product_detailRequestBuilder {
        return new Product_detailRequestBuilder($rawUrl, $this->requestAdapter);
    }

}
