<?php

namespace EveryInfra\Sdk\Api\V1\Social\Twitter;

use EveryInfra\Sdk\Api\V1\Social\Twitter\Comments\CommentsRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Twitter\Profile\ProfileRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Twitter\Search\SearchRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Twitter\User_posts\User_postsRequestBuilder;
use EveryInfra\Sdk\Api\V1\Social\Twitter\Video_transcript\Video_transcriptRequestBuilder;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\RequestAdapter;

/**
 * Builds and executes requests for operations under /api/v1/social/twitter
*/
class TwitterRequestBuilder extends BaseRequestBuilder 
{
    /**
     * The comments property
    */
    public function comments(): CommentsRequestBuilder {
        return new CommentsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The profile property
    */
    public function profile(): ProfileRequestBuilder {
        return new ProfileRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The search property
    */
    public function search(): SearchRequestBuilder {
        return new SearchRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The user_posts property
    */
    public function user_posts(): User_postsRequestBuilder {
        return new User_postsRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * The video_transcript property
    */
    public function video_transcript(): Video_transcriptRequestBuilder {
        return new Video_transcriptRequestBuilder($this->pathParameters, $this->requestAdapter);
    }
    
    /**
     * Instantiates a new TwitterRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/social/twitter');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

}
