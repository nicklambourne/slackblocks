package io.github.nicklambourne.slackblocks;

import static org.junit.jupiter.api.Assertions.*;

import io.github.nicklambourne.slackblocks.block.*;
import org.junit.jupiter.api.Test;

class AuthProviderTest {
  @Test
  void preservesFalseAndDistinctFallbackRoles() {
    var provider =
        AuthProviderBlock.builder()
            .value("github")
            .name("GitHub")
            .isConnected(false)
            .fallback(DividerBlock.create())
            .build();
    assertFalse(provider.getConnected());
    assertEquals(1, provider.getFallback().size());
    assertTrue(AuthProviderFallback.class.isAssignableFrom(TableBlock.class));
    assertFalse(AuthProviderFallback.class.isAssignableFrom(RichTextBlock.class));
    assertFalse(AuthProviderFallback.class.isAssignableFrom(AuthProviderBlock.class));
    assertFalse(LayoutChild.class.isAssignableFrom(AuthProviderBlock.class));
  }

  @Test
  void nativeProviderSurvivesOfficialSdkHomeViewSerialization() {
    var provider =
        AuthProviderBlock.builder()
            .value("github")
            .name("GitHub")
            .isConnected(false)
            .authUrl("https://example.com/connect")
            .fallback(SectionBlock.builder().text("Connect GitHub").build())
            .build();
    com.slack.api.model.block.LayoutBlock sdkBlock = provider;
    var view =
        com.slack.api.model.view.View.builder()
            .type("home")
            .blocks(java.util.List.of(sdkBlock))
            .build();
    var json =
        com.google.gson.JsonParser.parseString(
            com.slack.api.util.json.GsonFactory.createSnakeCase().toJson(view));
    assertEquals(
        com.google.gson.JsonParser.parseString(provider.toJson()),
        json.getAsJsonObject().getAsJsonArray("blocks").get(0));
  }
}
