<?php

namespace EveryInfra\Sdk\Api\V1\Support\Tickets;

use EveryInfra\Sdk\Api\V1\Support\Tickets\Item\WithTicket_ItemRequestBuilder;
use EveryInfra\Sdk\Models\ApiEnvelope;
use EveryInfra\Sdk\Models\SupportTicketRequest;
use Exception;
use Http\Promise\Promise;
use Microsoft\Kiota\Abstractions\BaseRequestBuilder;
use Microsoft\Kiota\Abstractions\HttpMethod;
use Microsoft\Kiota\Abstractions\RequestAdapter;
use Microsoft\Kiota\Abstractions\RequestInformation;

/**
 * Builds and executes requests for operations under /api/v1/support/tickets
*/
class TicketsRequestBuilder extends BaseRequestBuilder 
{
    /**
     * Gets an item from the EveryInfra/Sdk.api.v1.support.tickets.item collection
     * @param string $ticket_id Unique identifier of the item
     * @return WithTicket_ItemRequestBuilder
    */
    public function byTicket_id(string $ticket_id): WithTicket_ItemRequestBuilder {
        $urlTplParams = $this->pathParameters;
        $urlTplParams['ticket_id'] = $ticket_id;
        return new WithTicket_ItemRequestBuilder($urlTplParams, $this->requestAdapter);
    }

    /**
     * Instantiates a new TicketsRequestBuilder and sets the default values.
     * @param array<string, mixed>|string $pathParametersOrRawUrl Path parameters for the request or a String representing the raw URL.
     * @param RequestAdapter $requestAdapter The request adapter to use to execute the requests.
    */
    public function __construct($pathParametersOrRawUrl, RequestAdapter $requestAdapter) {
        parent::__construct($requestAdapter, [], '{+baseurl}/api/v1/support/tickets');
        if (is_array($pathParametersOrRawUrl)) {
            $this->pathParameters = $pathParametersOrRawUrl;
        } else {
            $this->pathParameters = ['request-raw-url' => $pathParametersOrRawUrl];
        }
    }

    /**
     * Open a technical support ticket
     * @param SupportTicketRequest $body The request body
     * @param TicketsRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return Promise<ApiEnvelope|null>
     * @throws Exception
    */
    public function post(SupportTicketRequest $body, ?TicketsRequestBuilderPostRequestConfiguration $requestConfiguration = null): Promise {
        $requestInfo = $this->toPostRequestInformation($body, $requestConfiguration);
        return $this->requestAdapter->sendAsync($requestInfo, [ApiEnvelope::class, 'createFromDiscriminatorValue'], null);
    }

    /**
     * Open a technical support ticket
     * @param SupportTicketRequest $body The request body
     * @param TicketsRequestBuilderPostRequestConfiguration|null $requestConfiguration Configuration for the request such as headers, query parameters, and middleware options.
     * @return RequestInformation
    */
    public function toPostRequestInformation(SupportTicketRequest $body, ?TicketsRequestBuilderPostRequestConfiguration $requestConfiguration = null): RequestInformation {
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
     * @return TicketsRequestBuilder
    */
    public function withUrl(string $rawUrl): TicketsRequestBuilder {
        return new TicketsRequestBuilder($rawUrl, $this->requestAdapter);
    }

}
