<?php

namespace EveryInfra\Sdk\Api\V1;

use EveryInfra\Sdk\Api\V1\Account\AccountRequestBuilder;
use EveryInfra\Sdk\Api\V1\Chat\ChatRequestBuilder;
use EveryInfra\Sdk\Api\V1\Email\EmailRequestBuilder;
use EveryInfra\Sdk\Api\V1\Jobs\JobsRequestBuilder;
use EveryInfra\Sdk\Api\V1\Market\MarketRequestBuilder;
use EveryInfra\Sdk\Api\V1\ModelsRequests\ModelsRequestBuilder;
use EveryInfra\Sdk\Api\V1\Proxy\ProxyRequestBuilder;
use EveryInfra\Sdk\Api\V1\Search\SearchRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\SocialRequestBuilder;
use EveryInfra\Sdk\Api\V1\Support\SupportRequestBuilder;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\RequestAdapter;

/**
 * Builds and executes requests for operations under /api/v1
*/
class V1RequestBuilder extends BaseRequestBuilder 
{
    /**
     * The account property
    */
    public function account(): AccountRequestBuilder {
        return new AccountRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The chat property
    */
    public function chat(): ChatRequestBuilder {
        return new ChatRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The email property
    */
    public function email(): EmailRequestBuilder {
        return new EmailRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The jobs property
    */
    public function jobs(): JobsRequestBuilder {
        return new JobsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The market property
    */
    public function market(): MarketRequestBuilder {
        return new MarketRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The models property
    */
    public function models(): ModelsRequestBuilder {
        return new ModelsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The proxy property
    */
    public function proxy(): ProxyRequestBuilder {
        return new ProxyRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The search property
    */
    public function search(): SearchRequestBuilder {
        return new SearchRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The social property
    */
    public function social(): SocialRequestBuilder {
        return new SocialRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The support property
    */
    public function support(): SupportRequestBuilder {
        return new SupportRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * Instantiates a new V1RequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

}
