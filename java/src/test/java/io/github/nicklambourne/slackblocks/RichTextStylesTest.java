package io.github.nicklambourne.slackblocks;

import static org.junit.jupiter.api.Assertions.*;

import io.github.nicklambourne.slackblocks.object.*;
import java.util.Map;
import org.junit.jupiter.api.Test;

class RichTextStylesTest {
  @Test
  void preformattedRejectsStyledEmojiOnly() {
    var plain = RichTextEmoji.builder().name("wave").build();
    assertDoesNotThrow(() -> RichTextCodeBlock.builder().elements(plain).build());
    var styled =
        RichTextEmoji.builder()
            .name("wave")
            .style(RichTextStyle.builder().underline(false).build())
            .build();
    assertThrows(
        ValidationException.class, () -> RichTextCodeBlock.builder().elements(styled).build());
  }

  @Test
  void typedStyleAndIndividualSettersPreserveFalse() {
    RichTextStyle style = RichTextStyle.builder().underline(true).unlink(false).build();
    RichTextEmoji value = RichTextEmoji.builder().name("wave").skinTone(2).style(style).build();
    assertEquals(
        Map.of("underline", true, "unlink", false), value.getStyle().orElseThrow().toMap());
    assertEquals(
        value,
        RichTextEmoji.builder().name("wave").skinTone(2).underline(true).unlink(false).build());
    assertFalse(RichTextEmoji.builder().name("wave").build().getStyle().isPresent());
    assertThrows(
        ValidationException.class,
        () ->
            RichTextEmoji.builder()
                .name("wave")
                .style(RichTextStyle.builder().code(false).build())
                .build());
  }

  @org.junit.jupiter.api.Test
  void explicitFalseLinkUnderlineIsPreserved() {
    var link =
        io.github.nicklambourne.slackblocks.object.RichTextLink.builder()
            .url("https://example.com")
            .style(RichTextStyle.builder().underline(false).build())
            .build();
    org.junit.jupiter.api.Assertions.assertEquals(
        Map.of("underline", false), link.getStyle().orElseThrow().toMap());
  }
}
