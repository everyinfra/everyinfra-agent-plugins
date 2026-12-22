<?php

namespace EveryInfra\Sdk\Api\V1\Social;

use EveryInfra\Sdk\Api\V1\Social\Amazon\AmazonRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Availability\AvailabilityRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Bilibili\BilibiliRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Catalog\CatalogRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Douyin\DouyinRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Fields\FieldsRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Google_maps_reviews\Google_maps_reviewsRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Pinduoduo\PinduoduoRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Tiktok\TiktokRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Twitter\TwitterRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Xiaohongshu\XiaohongshuRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Youtube\YoutubeRequestBuilder;
use EveryInfra\Sdk\Models\ApiEnvelope;
use EveryInfra\Sdk\Models\SocialCallRequest;
use Exception;
use Http\Promise\Promise;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\HttpMethod;
use Microsoft\Kiota\Abstractions\RequestAdapter;
use Microsoft\Kiota\Abstractions\RequestInformation;

/**
 * Builds and executes requests for operations under /api/v1/social
*/
class SocialRequestBuilder extends BaseRequestBuilder 
{
    /**
     * The amazon property
    */
    public function amazon(): AmazonRequestBuilder {
        return new AmazonRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The availability property
    */
    public function availability(): AvailabilityRequestBuilder {
        return new AvailabilityRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The bilibili property
    */
    public function bilibili(): BilibiliRequestBuilder {
        return new BilibiliRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The catalog property
    */
    public function catalog(): CatalogRequestBuilder {
        return new CatalogRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The douyin property
    */
    public function douyin(): DouyinRequestBuilder {
        return new DouyinRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The fields property
    */
    public function fields(): FieldsRequestBuilder {
        return new FieldsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The google_maps_reviews property
    */
    public function google_maps_reviews(): Google_maps_reviewsRequestBuilder {
        return new Google_maps_reviewsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The pinduoduo property
    */
    public function pinduoduo(): PinduoduoRequestBuilder {
        return new PinduoduoRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The tiktok property
    */
    public function tiktok(): TiktokRequestBuilder {
        return new TiktokRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The twitter property
    */
    public function twitter(): TwitterRequestBuilder {
        return new TwitterRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The xiaohongshu property
    */
    public function xiaohongshu(): XiaohongshuRequestBuilder {
        return new XiaohongshuRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The youtube property
    */
    public function youtube(): YoutubeRequestBuilder {
        return new YoutubeRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * Instantiates a new SocialRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/social');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

    /**
     * Call any of 139 platforms (1,151 structured data endpoints)
     * @param SocialCallRequest $body The request body
     * @param SocialRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return Promise<ApiEnvelope|null>
     * @throws Exception
    */
    public function post(SocialCallRequest $body, ?SocialRequestBuilderPostRequestConfiguration $requestConfiguration = null): Promise {
        $requestInfo = $this->toPostRequestInformation($body, $requestConfiguration);
        return $this->requestAdapter->sendAsync($requestInfo, [ApiEnvelope::class, 'createFromDiscriminatorValue'], null);
    }

    /**
     * Call any of 139 platforms (1,151 structured data endpoints)
     * @param SocialCallRequest $body The request body
     * @param SocialRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return RequestInformation
    */
    public function toPostRequestInformation(SocialCallRequest $body, ?SocialRequestBuilderPostRequestConfiguration $requestConfiguration = null): RequestInformation {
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
     * @return SocialRequestBuilder
    */
    public function withUrl(string $rawUrl): SocialRequestBuilder {
        return new SocialRequestBuilder($rawUrl, $this->requestAdapter);
    }

}
