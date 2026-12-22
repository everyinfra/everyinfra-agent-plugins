<?php

namespace EveryInfra\Sdk\Models;

use Microsoft\Kiota\Abstractions\Enum;

class SearchRequest_tool extends Enum {
    public const WEB = "web";
    public const NEWS = "news";
    public const FORUM = "forum";
    public const SCHOLAR = "scholar";
    public const SHOPPING = "shopping";
    public const SEMANTIC = "semantic";
    public const SIMILAR = "similar";
    public const DEEP = "deep";
    public const ANSWER = "answer";
    public const CROSSCHECK = "crosscheck";
    public const SUGGEST = "suggest";
    public const MEDIA = "media";
    public const LENS = "lens";
    public const PLACES = "places";
    public const READ = "read";
    public const MAP = "map";
    public const CRAWL = "crawl";
}
