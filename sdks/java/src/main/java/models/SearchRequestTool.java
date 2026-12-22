package com.everyinfra.sdk.models;

import com.microsoft.kiota.serialization.ValuedEnum;
import java.util.Objects;

/**
 * Search, extraction, or crawl tool ID.
 */
@jakarta.annotation.Generated("com.microsoft.kiota")
public enum SearchRequestTool implements ValuedEnum {
    Web("web"),
    News("news"),
    Forum("forum"),
    Scholar("scholar"),
    Shopping("shopping"),
    Semantic("semantic"),
    Similar("similar"),
    Deep("deep"),
    Answer("answer"),
    Crosscheck("crosscheck"),
    Suggest("suggest"),
    Media("media"),
    Lens("lens"),
    Places("places"),
    Read("read"),
    Map("map"),
    Crawl("crawl");
    public final String value;
    SearchRequestTool(final String value) {
        this.value = value;
    }
    @jakarta.annotation.Nonnull
    public String getValue() { return this.value; }
    @jakarta.annotation.Nullable
    public static SearchRequestTool forValue(@jakarta.annotation.Nonnull final String searchValue) {
        Objects.requireNonNull(searchValue);
        switch(searchValue) {
            case "web": return Web;
            case "news": return News;
            case "forum": return Forum;
            case "scholar": return Scholar;
            case "shopping": return Shopping;
            case "semantic": return Semantic;
            case "similar": return Similar;
            case "deep": return Deep;
            case "answer": return Answer;
            case "crosscheck": return Crosscheck;
            case "suggest": return Suggest;
            case "media": return Media;
            case "lens": return Lens;
            case "places": return Places;
            case "read": return Read;
            case "map": return Map;
            case "crawl": return Crawl;
            default: return null;
        }
    }
}
