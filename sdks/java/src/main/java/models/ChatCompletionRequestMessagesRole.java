package com.everyinfra.sdk.models;

import com.microsoft.kiota.serialization.ValuedEnum;
import java.util.Objects;

@jakarta.annotation.Generated("com.microsoft.kiota")
public enum ChatCompletionRequestMessagesRole implements ValuedEnum {
    System("system"),
    User("user"),
    Assistant("assistant");
    public final String value;
    ChatCompletionRequestMessagesRole(final String value) {
        this.value = value;
    }
    @jakarta.annotation.Nonnull
    public String getValue() { return this.value; }
    @jakarta.annotation.Nullable
    public static ChatCompletionRequestMessagesRole forValue(@jakarta.annotation.Nonnull final String searchValue) {
        Objects.requireNonNull(searchValue);
        switch(searchValue) {
            case "system": return System;
            case "user": return User;
            case "assistant": return Assistant;
            default: return null;
        }
    }
}
