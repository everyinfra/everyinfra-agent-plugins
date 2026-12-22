<?php

namespace EveryInfra\Sdk\Models;

use Microsoft\Kiota\Abstractions\Enum;

class ChatCompletionRequest_messages_role extends Enum {
    public const SYSTEM = "system";
    public const USER = "user";
    public const ASSISTANT = "assistant";
}
