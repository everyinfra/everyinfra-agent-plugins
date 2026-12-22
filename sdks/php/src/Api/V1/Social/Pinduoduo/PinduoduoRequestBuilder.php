<?php

namespace EveryInfra\Sdk\Api\V1\Social\Pinduoduo;

use EveryInfra\Sdk\Api\V1\Social\Pinduoduo\Reviews\ReviewsRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Pinduoduo\Search\SearchRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Pinduoduo\Shop_products\Shop_productsRequestBuilder;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\RequestAdapter;

/**
 * Builds and executes requests for operations under /api/v1/social/pinduoduo
*/
class PinduoduoRequestBuilder extends BaseRequestBuilder 
{
    /**
     * The reviews property
    */
    public function reviews(): ReviewsRequestBuilder {
        return new ReviewsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The search property
    */
    public function search(): SearchRequestBuilder {
        return new SearchRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The shop_products property
    */
    public function shop_products(): Shop_productsRequestBuilder {
        return new Shop_productsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * Instantiates a new PinduoduoRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/social/pinduoduo');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

}
