package io.github.nicklambourne.slackblocks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import io.github.nicklambourne.slackblocks.internal.SlackLimits;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntFunction;
import java.util.stream.Stream;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

final class InvalidConformanceTest {
  private record InvalidValue(String name, Map<String, Object> value) {}

  private static final Gson GSON = new Gson();

  /** Java types for the language-neutral builder names used by the cases below. */
  private static final Map<String, String> JAVA_TYPES =
      Map.ofEntries(
          Map.entry("Button", "ButtonElement"),
          Map.entry("Checkboxes", "CheckboxesElement"),
          Map.entry("FeedbackButtons", "FeedbackButtonsElement"),
          Map.entry("FileInput", "FileInputElement"),
          Map.entry("HomeTab", "HomeTabView"),
          Map.entry("IconButton", "IconButtonElement"),
          Map.entry("Message", "MessagePayload"),
          Map.entry("Modal", "ModalView"),
          Map.entry("NumberInput", "NumberInputElement"),
          Map.entry("Overflow", "OverflowElement"),
          Map.entry("PlainTextInput", "PlainTextInputElement"),
          Map.entry("RadioButtons", "RadioButtonsElement"),
          Map.entry("StaticSelect", "StaticSelectElement"),
          Map.entry("URLSource", "UrlSource"));

  @TestFactory
  Stream<DynamicTest> everySharedInvalidCaseIsRejectedByTheFluentBuilders() throws Exception {
    Path manifestPath = Path.of("..", "spec", "fixtures", "invalid", "manifest.json");
    JsonObject manifest = JsonParser.parseString(Files.readString(manifestPath)).getAsJsonObject();
    assertEquals(Slackblocks.SPEC_VERSION, manifest.get("spec_version").getAsString());
    FluentDriver driver = new FluentDriver();
    return manifest.getAsJsonArray("cases").asList().stream()
        .map(JsonElement::getAsJsonObject)
        .map(
            entry ->
                DynamicTest.dynamicTest(
                    entry.get("id").getAsString(),
                    () -> {
                      InvalidValue invalid = invalidValue(entry.get("id").getAsString());
                      Class<?> type =
                          driver.type(JAVA_TYPES.getOrDefault(invalid.name(), invalid.name()));
                      ValidationException error =
                          assertThrows(
                              ValidationException.class,
                              () ->
                                  driver.build(
                                      GSON.toJsonTree(invalid.value()), type, invalid.name()));
                      assertEquals(
                          entry.get("category").getAsString(), error.getCategory().wireValue());
                      assertFalse(error.getPath().isBlank(), "validation errors must carry a path");
                    }));
  }

