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
}
