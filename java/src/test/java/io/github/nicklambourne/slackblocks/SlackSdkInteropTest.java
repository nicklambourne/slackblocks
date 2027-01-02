package io.github.nicklambourne.slackblocks;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.google.gson.Gson;
import com.slack.api.model.block.ActionsBlock;
import com.slack.api.model.block.LayoutBlock;
import com.slack.api.model.block.SectionBlock;
import com.slack.api.model.block.composition.TextObject;
import com.slack.api.model.block.element.BlockElement;
import com.slack.api.util.json.GsonFactory;
import io.github.nicklambourne.slackblocks.element.ButtonElement;
import io.github.nicklambourne.slackblocks.element.StaticSelectElement;
import io.github.nicklambourne.slackblocks.object.MarkdownText;
import io.github.nicklambourne.slackblocks.object.Option;
import io.github.nicklambourne.slackblocks.object.PlainText;
import java.util.List;
import org.junit.jupiter.api.Test;

/** slackblocks elements and text objects work inside the official SDK's own block models. */
final class SlackSdkInteropTest {
  private static final Gson SDK = GsonFactory.createSnakeCase();

  @Test
  void disabledControlsAndSearchSurviveSdkRequest() throws Exception {
    var button =
        ButtonElement.builder("Approve", "approve")
            .disabled(true)
            .disabledReason("Pending")
            .build();
    var ready = ButtonElement.builder("Reject", "reject").disabled(false).build();
    var searchable =
        StaticSelectElement.builder()
            .actionId("search")
            .options(Option.builder("Choice", "a").build())
            .showSearchInput(true)
            .build();
    var plain =
        StaticSelectElement.builder()
            .actionId("plain")
            .options(Option.builder("Choice", "a").build())
            .showSearchInput(false)
            .build();
    assertEquals(true, button.getDisabled().orElseThrow());
    assertEquals("Pending", button.getDisabledReason().orElseThrow().getText());
    var received = new java.util.concurrent.atomic.AtomicReference<String>();
    var server =
        com.sun.net.httpserver.HttpServer.create(
            new java.net.InetSocketAddress(java.net.InetAddress.getLoopbackAddress(), 0), 0);
    server.createContext(
        "/chat.postMessage",
        exchange -> {
          try (exchange) {
            received.set(
                new String(
                    exchange.getRequestBody().readAllBytes(),
                    java.nio.charset.StandardCharsets.UTF_8));
            byte[] response =
                "{\"ok\":true,\"channel\":\"C12345678\",\"ts\":\"1.1\"}"
                    .getBytes(java.nio.charset.StandardCharsets.UTF_8);
            exchange.getResponseHeaders().add("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, response.length);
            exchange.getResponseBody().write(response);
          }
        });
    server.start();
    try {
      var config = new com.slack.api.SlackConfig();
      var address = server.getAddress();
      config.setMethodsEndpointUrlPrefix(
          new java.net.URI(
                  "http",
                  null,
                  address.getAddress().getHostAddress(),
                  address.getPort(),
                  "/",
                  null,
                  null)
              .toASCIIString());
      var slack = com.slack.api.Slack.getInstance(config);
      try {
        var actions =
            ActionsBlock.builder().elements(List.of(button, ready, searchable, plain)).build();
        var response =
            slack
                .methods("test-token")
                .chatPostMessage(
                    r -> r.channel("C12345678").text("Actions").blocks(List.of(actions)));
        org.junit.jupiter.api.Assertions.assertTrue(response.isOk());
      } finally {
        slack.close();
      }
    } finally {
      server.stop(0);
    }
    var raw =
        java.util.Arrays.stream(received.get().split("&"))
            .filter(part -> part.startsWith("blocks="))
            .findFirst()
            .orElseThrow();
    var json =
        java.net.URLDecoder.decode(
            raw.substring("blocks=".length()), java.nio.charset.StandardCharsets.UTF_8);
    var elements =
        com.google.gson.JsonParser.parseString(json)
            .getAsJsonArray()
            .get(0)
            .getAsJsonObject()
            .getAsJsonArray("elements");
    assertEquals(com.google.gson.JsonParser.parseString(button.toJson()), elements.get(0));
    assertEquals(com.google.gson.JsonParser.parseString(ready.toJson()), elements.get(1));
    assertEquals(com.google.gson.JsonParser.parseString(searchable.toJson()), elements.get(2));
    assertEquals(com.google.gson.JsonParser.parseString(plain.toJson()), elements.get(3));
    assertEquals(true, elements.get(2).getAsJsonObject().get("show_search_input").getAsBoolean());
    assertEquals(false, elements.get(3).getAsJsonObject().get("show_search_input").getAsBoolean());
  }

  @Test
  void elementsAreSdkBlockElements() {
    BlockElement button = ButtonElement.builder("Approve", "approve").build();
    BlockElement select =
        StaticSelectElement.builder()
            .actionId("size")
            .options(Option.builder("Large", "l").build())
            .build();

    LayoutBlock actions = ActionsBlock.builder().elements(List.of(button, select)).build();

    assertEquals(
        "{\"type\":\"actions\",\"elements\":[{\"type\":\"button\",\"text\":{\"type\":\"plain_text\","
            + "\"text\":\"Approve\"},\"action_id\":\"approve\"},{\"type\":\"static_select\","
            + "\"action_id\":\"size\",\"options\":[{\"text\":{\"type\":\"plain_text\","
            + "\"text\":\"Large\"},\"value\":\"l\"}]}]}",
        SDK.toJson(actions));
  }

  @Test
  void textObjectsAreSdkTextObjects() {
    TextObject plain = PlainText.builder().text("Plain").emoji(true).build();
    TextObject markdown = MarkdownText.of("*Bold*");

    LayoutBlock section =
        SectionBlock.builder()
            .text(markdown)
            .fields(List.of(plain))
            .accessory(ButtonElement.builder("Open", "open").build())
            .build();

    assertEquals("plain_text", plain.getType());
    assertEquals("*Bold*", markdown.getText());
    assertEquals(
        "{\"type\":\"section\",\"text\":{\"type\":\"mrkdwn\",\"text\":\"*Bold*\"},"
            + "\"fields\":[{\"type\":\"plain_text\",\"text\":\"Plain\",\"emoji\":true}],"
            + "\"accessory\":{\"type\":\"button\",\"text\":{\"type\":\"plain_text\",\"text\":\"Open\"},"
            + "\"action_id\":\"open\"}}",
        SDK.toJson(section));
  }

  @Test
  void richTextDatesSurviveOfficialSdkSerialization() {
    var date =
        io.github.nicklambourne.slackblocks.object.RichTextDate.builder()
            .timestamp(0)
            .format("{date_long}")
            .timezone("Australia/Sydney")
            .code(false)
            .underline(false)
            .build();
    LayoutBlock block =
        io.github.nicklambourne.slackblocks.block.RichTextBlock.builder()
            .elements(
                io.github.nicklambourne.slackblocks.object.RichTextSection.builder()
                    .elements(date)
                    .build())
            .build();
    var wire =
        com.google.gson.JsonParser.parseString(SDK.toJson(block))
            .getAsJsonObject()
            .getAsJsonArray("elements")
            .get(0)
            .getAsJsonObject()
            .getAsJsonArray("elements")
            .get(0);
    assertEquals(com.google.gson.JsonParser.parseString(date.toJson()), wire);
  }
}
