<?php

namespace EveryInfra\Sdk\Api\V1\Social\Xiaohongshu;

use EveryInfra\Sdk\Api\V1\Social\Xiaohongshu\Comments_batch\Comments_batchRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Xiaohongshu\Pgy_content_square\Pgy_content_squareRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Xiaohongshu\Search\SearchRequestBuilder;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\RequestAdapter;

/**
 * Builds and executes requests for operations under /api/v1/social/xiaohongshu
*/
class XiaohongshuRequestBuilder extends BaseRequestBuilder 
{
    /**
     * The comments_batch property
    */
    public function comments_batch(): Comments_batchRequestBuilder {
        return new Comments_batchRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The pgy_content_square property
    */
    public function pgy_content_square(): Pgy_content_squareRequestBuilder {
        return new Pgy_content_squareRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The search property
    */
    public function search(): SearchRequestBuilder {
        return new SearchRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * Instantiates a new XiaohongshuRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/social/xiaohongshu');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

}
