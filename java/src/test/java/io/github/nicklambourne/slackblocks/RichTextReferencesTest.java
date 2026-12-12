package io.github.nicklambourne.slackblocks;

import static org.junit.jupiter.api.Assertions.*;

import io.github.nicklambourne.slackblocks.block.FileBlock;
import io.github.nicklambourne.slackblocks.block.RichTextBlock;
import io.github.nicklambourne.slackblocks.block.TableBlock;
import io.github.nicklambourne.slackblocks.internal.Validator;
import io.github.nicklambourne.slackblocks.object.*;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class RichTextReferencesTest {
  private static TableBlock fileTable(int count) {
    var file =
        RichTextFile.builder()
            .fileId("F12345678")
            .text("😀".repeat(count))
            .url("https://example.com")
            .build();
    var cell =
        RichTextBlock.builder().elements(RichTextSection.builder().elements(file).build()).build();
    return TableBlock.builder().rows(List.of(cell)).build();
  }

  @Test
  void countsDisplayedFileTextOnly() {
    assertDoesNotThrow(() -> fileTable(10000));
    assertThrows(ValidationException.class, () -> fileTable(10001));
  }

  @Test
  void fileContextAndUnsupportedStyles() {
    assertEquals("legacy", FileBlock.builder().externalId("legacy").build().getExternalId());
    var file = RichTextFile.builder().fileId("F12345678").isSkillInvocation(false).build();
    assertEquals(false, file.toMap().get("is_skill_invocation"));
    assertThrows(
        ValidationException.class,
        () ->
            Validator.validate(
                "RichTextSection",
                Map.of(
                    "type",
                    "rich_text_section",
                    "elements",
                    List.of(Map.of("type", "file", "external_id", "legacy", "source", "remote")))));
    assertThrows(
        ValidationException.class,
        () -> Validator.validate("FileBlock", Map.of("type", "file", "file_id", "F12345678")));
    var style = RichTextStyle.builder().code(false).build();
    assertThrows(
        ValidationException.class,
        () -> RichTextColor.builder().value("#abc").style(style).build());
    assertThrows(
        ValidationException.class,
        () -> RichTextFile.builder().fileId("F12345678").style(style).build());
    assertThrows(
        ValidationException.class,
        () ->
            RichTextCanvasMessageUnfurl.builder()
                .rootMessageTs("1.000000000000000001")
                .rootMessageChannel("C12345678")
                .style(style)
                .build());
  }
}