  private static InvalidValue invalidValue(String id) {
    return switch (id) {
      case "rich-text-color-value-empty" ->
          invalid("RichTextColor", map("type", "color", "value", ""));
      case "rich-text-color-preformatted" ->
          invalid(
              "RichTextCodeBlock",
              map(
                  "type",
                  "rich_text_preformatted",
                  "elements",
                  List.of(map("type", "color", "value", "#aBc"))));
      case "rich-text-file-file-id-empty" ->
          invalid("RichTextFile", map("type", "file", "file_id", ""));
      case "rich-text-file-preformatted" ->
          invalid(
              "RichTextCodeBlock",
              map(
                  "type",
                  "rich_text_preformatted",
                  "elements",
                  List.of(map("type", "file", "file_id", "F12345678"))));
      case "rich-text-canvas-message-unfurl-root-message-ts-empty" ->
          invalid(
              "RichTextCanvasMessageUnfurl",
              map(
                  "type",
                  "canvas_message_unfurl",
                  "root_message_ts",
                  "",
                  "root_message_channel",
                  "C12345678"));
      case "rich-text-canvas-message-unfurl-root-message-channel-empty" ->
          invalid(
              "RichTextCanvasMessageUnfurl",
              map(
                  "type",
                  "canvas_message_unfurl",
                  "root_message_ts",
                  "1797026400.123456",
                  "root_message_channel",
                  ""));
      case "rich-text-canvas-message-unfurl-preformatted" ->
          invalid(
              "RichTextCodeBlock",
              map(
                  "type",
                  "rich_text_preformatted",
                  "elements",
                  List.of(
                      map(
                          "type",
                          "canvas_message_unfurl",
                          "root_message_ts",
                          "1797026400.123456",
                          "root_message_channel",
                          "C12345678"))));
      case "rich-text-file-text-empty" ->
          invalid("RichTextFile", map("type", "file", "file_id", "F12345678", "text", ""));
      case "rich-text-citation-file-id-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map("citation_type", "file", "file_id", "", "descriptor", "Brief")));
      case "rich-text-citation-descriptor-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map("citation_type", "file", "file_id", "F12345678", "descriptor", "")));
      case "rich-text-citation-app-name-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map(
                      "citation_type",
                      "external",
                      "app_name",
                      "",
                      "app_icon_url",
                      "https://example.com/icon.png")));
      case "rich-text-citation-app-icon-url-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map("citation_type", "external", "app_name", "Docs", "app_icon_url", "")));
      case "rich-text-citation-display-name-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map(
                      "citation_type",
                      "web",
                      "display_name",
                      "",
                      "title",
                      "Guide",
                      "snippet",
                      "Read the guide")));
      case "rich-text-citation-title-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map(
                      "citation_type",
                      "web",
                      "display_name",
                      "Slack",
                      "title",
                      "",
                      "snippet",
                      "Read the guide")));
      case "rich-text-citation-snippet-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map(
                      "citation_type",
                      "web",
                      "display_name",
                      "Slack",
                      "title",
                      "Guide",
                      "snippet",
                      "")));
      case "rich-text-citation-url-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "",
                  "text",
                  "Developer documentation",
                  "details",
                  map(
                      "citation_type",
                      "web",
                      "display_name",
                      "Slack",
                      "title",
                      "Guide",
                      "snippet",
                      "Read the guide")));
      case "rich-text-citation-text-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "",
                  "details",
                  map(
                      "citation_type",
                      "web",
                      "display_name",
                      "Slack",
                      "title",
                      "Guide",
                      "snippet",
                      "Read the guide")));
      case "rich-text-citation-channel-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map(
                      "citation_type",
                      "message",
                      "channel",
                      "",
                      "message_ts",
                      "1701000042.010000")));
      case "rich-text-citation-message-ts-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map("citation_type", "message", "channel", "C12345678", "message_ts", "")));
      case "rich-text-citation-memory-id-empty" ->
          invalid(
              "RichTextCitation",
              map(
                  "type",
                  "citation",
                  "url",
                  "https://docs.slack.dev/",
                  "text",
                  "Developer documentation",
                  "details",
                  map("citation_type", "memory", "memory_id", "")));
      case "rich-text-file-url-empty" ->
          invalid("RichTextFile", map("type", "file", "file_id", "F12345678", "url", ""));

      case "rich-text-date-format-empty" ->
          invalid("RichTextDate", map("type", "date", "timestamp", 0, "format", ""));
      case "rich-text-date-timezone-empty" ->
          invalid(
              "RichTextDate",
              map("type", "date", "timestamp", 0, "format", "{date_short}", "timezone", ""));
      case "rich-text-date-url-empty" ->
          invalid(
              "RichTextDate",
              map("type", "date", "timestamp", 0, "format", "{date_short}", "url", ""));
      case "rich-text-date-fallback-empty" ->
          invalid(
              "RichTextDate",
              map("type", "date", "timestamp", 0, "format", "{date_short}", "fallback", ""));
      case "rich-text-date-preformatted" ->
          invalid(
              "RichTextCodeBlock",
              map(
                  "type",
                  "rich_text_preformatted",
                  "elements",
                  List.of(map("type", "date", "timestamp", 0, "format", "{date_short}"))));

      case "auth-provider-value-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false));
      case "auth-provider-value-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  repeated("😀", 151),
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false));
      case "auth-provider-name-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", ""),
                  "is_connected",
                  false));
      case "auth-provider-name-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", repeated("😀", 76)),
                  "is_connected",
                  false));
      case "auth-provider-description-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "description",
                  map("type", "plain_text", "text", "")));
      case "auth-provider-description-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "description",
                  map("type", "plain_text", "text", repeated("😀", 151))));
      case "auth-provider-connected-identity-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "connected_identity",
                  map("type", "plain_text", "text", "")));
      case "auth-provider-connected-identity-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "connected_identity",
                  map("type", "plain_text", "text", repeated("😀", 76))));
      case "auth-provider-connected-context-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "connected_context",
                  map("type", "plain_text", "text", "")));
      case "auth-provider-connected-context-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "connected_context",
                  map("type", "plain_text", "text", repeated("😀", 76))));
      case "auth-provider-icon-url-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "icon_url",
                  ""));
      case "auth-provider-icon-url-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "icon_url",
                  "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"));
      case "auth-provider-icon-url-http" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "icon_url",
                  "http://example.com/connect"));
      case "auth-provider-icon-url-userinfo" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "icon_url",
                  "https://user@example.com"));
      case "auth-provider-icon-url-control" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "icon_url",
                  "https://example.com/\n"));
      case "auth-provider-icon-url-no-host" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "icon_url",
                  "https:///connect"));
      case "auth-provider-auth-url-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "auth_url",
                  ""));
      case "auth-provider-auth-url-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "auth_url",
                  "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"));
      case "auth-provider-auth-url-http" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "auth_url",
                  "http://example.com/connect"));
      case "auth-provider-auth-url-userinfo" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "auth_url",
                  "https://user@example.com"));
      case "auth-provider-auth-url-control" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "auth_url",
                  "https://example.com/\n"));
      case "auth-provider-auth-url-no-host" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "auth_url",
                  "https:///connect"));
      case "auth-provider-disconnect-url-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "disconnect_url",
                  ""));
      case "auth-provider-disconnect-url-too-long" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "disconnect_url",
                  "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"));
      case "auth-provider-disconnect-url-http" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "disconnect_url",
                  "http://example.com/connect"));
      case "auth-provider-disconnect-url-userinfo" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "disconnect_url",
                  "https://user@example.com"));
      case "auth-provider-disconnect-url-control" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "disconnect_url",
                  "https://example.com/\n"));
      case "auth-provider-disconnect-url-no-host" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "disconnect_url",
                  "https:///connect"));
      case "auth-provider-icon-loopback" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "icon_url",
                  "http://localhost/icon"));
      case "auth-provider-localhost-prefix" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "auth_url",
                  "http://localhost.evil.example/"));
      case "auth-provider-fallback-empty" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "fallback",
                  List.of()));
      case "auth-provider-reserved-connect" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "accessory",
                  map(
                      "type",
                      "overflow",
                      "action_id",
                      "auth_provider_connect",
                      "options",
                      List.of(
                          map(
                              "text",
                              map("type", "plain_text", "text", "Account"),
                              "value",
                              "account"),
                          map(
                              "text",
                              map("type", "plain_text", "text", "Settings"),
                              "value",
                              "settings")))));
      case "auth-provider-reserved-disconnect" ->
          invalid(
              "AuthProviderBlock",
              map(
                  "type",
                  "auth_provider",
                  "value",
                  "github",
                  "name",
                  map("type", "plain_text", "text", "GitHub"),
                  "is_connected",
                  false,
                  "accessory",
                  map(
                      "type",
                      "overflow",
                      "action_id",
                      "auth_provider_disconnect",
                      "options",
                      List.of(
                          map(
                              "text",
                              map("type", "plain_text", "text", "Account"),
                              "value",
                              "account"),
                          map(
                              "text",
                              map("type", "plain_text", "text", "Settings"),
                              "value",
                              "settings")))));
      case "auth-provider-message-surface" ->
          invalid(
              "MessagePayload",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  List.of(
                      map(
                          "type",
                          "auth_provider",
                          "value",
                          "github",
                          "name",
                          map("type", "plain_text", "text", "GitHub"),
                          "is_connected",
                          false))));

      case "channel-tab-id-empty" ->
          invalid(
              "RichTextChannel", map("type", "channel", "channel_id", "C0261C65XNY", "tab_id", ""));
      case "home-invalid-block-surface" ->
          invalid(
              "HomeTabView",
              map(
                  "type",
                  "home",
                  "blocks",
                  List.of(map("type", "file", "external_id", "synthetic", "source", "remote"))));
      case "modal-invalid-block-surface" ->
          invalid(
              "ModalView",
              map(
                  "type",
                  "modal",
                  "title",
                  map("type", "plain_text", "text", "Surface updates"),
                  "blocks",
                  List.of(map("type", "file", "external_id", "synthetic", "source", "remote"))));
      case "layout-home-file" ->
          invalid(
              "HomeTabView",
              map(
                  "type",
                  "home",
                  "blocks",
                  List.of(
                      map(
                          "type",
                          "layout",
                          "label",
                          "Layout",
                          "rows",
                          List.of(
                              map(
                                  "items",
                                  List.of(
                                      map(
                                          "block",
                                          map(
                                              "type",
                                              "file",
                                              "external_id",
                                              "synthetic",
                                              "source",
                                              "remote"))))),
                          "block_id",
                          "layout"))));
      case "home-markdown-total-too-long" ->
          invalid(
              "HomeTabView",
              map(
                  "type",
                  "home",
                  "blocks",
                  List.of(
                      map("type", "markdown", "text", repeated("😀", 6000), "block_id", "first"),
                      map(
                          "type",
                          "markdown",
                          "text",
                          repeated("😀", 6001),
                          "block_id",
                          "second"))));
      case "modal-markdown-total-too-long" ->
          invalid(
              "ModalView",
              map(
                  "type",
                  "modal",
                  "title",
                  map("type", "plain_text", "text", "Surface updates"),
                  "blocks",
                  List.of(
                      map("type", "markdown", "text", repeated("😀", 6000), "block_id", "first"),
                      map(
                          "type",
                          "markdown",
                          "text",
                          repeated("😀", 6001),
                          "block_id",
                          "second"))));

      case "layout-chart-three-items" ->
          invalid(
              "LayoutRow",
              map(
                  "items",
                  List.of(
                      map("block", map("type", "divider")),
                      map(
                          "block",
                          map(
                              "type",
                              "data_visualization",
                              "title",
                              "Chart",
                              "chart",
                              map(
                                  "type",
                                  "pie",
                                  "segments",
                                  List.of(map("label", "One", "value", 1))))),
                      map("block", map("type", "divider")))));
      case "layout-nested-table-total" ->
          invalid(
              "MessagePayload",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  List.of(
                      map(
                          "type",
                          "container",
                          "title",
                          map("type", "plain_text", "text", "Group"),
                          "child_blocks",
                          List.of(
                              map(
                                  "type",
                                  "layout",
                                  "label",
                                  "Layout",
                                  "rows",
                                  List.of(
                                      map(
                                          "items",
                                          List.of(
                                              map(
                                                  "block",
                                                  map(
                                                      "type",
                                                      "data_table",
                                                      "rows",
                                                      List.of(
                                                          List.of(
                                                              map("type", "raw_text", "text", "H")),
                                                          List.of(
                                                              map(
                                                                  "type",
                                                                  "raw_text",
                                                                  "text",
                                                                  repeated("x", 10000)))),
                                                      "caption",
                                                      "Data")))))),
                              map(
                                  "type",
                                  "layout",
                                  "label",
                                  "Layout",
                                  "rows",
                                  List.of(
                                      map(
                                          "items",
                                          List.of(
                                              map(
                                                  "block",
                                                  map(
                                                      "type",
                                                      "data_table",
                                                      "rows",
                                                      List.of(
                                                          List.of(
                                                              map("type", "raw_text", "text", "H")),
                                                          List.of(
                                                              map(
                                                                  "type",
                                                                  "raw_text",
                                                                  "text",
                                                                  repeated("x", 10000)))),
                                                      "caption",
                                                      "Data")))))))))));

      case "layout-message-budget" ->
          invalid(
              "MessagePayload",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  copies(
                      51,
                      index ->
                          map(
                              "type",
                              "layout",
                              "label",
                              "Layout",
                              "rows",
                              List.of(
                                  map("items", List.of(map("block", map("type", "divider")))))))));
      case "layout-view-budget" ->
          invalid(
              "HomeTabView",
              map(
                  "type",
                  "home",
                  "blocks",
                  copies(
                      101,
                      index ->
                          map(
                              "type",
                              "layout",
                              "label",
                              "Layout",
                              "rows",
                              List.of(
                                  map("items", List.of(map("block", map("type", "divider")))))))));
      case "layout-label-empty" ->
          invalid(
              "LayoutBlock",
              map(
                  "type",
                  "layout",
                  "label",
                  "",
                  "rows",
                  List.of(map("items", List.of(map("block", map("type", "divider")))))));
      case "layout-label-too-long" ->
          invalid(
              "LayoutBlock",
              map(
                  "type",
                  "layout",
                  "label",
                  repeated("😀", 151),
                  "rows",
                  List.of(map("items", List.of(map("block", map("type", "divider")))))));
      case "layout-rows-empty" ->
          invalid("LayoutBlock", map("type", "layout", "label", "Layout", "rows", List.of()));
      case "layout-too-many-rows" ->
          invalid(
              "LayoutBlock",
              map(
                  "type",
                  "layout",
                  "label",
                  "Layout",
                  "rows",
                  List.of(
                      map("items", List.of(map("block", map("type", "divider")))),
                      map("items", List.of(map("block", map("type", "divider")))),
                      map("items", List.of(map("block", map("type", "divider")))),
                      map("items", List.of(map("block", map("type", "divider")))),
                      map("items", List.of(map("block", map("type", "divider")))),
                      map("items", List.of(map("block", map("type", "divider")))))));
      case "layout-items-empty" -> invalid("LayoutRow", map("items", List.of()));
      case "layout-too-many-items" ->
          invalid(
              "LayoutRow",
              map(
                  "items",
                  List.of(
                      map("block", map("type", "divider")),
                      map("block", map("type", "divider")),
                      map("block", map("type", "divider")),
                      map("block", map("type", "divider")))));
      case "layout-markdown-child" ->
          invalid("LayoutItem", map("block", map("type", "markdown", "text", "No")));
      case "layout-direct-child" ->
          invalid(
              "LayoutItem",
              map(
                  "block",
                  map(
                      "type",
                      "layout",
                      "label",
                      "Layout",
                      "rows",
                      List.of(map("items", List.of(map("block", map("type", "divider"))))))));
      case "layout-fallback-actions" ->
          invalid(
              "LayoutBlock",
              map(
                  "type",
                  "layout",
                  "label",
                  "Layout",
                  "rows",
                  List.of(map("items", List.of(map("block", map("type", "divider"))))),
                  "fallback",
                  List.of(
                      map(
                          "type",
                          "actions",
                          "elements",
                          List.of(
                              map(
                                  "type",
                                  "button",
                                  "text",
                                  map("type", "plain_text", "text", "Go")))))));
      case "layout-wide-siblings" ->
          invalid(
              "LayoutRow",
              map(
                  "items",
                  List.of(
                      map(
                          "block",
                          map(
                              "type",
                              "carousel",
                              "elements",
                              List.of(
                                  map(
                                      "type",
                                      "card",
                                      "title",
                                      map("type", "plain_text", "text", "Card"))))),
                      map(
                          "block",
                          map(
                              "type",
                              "data_visualization",
                              "title",
                              "Chart",
                              "chart",
                              map(
                                  "type",
                                  "pie",
                                  "segments",
                                  List.of(map("label", "One", "value", 1))))))));
      case "layout-chart-half" ->
          invalid(
              "LayoutRow",
              map(
                  "items",
                  List.of(
                      map(
                          "block",
                          map(
                              "type",
                              "data_visualization",
                              "title",
                              "Chart",
                              "chart",
                              map(
                                  "type",
                                  "pie",
                                  "segments",
                                  List.of(map("label", "One", "value", 1))))),
                      map("block", map("type", "divider")))));
      case "layout-depth-three" ->
          invalid(
              "LayoutBlock",
              map(
                  "type",
                  "layout",
                  "label",
                  "Layout",
                  "rows",
                  List.of(
                      map(
                          "items",
                          List.of(
                              map(
                                  "block",
                                  map(
                                      "type",
                                      "container",
                                      "title",
                                      plain("Container"),
                                      "child_blocks",
                                      List.of(
                                          map(
                                              "type",
                                              "layout",
                                              "label",
                                              "Layout",
                                              "rows",
                                              List.of(
                                                  map(
                                                      "items",
                                                      List.of(
                                                          map(
                                                              "block",
                                                              map("type", "divider"))))))))))))));
      case "layout-message-alert" ->
          invalid(
              "MessagePayload",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  List.of(
                      map(
                          "type",
                          "layout",
                          "label",
                          "Layout",
                          "rows",
                          List.of(
                              map(
                                  "items",
                                  List.of(
                                      map(
                                          "block",
                                          map(
                                              "type",
                                              "alert",
                                              "text",
                                              map(
                                                  "type",
                                                  "plain_text",
                                                  "text",
                                                  "Modal only"))))))))));
      case "layout-modal-input-submit" ->
          invalid(
              "ModalView",
              map(
                  "type",
                  "modal",
                  "title",
                  map("type", "plain_text", "text", "Input"),
                  "blocks",
                  List.of(
                      map(
                          "type",
                          "layout",
                          "label",
                          "Layout",
                          "rows",
                          List.of(
                              map(
                                  "items",
                                  List.of(
                                      map(
                                          "block",
                                          map(
                                              "type",
                                              "input",
                                              "label",
                                              map("type", "plain_text", "text", "Name"),
                                              "element",
                                              map(
                                                  "type",
                                                  "plain_text_input",
                                                  "action_id",
                                                  "name"))))))))));
      case "layout-three-charts" ->
          invalid(
              "MessagePayload",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  List.of(
                      map(
                          "type",
                          "layout",
                          "label",
                          "Layout",
                          "rows",
                          List.of(
                              map(
                                  "items",
                                  List.of(
                                      map(
                                          "block",
                                          map(
                                              "type",
                                              "data_visualization",
                                              "title",
                                              "Chart",
                                              "chart",
                                              map(
                                                  "type",
                                                  "pie",
                                                  "segments",
                                                  List.of(map("label", "One", "value", 1))))))),
                              map(
                                  "items",
                                  List.of(
                                      map(
                                          "block",
                                          map(
                                              "type",
                                              "data_visualization",
                                              "title",
                                              "Chart",
                                              "chart",
                                              map(
                                                  "type",
                                                  "pie",
                                                  "segments",
                                                  List.of(map("label", "One", "value", 1))))))),
                              map(
                                  "items",
                                  List.of(
                                      map(
                                          "block",
                                          map(
                                              "type",
                                              "data_visualization",
                                              "title",
                                              "Chart",
                                              "chart",
                                              map(
                                                  "type",
                                                  "pie",
                                                  "segments",
                                                  List.of(
                                                      map("label", "One", "value", 1))))))))))));

      case "raw-number-empty-text" ->
          invalid("RawNumber", map("type", "raw_number", "value", 0, "text", ""));
      case "text-empty" -> invalid("PlainText", text("plain_text", ""));
      case "text-too-long" -> invalid("PlainText", text("plain_text", repeated("x", 3001)));
      case "disabled-reason-missing-flag" ->
          typed("Button", "button", "text", plain("Approve"), "disabled_reason", plain("Pending"));
      case "disabled-reason-false" ->
          typed(
              "Button",
              "button",
              "text",
              plain("Approve"),
              "disabled",
              false,
              "disabled_reason",
              plain("Pending"));
      case "disabled-reason-too-long" ->
          typed(
              "Button",
              "button",
              "text",
              plain("Approve"),
              "disabled",
              true,
              "disabled_reason",
              plain(repeated("😀", 151)));
      case "button-agent-prompt-too-long" ->
          typed("Button", "button", "text", plain("A"), "agent_prompt", repeated("😀", 4001));
      case "button-agent-prompt-display-without-prompt" ->
          typed("Button", "button", "text", plain("A"), "agent_prompt_display", "");
      case "button-action-id-too-long" ->
          typed("Button", "button", "text", plain("A"), "action_id", repeated("x", 256));
      case "button-text-too-long" ->
          typed("Button", "button", "text", plain(repeated("x", 76)), "action_id", "a");
      case "button-url-too-long" ->
          typed(
              "Button", "button", "text", plain("A"), "action_id", "a", "url", repeated("x", 3001));
      case "button-value-too-long" ->
          typed(
              "Button",
              "button",
              "text",
              plain("A"),
              "action_id",
              "a",
              "value",
              repeated("x", 2001));
      case "confirmation-title-too-long" -> confirmation(repeated("x", 101), "Text", "Yes", "No");
      case "confirmation-text-too-long" -> confirmation("Title", repeated("x", 301), "Yes", "No");
      case "confirmation-confirm-too-long" ->
          confirmation("Title", "Text", repeated("x", 31), "No");
      case "confirmation-deny-too-long" -> confirmation("Title", "Text", "Yes", repeated("x", 31));
      case "option-text-too-long" -> invalid("Option", option(repeated("x", 76), "a"));
      case "option-value-too-long" -> invalid("Option", option("A", repeated("x", 151)));
      case "option-url-too-long" ->
          invalid("Option", map("text", plain("A"), "value", "a", "url", repeated("🙂", 3001)));
      case "option-description-too-long" ->
          invalid(
              "Option",
              map("text", plain("A"), "value", "a", "description", plain(repeated("x", 76))));
      case "option-group-label-too-long" ->
          optionGroup(repeated("x", 76), List.of(option("A", "a")));
      case "option-group-empty" -> optionGroup("Group", List.of());
      case "option-group-too-many-options" ->
          optionGroup("Group", copies(101, index -> option("A", "a")));
      case "select-placeholder-too-long" ->
          typed(
              "StaticSelect",
              "static_select",
              "action_id",
              "a",
              "options",
              List.of(option("A", "a")),
              "placeholder",
              plain(repeated("x", 151)));
      case "plain-text-input-placeholder-too-long" ->
          typed(
              "PlainTextInput",
              "plain_text_input",
              "action_id",
              "a",
              "placeholder",
              plain(repeated("x", 151)));
      case "email-input-placeholder-too-long" ->
          typed(
              "EmailInputElement",
              "email_text_input",
              "action_id",
              "a",
              "placeholder",
              plain(repeated("x", 151)));
      case "url-input-placeholder-too-long" ->
          typed(
              "UrlInputElement",
              "url_text_input",
              "action_id",
              "a",
              "placeholder",
              plain(repeated("x", 151)));
      case "number-input-placeholder-too-long" ->
          typed(
              "NumberInput",
              "number_input",
              "action_id",
              "a",
              "is_decimal_allowed",
              false,
              "placeholder",
              plain(repeated("x", 151)));
      case "date-picker-placeholder-too-long" ->
          typed(
              "DatePickerElement",
              "datepicker",
              "action_id",
              "a",
              "placeholder",
              plain(repeated("x", 151)));
      case "time-picker-placeholder-too-long" ->
          typed(
              "TimePickerElement",
              "timepicker",
              "action_id",
              "a",
              "placeholder",
              plain(repeated("x", 151)));
      case "rich-text-input-placeholder-too-long" ->
          typed(
              "RichTextInputElement",
              "rich_text_input",
              "action_id",
              "a",
              "placeholder",
              plain(repeated("x", 151)));
      case "select-too-many-options" ->
          typed(
              "StaticSelect",
              "static_select",
              "action_id",
              "a",
              "options",
              copies(101, index -> option("A", "a")));
      case "select-too-many-option-groups" ->
          typed(
              "StaticSelect",
              "static_select",
              "action_id",
              "a",
              "option_groups",
              copies(
                  101,
                  index -> map("label", plain("Group"), "options", List.of(option("A", "a")))));
      case "overflow-empty" ->
          typed("Overflow", "overflow", "action_id", "a", "options", List.of());
      case "overflow-too-many-options" ->
          typed(
              "Overflow",
              "overflow",
              "action_id",
              "a",
              "options",
              copies(6, index -> option("A", "a")));
      case "checkboxes-empty" ->
          typed("Checkboxes", "checkboxes", "action_id", "a", "options", List.of());
      case "checkboxes-too-many-options" ->
          typed(
              "Checkboxes",
              "checkboxes",
              "action_id",
              "a",
              "options",
              copies(11, index -> option("A", "a")));
      case "radio-buttons-empty" ->
          typed("RadioButtons", "radio_buttons", "action_id", "a", "options", List.of());
      case "radio-buttons-too-many-options" ->
          typed(
              "RadioButtons",
              "radio_buttons",
              "action_id",
              "a",
              "options",
              copies(11, index -> option("A", "a")));
      case "table-too-many-rows" ->
          typed("TableBlock", "table", "rows", copies(101, index -> List.of(rawText("A"))));
      case "table-too-many-columns" ->
          typed("TableBlock", "table", "rows", List.of(copies(21, index -> rawText("A"))));
      case "file-input-max-files-too-small" ->
          typed("FileInput", "file_input", "action_id", "a", "max_files", 0);
      case "file-input-max-files-too-large" ->
          typed("FileInput", "file_input", "action_id", "a", "max_files", 11);
      case "dispatch-action-no-triggers" ->
          invalid("DispatchActionConfiguration", map("trigger_actions_on", List.of()));
      case "dispatch-action-missing-triggers" -> invalid("DispatchActionConfiguration", map());
      case "dispatch-action-too-many-triggers" ->
          invalid(
              "DispatchActionConfiguration",
              map(
                  "trigger_actions_on",
                  List.of("on_enter_pressed", "on_character_entered", "on_enter_pressed")));
      case "plain-text-input-max-length-too-large" ->
          typed("PlainTextInput", "plain_text_input", "action_id", "a", "max_length", 3001);
      case "actions-too-many-elements" ->
          typed("ActionsBlock", "actions", "elements", copies(26, index -> button()));
      case "context-too-many-elements" ->
          typed("ContextBlock", "context", "elements", copies(11, index -> mrkdwn("A")));
      case "header-text-too-long" ->
          typed("HeaderBlock", "header", "text", plain(repeated("x", 151)));
      case "image-url-too-long" ->
          typed("ImageBlock", "image", "image_url", repeated("x", 3001), "alt_text", "Alt");
      case "image-alt-text-too-long" ->
          typed(
              "ImageBlock",
              "image",
              "image_url",
              "https://example.com/image.png",
              "alt_text",
              repeated("x", 2001));
      case "input-label-too-long" ->
          typed(
              "InputBlock",
              "input",
              "label",
              plain(repeated("x", 2001)),
              "element",
              inputElement());
      case "input-hint-too-long" ->
          typed(
              "InputBlock",
              "input",
              "label",
              plain("Label"),
              "hint",
              plain(repeated("x", 2001)),
              "element",
              inputElement());
      case "markdown-too-long" -> typed("MarkdownBlock", "markdown", "text", repeated("x", 12001));
      case "section-text-too-long" ->
          typed("SectionBlock", "section", "text", mrkdwn(repeated("x", 3001)));
      case "section-too-many-fields" ->
          typed("SectionBlock", "section", "fields", copies(11, index -> mrkdwn("x")));
      case "section-field-too-long" ->
          typed("SectionBlock", "section", "fields", List.of(mrkdwn(repeated("x", 2001))));
      case "video-alt-text-too-long" ->
          invalidVideo("alt_text", repeated("x", SlackLimits.VIDEO_ALT_TEXT_MAX_LENGTH + 1));
      case "video-title-too-long" -> invalidVideo("title", plain(repeated("x", 201)));
      case "video-author-name-too-long" -> invalidVideo("author_name", repeated("x", 51));
      case "video-description-too-long" -> invalidVideo("description", plain(repeated("x", 201)));
      case "video-provider-name-too-long" -> invalidVideo("provider_name", repeated("x", 51));
      case "message-channel-empty" -> invalid("Message", map("channel", ""));
      case "message-too-many-blocks" ->
          invalid("Message", map("channel", "C123", "blocks", copies(51, index -> divider())));
      case "message-too-many-attachments" ->
          invalid(
              "Message",
              map(
                  "channel",
                  "C123",
                  "attachments",
                  copies(101, index -> map("blocks", List.of(divider())))));
      case "message-invalid-block-surface" ->
          invalid(
              "Message",
              map("channel", "C123", "blocks", List.of(obj("alert", "text", plain("Modal only")))));
      case "modal-input-requires-submit" ->
          typed(
              "Modal", "modal", "title", plain("Missing submit"), "blocks", List.of(inputBlock()));
      case "view-too-many-blocks" ->
          typed("HomeTab", "home", "blocks", copies(101, index -> divider()));
      case "view-private-metadata-too-long" ->
          typed(
              "HomeTab",
              "home",
              "blocks",
              List.of(divider()),
              "private_metadata",
              repeated("x", 3001));
      case "view-callback-id-too-long" ->
          typed("HomeTab", "home", "blocks", List.of(divider()), "callback_id", repeated("x", 256));
      case "view-title-too-long" ->
          typed("Modal", "modal", "title", plain(repeated("x", 25)), "blocks", List.of(divider()));
      case "view-close-too-long" ->
          typed(
              "Modal",
              "modal",
              "title",
              plain("Title"),
              "close",
              plain(repeated("x", 25)),
              "blocks",
              List.of(divider()));
      case "view-submit-too-long" ->
          typed(
              "Modal",
              "modal",
              "title",
              plain("Title"),
              "submit",
              plain(repeated("x", 25)),
              "blocks",
              List.of(divider()));
      case "section-missing-content" -> typed("SectionBlock", "section");
      case "section-empty-fields" -> typed("SectionBlock", "section", "fields", List.of());
      case "static-select-options-and-groups" ->
          typed(
              "StaticSelect",
              "static_select",
              "action_id",
              "a",
              "options",
              List.of(option("A", "a")),
              "option_groups",
              List.of(map("label", plain("A"), "options", List.of(option("B", "b")))));
      case "image-url-and-slack-file" ->
          typed(
              "ImageElement",
              "image",
              "alt_text",
              "image",
              "image_url",
              "https://example.com/image.png",
              "slack_file",
              map("id", "F0123ABC456"));
      case "number-bound-inverted-large-integer" ->
          invalid(
              "NumberInputElement",
              map(
                  "type",
                  "number_input",
                  "is_decimal_allowed",
                  true,
                  "min_value",
                  "9007199254740993",
                  "max_value",
                  "9007199254740992"));
      case "number-bound-inverted-long-fraction" ->
          invalid(
              "NumberInputElement",
              map(
                  "type",
                  "number_input",
                  "is_decimal_allowed",
                  true,
                  "min_value",
                  "0.10000000000000001",
                  "max_value",
                  "0.1"));
      case "number-bound-hex" ->
          invalid(
              "NumberInputElement",
              map("type", "number_input", "is_decimal_allowed", true, "min_value", "0x10"));
      case "number-bound-underscore" ->
          invalid(
              "NumberInputElement",
              map("type", "number_input", "is_decimal_allowed", true, "min_value", "1_000"));
      case "number-bound-leading-space" ->
          invalid(
              "NumberInputElement",
              map("type", "number_input", "is_decimal_allowed", true, "min_value", " 1"));
      case "number-bound-trailing-space" ->
          invalid(
              "NumberInputElement",
              map("type", "number_input", "is_decimal_allowed", true, "min_value", "1 "));
      case "number-bound-nan" ->
          invalid(
              "NumberInputElement",
              map("type", "number_input", "is_decimal_allowed", true, "min_value", "NaN"));
      case "number-bound-infinity" ->
          invalid(
              "NumberInputElement",
              map("type", "number_input", "is_decimal_allowed", true, "min_value", "Infinity"));
      case "external-multi-focus-false" ->
          invalid(
              "ExternalMultiSelectElement",
              map("type", "multi_external_select", "focus_on_load", false));
      case "external-multi-focus-true" ->
          invalid(
              "ExternalMultiSelectElement",
              map("type", "multi_external_select", "focus_on_load", true));
      case "external-query-negative" ->
          typed("ExternalSelectElement", "external_select", "min_query_length", -1);
      case "external-multi-query-negative" ->
          typed("ExternalMultiSelectElement", "multi_external_select", "min_query_length", -1);
      case "date-picker-invalid-format" ->
          typed("DatePickerElement", "datepicker", "initial_date", "February 29, 2028");
      case "time-picker-invalid-format" ->
          typed("TimePickerElement", "timepicker", "initial_time", "9:00");
      case "time-picker-invalid-range" ->
          typed("TimePickerElement", "timepicker", "initial_time", "25:99");
      case "static-select-empty-options" ->
          typed("StaticSelectElement", "static_select", "options", List.of());
      case "static-multi-select-empty-options" ->
          typed("StaticMultiSelectElement", "multi_static_select", "options", List.of());
      case "static-select-empty-groups" ->
          typed("StaticSelectElement", "static_select", "option_groups", List.of());
      case "static-multi-select-empty-groups" ->
          typed("StaticMultiSelectElement", "multi_static_select", "option_groups", List.of());
      case "plain-text-input-inverted-range" ->
          typed("PlainTextInput", "plain_text_input", "min_length", 20, "max_length", 10);
      case "number-input-inverted-range" ->
          typed(
              "NumberInput",
              "number_input",
              "action_id",
              "a",
              "is_decimal_allowed",
              true,
              "min_value",
              2,
              "max_value",
              1);
      case "context-invalid-element" ->
          typed("ContextBlock", "context", "elements", List.of(divider()));
      case "input-invalid-element" ->
          typed("InputBlock", "input", "label", plain("Label"), "element", button());
      case "block-id-too-long" -> typed("DividerBlock", "divider", "block_id", repeated("x", 256));
      case "button-accessibility-label-too-long" ->
          typed(
              "Button",
              "button",
              "text",
              plain("A"),
              "action_id",
              "a",
              "accessibility_label",
              repeated("x", 76));
      case "workflow-button-text-too-long" ->
          typed(
              "WorkflowButtonElement",
              "workflow_button",
              "text",
              plain(repeated("x", 76)),
              "workflow",
              workflow(),
              "action_id",
              "a");
      case "workflow-button-accessibility-label-too-long" ->
          typed(
              "WorkflowButtonElement",
              "workflow_button",
              "text",
              plain("Run"),
              "workflow",
              workflow(),
              "action_id",
              "a",
              "accessibility_label",
              repeated("x", 76));
      case "alert-text-too-long" -> typed("AlertBlock", "alert", "text", plain(repeated("x", 201)));
      case "card-title-too-long" -> typed("CardBlock", "card", "title", plain(repeated("x", 151)));
      case "card-subtitle-too-long" ->
          typed("CardBlock", "card", "title", plain("Card"), "subtitle", plain(repeated("x", 151)));
      case "card-body-too-long" -> typed("CardBlock", "card", "body", plain(repeated("x", 201)));
      case "card-too-many-actions" ->
          typed(
              "CardBlock", "card", "title", plain("Card"), "actions", copies(4, index -> button()));
      case "card-subtext-too-long" ->
          typed("CardBlock", "card", "title", plain("Card"), "subtext", plain(repeated("x", 201)));
      case "carousel-empty" -> typed("CarouselBlock", "carousel", "elements", List.of());
      case "carousel-too-many-cards" ->
          typed("CarouselBlock", "carousel", "elements", copies(11, index -> card()));
      case "container-title-too-long" ->
          typed(
              "ContainerBlock",
              "container",
              "title",
              plain(repeated("x", 151)),
              "child_blocks",
              List.of(divider()));
      case "container-subtitle-too-long" ->
          typed(
              "ContainerBlock",
              "container",
              "title",
              plain("Container"),
              "subtitle",
              plain(repeated("x", 151)),
              "child_blocks",
              List.of(divider()));
      case "container-too-many-child-blocks" ->
          typed(
              "ContainerBlock",
              "container",
              "title",
              plain("Container"),
              "child_blocks",
              copies(11, index -> divider()));
      case "context-actions-too-many-elements" ->
          typed(
              "ContextActionsBlock",
              "context_actions",
              "elements",
              copies(6, index -> iconButton()));
      case "feedback-button-text-too-long" ->
          typed(
              "FeedbackButtons",
              "feedback_buttons",
              "positive_button",
              feedback(repeated("x", 76), "good"),
              "negative_button",
              feedback("Bad", "bad"));
      case "feedback-button-value-too-long" ->
          typed(
              "FeedbackButtons",
              "feedback_buttons",
              "positive_button",
              feedback("Good", repeated("x", 2001)),
              "negative_button",
              feedback("Bad", "bad"));
      case "feedback-button-accessibility-label-too-long" ->
          typed(
              "FeedbackButtons",
              "feedback_buttons",
              "positive_button",
              map("text", plain("Good"), "value", "good", "accessibility_label", repeated("x", 76)),
              "negative_button",
              feedback("Bad", "bad"));
      case "icon-button-too-many-visible-users" ->
          typed(
              "IconButton",
              "icon_button",
              "text",
              plain("Delete"),
              "icon",
              "trash",
              "visible_to_user_ids",
              copies(11, index -> "U" + index));
      case "icon-button-value-too-long" ->
          typed(
              "IconButton",
              "icon_button",
              "text",
              plain("Delete"),
              "icon",
              "trash",
              "value",
              repeated("x", 2001));
      case "icon-button-accessibility-label-too-long" ->
          typed(
              "IconButton",
              "icon_button",
              "text",
              plain("Delete"),
              "icon",
              "trash",
              "accessibility_label",
              repeated("x", 76));
      case "data-table-too-few-rows" -> dataTable(List.of(List.of(rawText("Name"))), "Names");
      case "data-table-too-many-rows" ->
          dataTable(copies(202, index -> List.of(rawText("A"))), "Names");
      case "data-table-too-few-columns" -> dataTable(List.of(List.of(), List.of()), "Empty");
      case "data-table-too-many-columns" ->
          dataTable(copies(2, row -> copies(21, column -> rawText("A"))), "Wide");
      case "data-table-page-size-too-small" -> dataTable(validRows(), "Names", "page_size", 0);
      case "data-table-page-size-too-large" -> dataTable(validRows(), "Names", "page_size", 101);
      case "data-table-cell-text-empty" ->
          dataTable(List.of(List.of(rawText("Name")), List.of(rawText(""))), "Names");
      case "table-layout-fallback-total-too-long" ->
          invalid(
              "Message",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  List.of(
                      map(
                          "type",
                          "layout",
                          "label",
                          "Table",
                          "rows",
                          List.of(
                              map(
                                  "items",
                                  List.of(
                                      map(
                                          "block",
                                          map(
                                              "type",
                                              "table",
                                              "rows",
                                              List.of(
                                                  List.of(
                                                      map(
                                                          "type",
                                                          "raw_text",
                                                          "text",
                                                          repeated("😀", 5000))))))))),
                          "fallback",
                          List.of(
                              map(
                                  "type",
                                  "table",
                                  "rows",
                                  List.of(
                                      List.of(
                                          map(
                                              "type",
                                              "raw_text",
                                              "text",
                                              repeated("😀", 5001))))))))));
      case "table-content-too-long" ->
          typed(
              "TableBlock",
              "table",
              "rows",
              List.of(List.of(obj("raw_number", "value", 1, "text", repeated("😀", 10001)))));
      case "table-total-content-too-long" ->
          invalid(
              "Message",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  List.of(
                      obj("table", "rows", List.of(List.of(rawText(repeated("😀", 5000))))),
                      obj(
                          "table",
                          "rows",
                          List.of(
                              List.of(
                                  obj("raw_number", "value", 1, "text", repeated("😀", 5001))))))));
      case "data-table-content-too-long" ->
          dataTable(
              List.of(List.of(rawText("Name")), List.of(rawText(repeated("x", 20000)))), "Names");
      case "home-seven-charts", "home-layout-seventh-chart" -> {
        var chart =
            map(
                "type",
                "data_visualization",
                "title",
                "Chart",
                "chart",
                map("type", "pie", "segments", java.util.List.of(map("label", "A", "value", 1))));
        var last =
            id.equals("home-seven-charts")
                ? chart
                : map(
                    "type",
                    "layout",
                    "label",
                    "Layout",
                    "rows",
                    java.util.List.of(map("items", java.util.List.of(map("block", chart)))));
        yield invalid(
            "HomeTabView",
            map(
                "type",
                "home",
                "blocks",
                java.util.List.of(chart, chart, chart, chart, chart, chart, last)));
      }
      case "message-too-many-charts" ->
          invalid(
              "Message",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  java.util.Collections.nCopies(
                      3,
                      map(
                          "type",
                          "data_visualization",
                          "title",
                          "Chart",
                          "chart",
                          map(
                              "type",
                              "pie",
                              "segments",
                              List.of(map("label", "A", "value", 1)))))));
      case "data-visualization-title-too-long" ->
          typed(
              "DataVisualizationBlock",
              "data_visualization",
              "title",
              repeated("x", 51),
              "chart",
              obj("pie", "segments", List.of(segment("A", 1))));
      case "pie-chart-empty" -> typed("PieChart", "pie", "segments", List.of());
      case "pie-chart-too-many-segments" ->
          typed("PieChart", "pie", "segments", copies(13, index -> segment("S", 1)));
      case "chart-segment-label-too-long" ->
          typed("ChartSegment", "", "label", repeated("x", 21), "value", 1);
      case "chart-segment-value-not-positive" ->
          typed("ChartSegment", "", "label", "A", "value", 0);
      case "chart-series-empty" ->
          typed("LineChart", "line", "axis_config", axis("A"), "series", List.of());
      case "chart-duplicate-point-labels" ->
          typed(
              "LineChart",
              "line",
              "axis_config",
              axis("A", "B"),
              "series",
              List.of(series("Series", point("A", 1), point("A", 2))));
      case "chart-too-many-series" ->
          typed(
              "LineChart",
              "line",
              "series",
              copies(13, index -> series("S" + index, point("A", 1))),
              "axis_config",
              axis("A"));
      case "data-series-name-too-long" ->
          invalid("DataSeries", series(repeated("x", 21), point("A", 1)));
      case "data-series-empty" -> invalid("DataSeries", map("name", "Series", "data", List.of()));
      case "data-series-too-many-points" ->
          invalid(
              "DataSeries",
              series("Series", copies(21, index -> point("P" + index, index)).toArray()));
      case "data-point-label-too-long" -> invalid("DataPoint", point(repeated("x", 21), 1));
      case "axis-categories-empty" -> invalid("AxisConfig", map("categories", List.of()));
      case "axis-too-many-categories" ->
          invalid("AxisConfig", map("categories", copies(21, index -> "X" + index)));
      case "axis-category-label-too-long" -> invalid("AxisConfig", axis(repeated("x", 21)));
      case "axis-label-too-long" ->
          invalid("AxisConfig", map("categories", List.of("A"), "x_label", repeated("x", 51)));
      case "plain-text-input-min-length-negative" ->
          typed(
              "PlainTextInput",
              "plain_text_input",
              "action_id",
              "a",
              "min_length",
              SlackLimits.PLAIN_TEXT_INPUT_MIN_LENGTH_MIN - 1);
      case "plain-text-input-min-length-too-large" ->
          typed(
              "PlainTextInput",
              "plain_text_input",
              "action_id",
              "a",
              "min_length",
              SlackLimits.PLAIN_TEXT_INPUT_MIN_LENGTH_MAX + 1);
      case "plain-text-input-max-length-too-small" ->
          typed(
              "PlainTextInput",
              "plain_text_input",
              "action_id",
              "a",
              "max_length",
              SlackLimits.PLAIN_TEXT_INPUT_MAX_LENGTH_MIN - 1);
      case "rich-text-input-min-lines-too-small" ->
          richTextInput("min_lines", SlackLimits.RICH_TEXT_INPUT_MIN_LINES_MIN - 1);
      case "rich-text-input-min-lines-too-large" ->
          richTextInput("min_lines", SlackLimits.RICH_TEXT_INPUT_MIN_LINES_MAX + 1);
      case "rich-text-input-max-lines-too-small" ->
          richTextInput("max_lines", SlackLimits.RICH_TEXT_INPUT_MAX_LINES_MIN - 1);
      case "rich-text-input-max-lines-too-large" ->
          richTextInput("max_lines", SlackLimits.RICH_TEXT_INPUT_MAX_LINES_MAX + 1);
      case "multi-select-max-selected-items-too-small" ->
          typed(
              "UserMultiSelectElement",
              "multi_users_select",
              "action_id",
              "a",
              "max_selected_items",
              SlackLimits.MULTI_SELECT_MAX_SELECTED_ITEMS_MIN - 1);
      case "conversation-filter-include-empty" ->
          invalid("ConversationFilter", map("include", List.of()));
      case "conversation-filter-unknown-include" ->
          invalid("ConversationFilter", map("include", List.of("channel")));
      case "workflow-button-missing-action-id" ->
          typed(
              "WorkflowButtonElement",
              "workflow_button",
              "text",
              plain("Run"),
              "workflow",
              workflow());
      case "number-input-missing-decimal-flag" ->
          typed("NumberInput", "number_input", "action_id", "a");
      case "slack-icon-missing-name" -> typed("SlackIcon", "icon");
      case "slack-file-id-malformed" -> invalid("SlackFile", map("id", "F0123456"));
      case "image-element-url-too-long" ->
          typed(
              "ImageElement",
              "image",
              "image_url",
              repeated("x", SlackLimits.IMAGE_ELEMENT_IMAGE_URL_MAX_LENGTH + 1),
              "alt_text",
              "Alt");
      case "image-element-alt-text-too-long" ->
          typed(
              "ImageElement",
              "image",
              "image_url",
              "https://example.com/image.png",
              "alt_text",
              repeated("x", SlackLimits.IMAGE_ELEMENT_ALT_TEXT_MAX_LENGTH + 1));
      case "image-block-title-too-long" ->
          typed(
              "ImageBlock",
              "image",
              "image_url",
              "https://example.com/image.png",
              "alt_text",
              "Alt",
              "title",
              plain(repeated("x", SlackLimits.IMAGE_TITLE_MAX_LENGTH + 1)));
      case "image-block-url-and-slack-file" ->
          typed(
              "ImageBlock",
              "image",
              "image_url",
              "https://example.com/image.png",
              "slack_file",
              map("id", "F0123ABC456"),
              "alt_text",
              "Alt");
      case "image-block-missing-source" -> typed("ImageBlock", "image", "alt_text", "Alt");
      case "container-no-child-blocks" ->
          typed(
              "ContainerBlock",
              "container",
              "title",
              plain("Container"),
              "child_blocks",
              List.of());
      case "table-too-many-column-settings" ->
          typed(
              "TableBlock",
              "table",
              "rows",
              List.of(List.of(rawText("A"))),
              "column_settings",
              copies(SlackLimits.TABLE_COLUMN_SETTINGS_MAX_ITEMS + 1, index -> null));
      case "data-table-row-header-index-negative" ->
          dataTable(
              validRows(),
              "Names",
              "row_header_column_index",
              SlackLimits.DATA_TABLE_ROW_HEADER_COLUMN_INDEX_MIN - 1);
      case "data-table-total-content-too-long" -> {
        // Two tables each within the per-table limit whose cells together exceed the total.
        int each = SlackLimits.DATA_TABLE_TOTAL_CONTENT_MAX_LENGTH / 2 + 1;
        Map<String, Object> table =
            obj(
                "data_table",
                "rows",
                List.of(List.of(rawText("Name")), List.of(rawText(repeated("x", each - 4)))),
                "caption",
                "Names");
        yield invalid("Message", map("channel", "C123", "blocks", List.of(table, table)));
      }
      case "markdown-total-too-long" -> {
        // Two markdown blocks each within the per-block limit that together exceed the total.
        Map<String, Object> markdown =
            obj(
                "markdown",
                "text",
                repeated("x", SlackLimits.MARKDOWN_TOTAL_TEXT_MAX_LENGTH / 2 + 1));
        yield invalid("Message", map("channel", "C123", "blocks", List.of(markdown, markdown)));
      }
      case "plan-missing-tasks" -> typed("PlanBlock", "plan", "title", "Plan");
      case "plan-too-many-tasks" ->
          typed(
              "PlanBlock",
              "plan",
              "title",
              "Plan",
              "tasks",
              copies(SlackLimits.PLAN_TASKS_MAX_ITEMS + 1, index -> task("task_" + index)));
      case "plan-duplicate-task-ids" ->
          typed("PlanBlock", "plan", "title", "Plan", "tasks", List.of(task("task"), task("task")));
      case "task-card-missing-status" ->
          typed("TaskCardBlock", "task_card", "task_id", "task", "title", "Task");
      case "task-card-pending-status" ->
          invalid(
              "Message",
              map(
                  "channel",
                  "C123",
                  "blocks",
                  List.of(
                      obj("task_card", "task_id", "task", "title", "Task", "status", "pending"))));
      case "rich-text-list-indent-negative" ->
          richTextList("indent", SlackLimits.RICH_TEXT_LIST_INDENT_MIN - 1);
      case "rich-text-list-indent-too-large" ->
          richTextList("indent", SlackLimits.RICH_TEXT_LIST_INDENT_MAX + 1);
      case "rich-text-list-offset-negative" ->
          richTextList("offset", SlackLimits.RICH_TEXT_LIST_OFFSET_MIN - 1);
      case "rich-text-list-border-negative" ->
          richTextList("border", SlackLimits.RICH_TEXT_LIST_BORDER_MIN - 1);
      case "rich-text-list-border-too-large" ->
          richTextList("border", SlackLimits.RICH_TEXT_LIST_BORDER_MAX + 1);
      case "rich-text-quote-border-negative" ->
          richTextContainer(
              "RichTextQuote", "rich_text_quote", SlackLimits.RICH_TEXT_QUOTE_BORDER_MIN - 1);
      case "rich-text-quote-border-too-large" ->
          richTextContainer(
              "RichTextQuote", "rich_text_quote", SlackLimits.RICH_TEXT_QUOTE_BORDER_MAX + 1);
      case "rich-text-preformatted-border-negative" ->
          richTextContainer(
              "RichTextCodeBlock",
              "rich_text_preformatted",
              SlackLimits.RICH_TEXT_PREFORMATTED_BORDER_MIN - 1);
      case "rich-text-preformatted-border-too-large" ->
          richTextContainer(
              "RichTextCodeBlock",
              "rich_text_preformatted",
              SlackLimits.RICH_TEXT_PREFORMATTED_BORDER_MAX + 1);
      case "video-thumbnail-url-too-long" ->
          invalidVideo(
              "thumbnail_url", repeated("x", SlackLimits.VIDEO_THUMBNAIL_URL_MAX_LENGTH + 1));
      case "video-url-too-long" ->
          invalidVideo("video_url", repeated("x", SlackLimits.VIDEO_VIDEO_URL_MAX_LENGTH + 1));
      case "video-title-url-too-long" ->
          invalidVideo("title_url", repeated("x", SlackLimits.VIDEO_TITLE_URL_MAX_LENGTH + 1));
      case "video-provider-icon-url-too-long" ->
          invalidVideo(
              "provider_icon_url",
              repeated("x", SlackLimits.VIDEO_PROVIDER_ICON_URL_MAX_LENGTH + 1));
      case "view-external-id-too-long" ->
          typed(
              "HomeTab",
              "home",
              "blocks",
              List.of(divider()),
              "external_id",
              repeated("x", SlackLimits.VIEW_EXTERNAL_ID_MAX_LENGTH + 1));
      case "attachment-missing-blocks" -> invalid("Attachment", map("fallback", "Summary"));
      default -> throw new AssertionError("No Java invalid construction registered for " + id);
    };
  }

  private static InvalidValue invalid(String name, Map<String, Object> value) {
    return new InvalidValue(name, value);
  }

  private static InvalidValue typed(String name, String type, Object... fields) {
    return invalid(name, obj(type, fields));
  }

  private static InvalidValue confirmation(String title, String text, String confirm, String deny) {
    return invalid(
        "Confirmation",
        map(
            "title",
            plain(title),
            "text",
            mrkdwn(text),
            "confirm",
            plain(confirm),
            "deny",
            plain(deny)));
  }

  private static InvalidValue optionGroup(String label, List<?> options) {
    return invalid("OptionGroup", map("label", plain(label), "options", options));
  }

  private static InvalidValue invalidVideo(String field, Object value) {
    Map<String, Object> video = validVideo();
    video.put(field, value);
    return invalid("VideoBlock", video);
  }

  private static InvalidValue richTextInput(String field, int value) {
    return typed("RichTextInputElement", "rich_text_input", "action_id", "a", field, value);
  }

  private static InvalidValue richTextList(String field, int value) {
    return typed(
        "RichTextList",
        "rich_text_list",
        "style",
        "bullet",
        "elements",
        List.of(obj("rich_text_section", "elements", List.of(richText("Item")))),
        field,
        value);
  }

  private static InvalidValue richTextContainer(String name, String type, int border) {
    return typed(name, type, "elements", List.of(richText("Text")), "border", border);
  }

  private static Map<String, Object> richText(String value) {
    return obj("text", "text", value);
  }

  private static Map<String, Object> task(String id) {
    return map("task_id", id, "title", "Task", "status", "complete");
  }

  private static InvalidValue dataTable(List<?> rows, String caption, Object... fields) {
    Map<String, Object> value = obj("data_table", "rows", rows, "caption", caption);
    put(value, fields);
    return invalid("DataTableBlock", value);
  }

  private static Map<String, Object> validVideo() {
    return obj(
        "video",
        "alt_text",
        "Video",
        "thumbnail_url",
        "https://example.com/thumbnail.png",
        "title",
        plain("Title"),
        "video_url",
        "https://example.com/video.mp4");
  }

  private static Map<String, Object> option(String text, String value) {
    return map("text", plain(text), "value", value);
  }

  private static Map<String, Object> feedback(String text, String value) {
    return map("text", plain(text), "value", value);
  }

  private static Map<String, Object> button() {
    return obj("button", "text", plain("A"), "action_id", "a");
  }

  private static Map<String, Object> iconButton() {
    return obj("icon_button", "text", plain("Delete"), "icon", "trash");
  }

  private static Map<String, Object> workflow() {
    return map("trigger", map("url", "https://slack.com/shortcuts/Ft0/abc"));
  }

  private static Map<String, Object> inputElement() {
    return obj("plain_text_input", "action_id", "a");
  }

  private static Map<String, Object> inputBlock() {
    return obj("input", "label", plain("Name"), "element", inputElement());
  }

  private static Map<String, Object> divider() {
    return obj("divider");
  }

  private static Map<String, Object> card() {
    return obj("card", "title", plain("Card"));
  }

  private static Map<String, Object> rawText(String value) {
    return obj("raw_text", "text", value);
  }

  private static List<List<Map<String, Object>>> validRows() {
    return List.of(List.of(rawText("Name")), List.of(rawText("Alice")));
  }

  private static Map<String, Object> segment(String label, double value) {
    return map("label", label, "value", value);
  }

  private static Map<String, Object> point(String label, double value) {
    return map("label", label, "value", value);
  }

  private static Map<String, Object> series(String name, Object... points) {
    return map("name", name, "data", List.of(points));
  }

  private static Map<String, Object> axis(String... categories) {
    return map("categories", List.of(categories));
  }

  private static Map<String, Object> plain(String value) {
    return text("plain_text", value);
  }

  private static Map<String, Object> mrkdwn(String value) {
    return text("mrkdwn", value);
  }

  private static Map<String, Object> text(String type, String value) {
    return obj(type, "text", value);
  }

  private static Map<String, Object> obj(String type, Object... fields) {
    Map<String, Object> result = new LinkedHashMap<>();
    if (!type.isEmpty()) {
      result.put("type", type);
    }
    put(result, fields);
    return result;
  }

  private static Map<String, Object> map(Object... fields) {
    return obj("", fields);
  }

  private static void put(Map<String, Object> target, Object... fields) {
    if (fields.length % 2 != 0) {
      throw new IllegalArgumentException("fields must be key/value pairs");
    }
    for (int index = 0; index < fields.length; index += 2) {
      target.put(String.valueOf(fields[index]), fields[index + 1]);
    }
  }

  private static List<Object> copies(int count, IntFunction<Object> factory) {
    List<Object> result = new ArrayList<>(count);
    for (int index = 0; index < count; index++) {
      result.add(factory.apply(index));
    }
    return result;
  }

  private static String repeated(String value, int count) {
    return value.repeat(count);
  }
}
