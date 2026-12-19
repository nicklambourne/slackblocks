using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json.Nodes;
using Slackblocks.Internal;

namespace Slackblocks.Tests;

/// <summary>
/// Rejects every shared invalid case through the public constructors. The constructions mirror
/// the Java harness case for case, so both implementations are checked against the same inputs.
/// </summary>
public sealed class InvalidConformanceTests
{
    private static readonly Dictionary<string, string> CSharpTypes = new(StringComparer.Ordinal)
    {
        ["Button"] = "ButtonElement",
        ["Checkboxes"] = "CheckboxesElement",
        ["FeedbackButtons"] = "FeedbackButtonsElement",
        ["FileInput"] = "FileInputElement",
        ["HomeTab"] = "HomeTabView",
        ["IconButton"] = "IconButtonElement",
        ["Message"] = "MessagePayload",
        ["Modal"] = "ModalView",
        ["NumberInput"] = "NumberInputElement",
        ["Overflow"] = "OverflowElement",
        ["PlainTextInput"] = "PlainTextInputElement",
        ["RadioButtons"] = "RadioButtonsElement",
        ["StaticSelect"] = "StaticSelectElement",
        ["URLSource"] = "UrlSource",
    };

    public static TheoryData<string, string> InvalidCases()
    {
        var data = new TheoryData<string, string>();
        foreach (var entry in Manifest()["cases"]!.AsArray())
        {
            data.Add(entry!["id"]!.GetValue<string>(), entry["category"]!.GetValue<string>());
        }

        return data;
    }

    [Fact]
    public void ImplementsTheSharedSpecificationVersion() =>
        Assert.Equal(SlackblocksInfo.SpecVersion, Manifest()["spec_version"]!.GetValue<string>());

    [Theory]
    [MemberData(nameof(InvalidCases))]
    public void EverySharedInvalidCaseIsRejectedByTheConstructors(string id, string category)
    {
        var invalid = InvalidValue(id);
        var driver = new FixtureDriver();
        var type = driver.Type(CSharpTypes.GetValueOrDefault(invalid.Name, invalid.Name));

        var error = Assert.Throws<ValidationException>(() => driver.Build(ToNode(invalid.Value), type, invalid.Name));

        Assert.Equal(category, error.Category.ToWireValue());
        Assert.False(string.IsNullOrWhiteSpace(error.Path), "validation errors must carry a path");
    }

    private static JsonObject Manifest() =>
        JsonNode.Parse(File.ReadAllText(Repository.PathTo("spec", "fixtures", "invalid", "manifest.json")))!.AsObject();

    private static Invalid InvalidValue(string id) =>
        id switch
        {
            "layout-message-budget" => Case("MessagePayload", Map("channel", "C123", "blocks", Copies(51, index => Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "divider"))))))))),
            "layout-view-budget" => Case("HomeTabView", Map("type", "home", "blocks", Copies(101, index => Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "divider"))))))))),
            "layout-label-empty" => Case("LayoutBlock", Map("type", "layout", "label", "", "rows", Items(Map("items", Items(Map("block", Map("type", "divider"))))))),
            "layout-label-too-long" => Case("LayoutBlock", Map("type", "layout", "label", Repeated("😀", 151), "rows", Items(Map("items", Items(Map("block", Map("type", "divider"))))))),
            "layout-rows-empty" => Case("LayoutBlock", Map("type", "layout", "label", "Layout", "rows", Items())),
            "layout-too-many-rows" => Case("LayoutBlock", Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "divider")))), Map("items", Items(Map("block", Map("type", "divider")))), Map("items", Items(Map("block", Map("type", "divider")))), Map("items", Items(Map("block", Map("type", "divider")))), Map("items", Items(Map("block", Map("type", "divider")))), Map("items", Items(Map("block", Map("type", "divider"))))))),
            "layout-items-empty" => Case("LayoutRow", Map("items", Items())),
            "layout-too-many-items" => Case("LayoutRow", Map("items", Items(Map("block", Map("type", "divider")), Map("block", Map("type", "divider")), Map("block", Map("type", "divider")), Map("block", Map("type", "divider"))))),
            "layout-markdown-child" => Case("LayoutItem", Map("block", Map("type", "markdown", "text", "No"))),
            "layout-direct-child" => Case("LayoutItem", Map("block", Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "divider")))))))),
            "layout-fallback-actions" => Case("LayoutBlock", Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "divider"))))), "fallback", Items(Map("type", "actions", "elements", Items(Map("type", "button", "text", Map("type", "plain_text", "text", "Go"))))))),
            "layout-wide-siblings" => Case("LayoutRow", Map("items", Items(Map("block", Map("type", "carousel", "elements", Items(Map("type", "card", "title", Map("type", "plain_text", "text", "Card"))))), Map("block", Map("type", "data_visualization", "title", "Chart", "chart", Map("type", "pie", "segments", Items(Map("label", "One", "value", 1)))))))),
            "layout-chart-half" => Case("LayoutRow", Map("items", Items(Map("block", Map("type", "data_visualization", "title", "Chart", "chart", Map("type", "pie", "segments", Items(Map("label", "One", "value", 1))))), Map("block", Map("type", "divider"))))),
            "layout-depth-three" => Case("LayoutBlock", Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "container", "title", Plain("Container"), "child_blocks", Items(Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "divider")))))))))))))),
            "layout-message-alert" => Case("MessagePayload", Map("channel", "C123", "blocks", Items(Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "alert", "text", Map("type", "plain_text", "text", "Modal only")))))))))),
            "layout-modal-input-submit" => Case("ModalView", Map("type", "modal", "title", Map("type", "plain_text", "text", "Input"), "blocks", Items(Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "input", "label", Map("type", "plain_text", "text", "Name"), "element", Map("type", "plain_text_input", "action_id", "name")))))))))),
            "layout-three-charts" => Case("MessagePayload", Map("channel", "C123", "blocks", Items(Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "data_visualization", "title", "Chart", "chart", Map("type", "pie", "segments", Items(Map("label", "One", "value", 1))))))), Map("items", Items(Map("block", Map("type", "data_visualization", "title", "Chart", "chart", Map("type", "pie", "segments", Items(Map("label", "One", "value", 1))))))), Map("items", Items(Map("block", Map("type", "data_visualization", "title", "Chart", "chart", Map("type", "pie", "segments", Items(Map("label", "One", "value", 1)))))))))))),
            "layout-chart-three-items" => Case("LayoutRow", Map("items", Items(Map("block", Map("type", "divider")), Map("block", Map("type", "data_visualization", "title", "Chart", "chart", Map("type", "pie", "segments", Items(Map("label", "One", "value", 1))))), Map("block", Map("type", "divider"))))),
            "layout-nested-table-total" => Case("MessagePayload", Map("channel", "C123", "blocks", Items(Map("type", "container", "title", Map("type", "plain_text", "text", "Group"), "child_blocks", Items(Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "data_table", "rows", Items(Items(Map("type", "raw_text", "text", "H")), Items(Map("type", "raw_text", "text", Repeated("x", 10000)))), "caption", "Data")))))), Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "data_table", "rows", Items(Items(Map("type", "raw_text", "text", "H")), Items(Map("type", "raw_text", "text", Repeated("x", 10000)))), "caption", "Data"))))))))))),
            "raw-number-empty-text" => Case("RawNumber", Map("type", "raw_number", "value", 0, "text", "")),
            "home-invalid-block-surface" => Case("HomeTabView", Map("type", "home", "blocks", Items(Map("type", "file", "external_id", "synthetic", "source", "remote")))),
            "modal-invalid-block-surface" => Case("ModalView", Map("type", "modal", "title", Map("type", "plain_text", "text", "Surface updates"), "blocks", Items(Map("type", "file", "external_id", "synthetic", "source", "remote")))),
            "layout-home-file" => Case("HomeTabView", Map("type", "home", "blocks", Items(Map("type", "layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", Map("type", "file", "external_id", "synthetic", "source", "remote"))))), "block_id", "layout")))),
            "home-markdown-total-too-long" => Case("HomeTabView", Map("type", "home", "blocks", Items(Map("type", "markdown", "text", Repeated("😀", 6000), "block_id", "first"), Map("type", "markdown", "text", Repeated("😀", 6001), "block_id", "second")))),
            "modal-markdown-total-too-long" => Case("ModalView", Map("type", "modal", "title", Map("type", "plain_text", "text", "Surface updates"), "blocks", Items(Map("type", "markdown", "text", Repeated("😀", 6000), "block_id", "first"), Map("type", "markdown", "text", Repeated("😀", 6001), "block_id", "second")))),
            "channel-tab-id-empty" => Case("RichTextChannel", Map("type", "channel", "channel_id", "C0261C65XNY", "tab_id", "")),
            "auth-provider-value-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false)),
            "auth-provider-value-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", Repeated("😀", 151), "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false)),
            "auth-provider-name-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", ""), "is_connected", false)),
            "auth-provider-name-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", Repeated("😀", 76)), "is_connected", false)),
            "auth-provider-description-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "description", Map("type", "plain_text", "text", ""))),
            "auth-provider-description-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "description", Map("type", "plain_text", "text", Repeated("😀", 151)))),
            "auth-provider-connected-identity-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_identity", Map("type", "plain_text", "text", ""))),
            "auth-provider-connected-identity-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_identity", Map("type", "plain_text", "text", Repeated("😀", 76)))),
            "auth-provider-connected-context-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_context", Map("type", "plain_text", "text", ""))),
            "auth-provider-connected-context-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_context", Map("type", "plain_text", "text", Repeated("😀", 76)))),
            "auth-provider-icon-url-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "")),
            "auth-provider-icon-url-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")),
            "auth-provider-icon-url-http" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "http://example.com/connect")),
            "auth-provider-icon-url-userinfo" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https://user@example.com")),
            "auth-provider-icon-url-control" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https://example.com/\n")),
            "auth-provider-icon-url-no-host" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https:///connect")),
            "auth-provider-auth-url-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "")),
            "auth-provider-auth-url-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")),
            "auth-provider-auth-url-http" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "http://example.com/connect")),
            "auth-provider-auth-url-userinfo" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https://user@example.com")),
            "auth-provider-auth-url-control" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https://example.com/\n")),
            "auth-provider-auth-url-no-host" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https:///connect")),
            "auth-provider-disconnect-url-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "")),
            "auth-provider-disconnect-url-too-long" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")),
            "auth-provider-disconnect-url-http" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "http://example.com/connect")),
            "auth-provider-disconnect-url-userinfo" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https://user@example.com")),
            "auth-provider-disconnect-url-control" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https://example.com/\n")),
            "auth-provider-disconnect-url-no-host" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https:///connect")),
            "auth-provider-icon-loopback" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "http://localhost/icon")),
            "auth-provider-localhost-prefix" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "http://localhost.evil.example/")),
            "auth-provider-fallback-empty" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "fallback", Items())),
            "auth-provider-reserved-connect" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "accessory", Map("type", "overflow", "action_id", "auth_provider_connect", "options", Items(Map("text", Map("type", "plain_text", "text", "Account"), "value", "account"), Map("text", Map("type", "plain_text", "text", "Settings"), "value", "settings"))))),
            "auth-provider-reserved-disconnect" => Case("AuthProviderBlock", Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false, "accessory", Map("type", "overflow", "action_id", "auth_provider_disconnect", "options", Items(Map("text", Map("type", "plain_text", "text", "Account"), "value", "account"), Map("text", Map("type", "plain_text", "text", "Settings"), "value", "settings"))))),
            "auth-provider-message-surface" => Case("MessagePayload", Map("channel", "C123", "blocks", Items(Map("type", "auth_provider", "value", "github", "name", Map("type", "plain_text", "text", "GitHub"), "is_connected", false)))),
            "rich-text-date-format-empty" => Case("RichTextDate", Map("type", "date", "timestamp", 0, "format", "")),
            "rich-text-date-timezone-empty" => Case("RichTextDate", Map("type", "date", "timestamp", 0, "format", "{date_short}", "timezone", "")),
            "rich-text-date-url-empty" => Case("RichTextDate", Map("type", "date", "timestamp", 0, "format", "{date_short}", "url", "")),
            "rich-text-date-fallback-empty" => Case("RichTextDate", Map("type", "date", "timestamp", 0, "format", "{date_short}", "fallback", "")),
            "rich-text-date-preformatted" => Case("RichTextCodeBlock", Map("type", "rich_text_preformatted", "elements", Items(Map("type", "date", "timestamp", 0, "format", "{date_short}")))),
            "rich-text-color-value-empty" => Case("RichTextColor", Map("type", "color", "value", "")),
            "rich-text-color-preformatted" => Case("RichTextCodeBlock", Map("type", "rich_text_preformatted", "elements", Items(Map("type", "color", "value", "#aBc")))),
            "rich-text-file-file-id-empty" => Case("RichTextFile", Map("type", "file", "file_id", "")),
            "rich-text-file-preformatted" => Case("RichTextCodeBlock", Map("type", "rich_text_preformatted", "elements", Items(Map("type", "file", "file_id", "F12345678")))),
            "rich-text-canvas-message-unfurl-root-message-ts-empty" => Case("RichTextCanvasMessageUnfurl", Map("type", "canvas_message_unfurl", "root_message_ts", "", "root_message_channel", "C12345678")),
            "rich-text-canvas-message-unfurl-root-message-channel-empty" => Case("RichTextCanvasMessageUnfurl", Map("type", "canvas_message_unfurl", "root_message_ts", "1797026400.123456", "root_message_channel", "")),
            "rich-text-canvas-message-unfurl-preformatted" => Case("RichTextCodeBlock", Map("type", "rich_text_preformatted", "elements", Items(Map("type", "canvas_message_unfurl", "root_message_ts", "1797026400.123456", "root_message_channel", "C12345678")))),
            "rich-text-file-text-empty" => Case("RichTextFile", Map("type", "file", "file_id", "F12345678", "text", "")),
            "rich-text-citation-file-id-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "file", "file_id", "", "descriptor", "Brief"))),
            "rich-text-citation-descriptor-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "file", "file_id", "F12345678", "descriptor", ""))),
            "rich-text-citation-app-name-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "external", "app_name", "", "app_icon_url", "https://example.com/icon.png"))),
            "rich-text-citation-app-icon-url-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "external", "app_name", "Docs", "app_icon_url", ""))),
            "rich-text-citation-display-name-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "web", "display_name", "", "title", "Guide", "snippet", "Read the guide"))),
            "rich-text-citation-title-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "web", "display_name", "Slack", "title", "", "snippet", "Read the guide"))),
            "rich-text-citation-snippet-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "web", "display_name", "Slack", "title", "Guide", "snippet", ""))),
            "rich-text-citation-url-empty" => Case("RichTextCitation", Map("type", "citation", "url", "", "text", "Developer documentation", "details", Map("citation_type", "web", "display_name", "Slack", "title", "Guide", "snippet", "Read the guide"))),
            "rich-text-citation-text-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "", "details", Map("citation_type", "web", "display_name", "Slack", "title", "Guide", "snippet", "Read the guide"))),
            "rich-text-citation-channel-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "message", "channel", "", "message_ts", "1701000042.010000"))),
            "rich-text-citation-message-ts-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "message", "channel", "C12345678", "message_ts", ""))),
            "rich-text-citation-memory-id-empty" => Case("RichTextCitation", Map("type", "citation", "url", "https://docs.slack.dev/", "text", "Developer documentation", "details", Map("citation_type", "memory", "memory_id", ""))),
            "rich-text-file-url-empty" => Case("RichTextFile", Map("type", "file", "file_id", "F12345678", "url", "")),
            "text-empty" => Case("PlainText", TextObject("plain_text", "")),
            "text-too-long" => Case("PlainText", TextObject("plain_text", Repeated("x", 3001))),
            "disabled-reason-missing-flag" => Typed("Button", "button", "text", Plain("Approve"), "disabled_reason", Plain("Pending")),
            "disabled-reason-false" => Typed("Button", "button", "text", Plain("Approve"), "disabled", false, "disabled_reason", Plain("Pending")),
            "disabled-reason-too-long" => Typed("Button", "button", "text", Plain("Approve"), "disabled", true, "disabled_reason", Plain(Repeated("😀", 151))),
            "button-agent-prompt-too-long" => Typed("Button", "button", "text", Plain("A"), "agent_prompt", Repeated("😀", 4001)),
            "button-agent-prompt-display-without-prompt" => Typed("Button", "button", "text", Plain("A"), "agent_prompt_display", ""),
            "button-action-id-too-long" => Typed("Button", "button", "text", Plain("A"), "action_id", Repeated("x", 256)),
            "button-text-too-long" => Typed("Button", "button", "text", Plain(Repeated("x", 76)), "action_id", "a"),
            "button-url-too-long" => Typed("Button", "button", "text", Plain("A"), "action_id", "a", "url", Repeated("x", 3001)),
            "button-value-too-long" => Typed("Button", "button", "text", Plain("A"), "action_id", "a", "value", Repeated("x", 2001)),
            "confirmation-title-too-long" => Confirmation(Repeated("x", 101), "Text", "Yes", "No"),
            "confirmation-text-too-long" => Confirmation("Title", Repeated("x", 301), "Yes", "No"),
            "confirmation-confirm-too-long" => Confirmation("Title", "Text", Repeated("x", 31), "No"),
            "confirmation-deny-too-long" => Confirmation("Title", "Text", "Yes", Repeated("x", 31)),
            "option-text-too-long" => Case("Option", Option(Repeated("x", 76), "a")),
            "option-value-too-long" => Case("Option", Option("A", Repeated("x", 151))),
            "option-url-too-long" => Case("Option", Map("text", Plain("A"), "value", "a", "url", Repeated("🙂", 3001))),
            "option-description-too-long" => Case("Option", Map("text", Plain("A"), "value", "a", "description", Plain(Repeated("x", 76)))),
            "option-group-label-too-long" => OptionGroup(Repeated("x", 76), Items(Option("A", "a"))),
            "option-group-empty" => OptionGroup("Group", Items()),
            "option-group-too-many-options" => OptionGroup("Group", Copies(101, index => Option("A", "a"))),
            "select-placeholder-too-long" => Typed("StaticSelect", "static_select", "action_id", "a", "options", Items(Option("A", "a")), "placeholder", Plain(Repeated("x", 151))),
            "plain-text-input-placeholder-too-long" => Typed("PlainTextInput", "plain_text_input", "action_id", "a", "placeholder", Plain(Repeated("x", 151))),
            "email-input-placeholder-too-long" => Typed("EmailInputElement", "email_text_input", "action_id", "a", "placeholder", Plain(Repeated("x", 151))),
            "url-input-placeholder-too-long" => Typed("UrlInputElement", "url_text_input", "action_id", "a", "placeholder", Plain(Repeated("x", 151))),
            "number-input-placeholder-too-long" => Typed("NumberInput", "number_input", "action_id", "a", "is_decimal_allowed", false, "placeholder", Plain(Repeated("x", 151))),
            "date-picker-placeholder-too-long" => Typed("DatePickerElement", "datepicker", "action_id", "a", "placeholder", Plain(Repeated("x", 151))),
            "time-picker-placeholder-too-long" => Typed("TimePickerElement", "timepicker", "action_id", "a", "placeholder", Plain(Repeated("x", 151))),
            "rich-text-input-placeholder-too-long" => Typed("RichTextInputElement", "rich_text_input", "action_id", "a", "placeholder", Plain(Repeated("x", 151))),
            "select-too-many-options" => Typed("StaticSelect", "static_select", "action_id", "a", "options", Copies(101, index => Option("A", "a"))),
            "select-too-many-option-groups" => Typed("StaticSelect", "static_select", "action_id", "a", "option_groups", Copies(101, index => Map("label", Plain("Group"), "options", Items(Option("A", "a"))))),
            "overflow-empty" => Typed("Overflow", "overflow", "action_id", "a", "options", Items()),
            "overflow-too-many-options" => Typed("Overflow", "overflow", "action_id", "a", "options", Copies(6, index => Option("A", "a"))),
            "checkboxes-empty" => Typed("Checkboxes", "checkboxes", "action_id", "a", "options", Items()),
            "checkboxes-too-many-options" => Typed("Checkboxes", "checkboxes", "action_id", "a", "options", Copies(11, index => Option("A", "a"))),
            "radio-buttons-empty" => Typed("RadioButtons", "radio_buttons", "action_id", "a", "options", Items()),
            "radio-buttons-too-many-options" => Typed("RadioButtons", "radio_buttons", "action_id", "a", "options", Copies(11, index => Option("A", "a"))),
            "table-too-many-rows" => Typed("TableBlock", "table", "rows", Copies(101, index => Items(RawText("A")))),
            "table-too-many-columns" => Typed("TableBlock", "table", "rows", Items(Copies(21, index => RawText("A")))),
            "file-input-max-files-too-small" => Typed("FileInput", "file_input", "action_id", "a", "max_files", 0),
            "file-input-max-files-too-large" => Typed("FileInput", "file_input", "action_id", "a", "max_files", 11),
            "dispatch-action-no-triggers" => Case("DispatchActionConfiguration", Map("trigger_actions_on", Items())),
            "dispatch-action-missing-triggers" => Case("DispatchActionConfiguration", Map()),
            "dispatch-action-too-many-triggers" => Case("DispatchActionConfiguration", Map("trigger_actions_on", Items("on_enter_pressed", "on_character_entered", "on_enter_pressed"))),
            "plain-text-input-max-length-too-large" => Typed("PlainTextInput", "plain_text_input", "action_id", "a", "max_length", 3001),
            "actions-too-many-elements" => Typed("ActionsBlock", "actions", "elements", Copies(26, index => Button())),
            "context-too-many-elements" => Typed("ContextBlock", "context", "elements", Copies(11, index => Mrkdwn("A"))),
            "header-text-too-long" => Typed("HeaderBlock", "header", "text", Plain(Repeated("x", 151))),
            "image-url-too-long" => Typed("ImageBlock", "image", "image_url", Repeated("x", 3001), "alt_text", "Alt"),
            "image-alt-text-too-long" => Typed("ImageBlock", "image", "image_url", "https://example.com/image.png", "alt_text", Repeated("x", 2001)),
            "input-label-too-long" => Typed("InputBlock", "input", "label", Plain(Repeated("x", 2001)), "element", InputElement()),
            "input-hint-too-long" => Typed("InputBlock", "input", "label", Plain("Label"), "hint", Plain(Repeated("x", 2001)), "element", InputElement()),
            "markdown-too-long" => Typed("MarkdownBlock", "markdown", "text", Repeated("x", 12001)),
            "section-text-too-long" => Typed("SectionBlock", "section", "text", Mrkdwn(Repeated("x", 3001))),
            "section-too-many-fields" => Typed("SectionBlock", "section", "fields", Copies(11, index => Mrkdwn("x"))),
            "section-field-too-long" => Typed("SectionBlock", "section", "fields", Items(Mrkdwn(Repeated("x", 2001)))),
            "video-alt-text-too-long" => InvalidVideo("alt_text", Repeated("x", SlackLimits.VideoAltTextMaxLength + 1)),
            "video-title-too-long" => InvalidVideo("title", Plain(Repeated("x", 201))),
            "video-author-name-too-long" => InvalidVideo("author_name", Repeated("x", 51)),
            "video-description-too-long" => InvalidVideo("description", Plain(Repeated("x", 201))),
            "video-provider-name-too-long" => InvalidVideo("provider_name", Repeated("x", 51)),
            "message-channel-empty" => Case("Message", Map("channel", "")),
            "message-too-many-blocks" => Case("Message", Map("channel", "C123", "blocks", Copies(51, index => Divider()))),
            "message-too-many-attachments" => Case("Message", Map("channel", "C123", "attachments", Copies(101, index => Map("blocks", Items(Divider()))))),
            "message-invalid-block-surface" => Case("Message", Map("channel", "C123", "blocks", Items(Obj("alert", "text", Plain("Modal only"))))),
            "modal-input-requires-submit" => Typed("Modal", "modal", "title", Plain("Missing submit"), "blocks", Items(InputBlock())),
            "view-too-many-blocks" => Typed("HomeTab", "home", "blocks", Copies(101, index => Divider())),
            "view-private-metadata-too-long" => Typed("HomeTab", "home", "blocks", Items(Divider()), "private_metadata", Repeated("x", 3001)),
            "view-callback-id-too-long" => Typed("HomeTab", "home", "blocks", Items(Divider()), "callback_id", Repeated("x", 256)),
            "view-title-too-long" => Typed("Modal", "modal", "title", Plain(Repeated("x", 25)), "blocks", Items(Divider())),
            "view-close-too-long" => Typed("Modal", "modal", "title", Plain("Title"), "close", Plain(Repeated("x", 25)), "blocks", Items(Divider())),
            "view-submit-too-long" => Typed("Modal", "modal", "title", Plain("Title"), "submit", Plain(Repeated("x", 25)), "blocks", Items(Divider())),
            "section-missing-content" => Typed("SectionBlock", "section"),
            "section-empty-fields" => Typed("SectionBlock", "section", "fields", Items()),
            "static-select-options-and-groups" => Typed("StaticSelect", "static_select", "action_id", "a", "options", Items(Option("A", "a")), "option_groups", Items(Map("label", Plain("A"), "options", Items(Option("B", "b"))))),
            "image-url-and-slack-file" => Typed("ImageElement", "image", "alt_text", "image", "image_url", "https://example.com/image.png", "slack_file", Map("id", "F0123ABC456")),
            "number-bound-inverted-large-integer" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "9007199254740993", "max_value", "9007199254740992"),
            "number-bound-inverted-long-fraction" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "0.10000000000000001", "max_value", "0.1"),
            "number-bound-hex" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "0x10"),
            "number-bound-underscore" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "1_000"),
            "number-bound-leading-space" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", " 1"),
            "number-bound-trailing-space" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "1 "),
            "number-bound-nan" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "NaN"),
            "number-bound-infinity" => Typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "Infinity"),
            "external-multi-focus-false" => Typed("ExternalMultiSelectElement", "multi_external_select", "focus_on_load", false),
            "external-multi-focus-true" => Typed("ExternalMultiSelectElement", "multi_external_select", "focus_on_load", true),
            "external-query-negative" => Typed("ExternalSelectElement", "external_select", "min_query_length", -1),
            "external-multi-query-negative" => Typed("ExternalMultiSelectElement", "multi_external_select", "min_query_length", -1),
            "date-picker-invalid-format" => Typed("DatePickerElement", "datepicker", "initial_date", "February 29, 2028"),
            "time-picker-invalid-format" => Typed("TimePickerElement", "timepicker", "initial_time", "9:00"),
            "time-picker-invalid-range" => Typed("TimePickerElement", "timepicker", "initial_time", "25:99"),
            "static-select-empty-options" => Typed("StaticSelectElement", "static_select", "options", Items()),
            "static-multi-select-empty-options" => Typed("StaticMultiSelectElement", "multi_static_select", "options", Items()),
            "static-select-empty-groups" => Typed("StaticSelectElement", "static_select", "option_groups", Items()),
            "static-multi-select-empty-groups" => Typed("StaticMultiSelectElement", "multi_static_select", "option_groups", Items()),
            "plain-text-input-inverted-range" => Typed("PlainTextInput", "plain_text_input", "min_length", 20, "max_length", 10),
            "number-input-inverted-range" => Typed("NumberInput", "number_input", "action_id", "a", "is_decimal_allowed", true, "min_value", 2, "max_value", 1),
            "context-invalid-element" => Typed("ContextBlock", "context", "elements", Items(Divider())),
            "input-invalid-element" => Typed("InputBlock", "input", "label", Plain("Label"), "element", Button()),
            "block-id-too-long" => Typed("DividerBlock", "divider", "block_id", Repeated("x", 256)),
            "button-accessibility-label-too-long" => Typed("Button", "button", "text", Plain("A"), "action_id", "a", "accessibility_label", Repeated("x", 76)),
            "workflow-button-text-too-long" => Typed("WorkflowButtonElement", "workflow_button", "text", Plain(Repeated("x", 76)), "workflow", Workflow(), "action_id", "a"),
            "workflow-button-accessibility-label-too-long" => Typed("WorkflowButtonElement", "workflow_button", "text", Plain("Run"), "workflow", Workflow(), "action_id", "a", "accessibility_label", Repeated("x", 76)),
            "alert-text-too-long" => Typed("AlertBlock", "alert", "text", Plain(Repeated("x", 201))),
            "card-title-too-long" => Typed("CardBlock", "card", "title", Plain(Repeated("x", 151))),
            "card-subtitle-too-long" => Typed("CardBlock", "card", "title", Plain("Card"), "subtitle", Plain(Repeated("x", 151))),
            "card-body-too-long" => Typed("CardBlock", "card", "body", Plain(Repeated("x", 201))),
            "card-too-many-actions" => Typed("CardBlock", "card", "title", Plain("Card"), "actions", Copies(4, index => Button())),
            "card-subtext-too-long" => Typed("CardBlock", "card", "title", Plain("Card"), "subtext", Plain(Repeated("x", 201))),
            "carousel-empty" => Typed("CarouselBlock", "carousel", "elements", Items()),
            "carousel-too-many-cards" => Typed("CarouselBlock", "carousel", "elements", Copies(11, index => Card())),
            "container-title-too-long" => Typed("ContainerBlock", "container", "title", Plain(Repeated("x", 151)), "child_blocks", Items(Divider())),
            "container-subtitle-too-long" => Typed("ContainerBlock", "container", "title", Plain("Container"), "subtitle", Plain(Repeated("x", 151)), "child_blocks", Items(Divider())),
            "container-too-many-child-blocks" => Typed("ContainerBlock", "container", "title", Plain("Container"), "child_blocks", Copies(11, index => Divider())),
            "context-actions-too-many-elements" => Typed("ContextActionsBlock", "context_actions", "elements", Copies(6, index => IconButton())),
            "feedback-button-text-too-long" => Typed("FeedbackButtons", "feedback_buttons", "positive_button", Feedback(Repeated("x", 76), "good"), "negative_button", Feedback("Bad", "bad")),
            "feedback-button-value-too-long" => Typed("FeedbackButtons", "feedback_buttons", "positive_button", Feedback("Good", Repeated("x", 2001)), "negative_button", Feedback("Bad", "bad")),
            "feedback-button-accessibility-label-too-long" => Typed("FeedbackButtons", "feedback_buttons", "positive_button", Map("text", Plain("Good"), "value", "good", "accessibility_label", Repeated("x", 76)), "negative_button", Feedback("Bad", "bad")),
            "icon-button-too-many-visible-users" => Typed("IconButton", "icon_button", "text", Plain("Delete"), "icon", "trash", "visible_to_user_ids", Copies(11, index => "U" + index)),
            "icon-button-value-too-long" => Typed("IconButton", "icon_button", "text", Plain("Delete"), "icon", "trash", "value", Repeated("x", 2001)),
            "icon-button-accessibility-label-too-long" => Typed("IconButton", "icon_button", "text", Plain("Delete"), "icon", "trash", "accessibility_label", Repeated("x", 76)),
            "data-table-too-few-rows" => DataTable(Items(Items(RawText("Name"))), "Names"),
            "data-table-too-many-rows" => DataTable(Copies(202, index => Items(RawText("A"))), "Names"),
            "data-table-too-few-columns" => DataTable(Items(Items(), Items()), "Empty"),
            "data-table-too-many-columns" => DataTable(Copies(2, row => Copies(21, column => RawText("A"))), "Wide"),
            "data-table-page-size-too-small" => DataTable(ValidRows(), "Names", "page_size", 0),
            "data-table-page-size-too-large" => DataTable(ValidRows(), "Names", "page_size", 101),
            "data-table-cell-text-empty" => DataTable(Items(Items(RawText("Name")), Items(RawText(""))), "Names"),
            "table-layout-fallback-total-too-long" => Case("Message", Map("channel", "C123", "blocks", Items(Map("type", "layout", "label", "Table", "rows", Items(Map("items", Items(Map("block", Map("type", "table", "rows", Items(Items(Map("type", "raw_text", "text", Repeated("😀", 5000))))))))), "fallback", Items(Map("type", "table", "rows", Items(Items(Map("type", "raw_text", "text", Repeated("😀", 5001)))))))))),
            "table-content-too-long" => Typed("TableBlock", "table", "rows", Items(Items(Obj("raw_number", "value", 1, "text", Repeated("😀", 10001))))),
            "table-total-content-too-long" => Case("Message", Map("channel", "C123", "blocks", Items(Obj("table", "rows", Items(Items(RawText(Repeated("😀", 5000))))), Obj("table", "rows", Items(Items(Obj("raw_number", "value", 1, "text", Repeated("😀", 5001)))))))),
            "data-table-content-too-long" => DataTable(Items(Items(RawText("Name")), Items(RawText(Repeated("x", 20000)))), "Names"),
            "home-seven-charts" => HomeCharts(false),
            "home-layout-seventh-chart" => HomeCharts(true),
            "message-too-many-charts" => Case("Message", Map("channel", "C123", "blocks", Enumerable.Repeat(Obj("data_visualization", "title", "Chart", "chart", Obj("pie", "segments", Items(Segment("A", 1)))), 3).ToList())),
            "data-visualization-title-too-long" => Typed("DataVisualizationBlock", "data_visualization", "title", Repeated("x", 51), "chart", Obj("pie", "segments", Items(Segment("A", 1)))),
            "pie-chart-empty" => Typed("PieChart", "pie", "segments", Items()),
            "pie-chart-too-many-segments" => Typed("PieChart", "pie", "segments", Copies(13, index => Segment("S", 1))),
            "chart-segment-label-too-long" => Typed("ChartSegment", "", "label", Repeated("x", 21), "value", 1),
            "chart-segment-value-not-positive" => Typed("ChartSegment", "", "label", "A", "value", 0),
            "chart-series-empty" => Typed("LineChart", "line", "axis_config", Axis("A"), "series", Items()),
            "chart-duplicate-point-labels" => Typed("LineChart", "line", "axis_config", Axis("A", "B"), "series", Items(Series("Series", Point("A", 1), Point("A", 2)))),
            "chart-too-many-series" => Typed("LineChart", "line", "series", Copies(13, index => Series("S" + index, Point("A", 1))), "axis_config", Axis("A")),
            "data-series-name-too-long" => Case("DataSeries", Series(Repeated("x", 21), Point("A", 1))),
            "data-series-empty" => Case("DataSeries", Map("name", "Series", "data", Items())),
            "data-series-too-many-points" => Case("DataSeries", Series("Series", Copies(21, index => Point("P" + index, index)).ToArray())),
            "data-point-label-too-long" => Case("DataPoint", Point(Repeated("x", 21), 1)),
            "axis-categories-empty" => Case("AxisConfig", Map("categories", Items())),
            "axis-too-many-categories" => Case("AxisConfig", Map("categories", Copies(21, index => "X" + index))),
            "axis-category-label-too-long" => Case("AxisConfig", Axis(Repeated("x", 21))),
            "axis-label-too-long" => Case("AxisConfig", Map("categories", Items("A"), "x_label", Repeated("x", 51))),
            "plain-text-input-min-length-negative" => Typed("PlainTextInput", "plain_text_input", "action_id", "a", "min_length", SlackLimits.PlainTextInputMinLengthMin - 1),
            "plain-text-input-min-length-too-large" => Typed("PlainTextInput", "plain_text_input", "action_id", "a", "min_length", SlackLimits.PlainTextInputMinLengthMax + 1),
            "plain-text-input-max-length-too-small" => Typed("PlainTextInput", "plain_text_input", "action_id", "a", "max_length", SlackLimits.PlainTextInputMaxLengthMin - 1),
            "rich-text-input-min-lines-too-small" => RichTextInput("min_lines", SlackLimits.RichTextInputMinLinesMin - 1),
            "rich-text-input-min-lines-too-large" => RichTextInput("min_lines", SlackLimits.RichTextInputMinLinesMax + 1),
            "rich-text-input-max-lines-too-small" => RichTextInput("max_lines", SlackLimits.RichTextInputMaxLinesMin - 1),
            "rich-text-input-max-lines-too-large" => RichTextInput("max_lines", SlackLimits.RichTextInputMaxLinesMax + 1),
            "multi-select-max-selected-items-too-small" => Typed("UserMultiSelectElement", "multi_users_select", "action_id", "a", "max_selected_items", SlackLimits.MultiSelectMaxSelectedItemsMin - 1),
            "conversation-filter-include-empty" => Case("ConversationFilter", Map("include", Items())),
            "conversation-filter-unknown-include" => Case("ConversationFilter", Map("include", Items("channel"))),
            "workflow-button-missing-action-id" => Typed("WorkflowButtonElement", "workflow_button", "text", Plain("Run"), "workflow", Workflow()),
            "number-input-missing-decimal-flag" => Typed("NumberInput", "number_input", "action_id", "a"),
            "slack-icon-missing-name" => Typed("SlackIcon", "icon"),
            "slack-file-id-malformed" => Case("SlackFile", Map("id", "F0123456")),
            "image-element-url-too-long" => Typed("ImageElement", "image", "image_url", Repeated("x", SlackLimits.ImageElementImageUrlMaxLength + 1), "alt_text", "Alt"),
            "image-element-alt-text-too-long" => Typed("ImageElement", "image", "image_url", "https://example.com/image.png", "alt_text", Repeated("x", SlackLimits.ImageElementAltTextMaxLength + 1)),
            "image-block-title-too-long" => Typed("ImageBlock", "image", "image_url", "https://example.com/image.png", "alt_text", "Alt", "title", Plain(Repeated("x", SlackLimits.ImageTitleMaxLength + 1))),
            "image-block-url-and-slack-file" => Typed("ImageBlock", "image", "image_url", "https://example.com/image.png", "slack_file", Map("id", "F0123ABC456"), "alt_text", "Alt"),
            "image-block-missing-source" => Typed("ImageBlock", "image", "alt_text", "Alt"),
            "container-no-child-blocks" => Typed("ContainerBlock", "container", "title", Plain("Container"), "child_blocks", Items()),
            "table-too-many-column-settings" => Typed("TableBlock", "table", "rows", Items(Items(RawText("A"))), "column_settings", Copies(SlackLimits.TableColumnSettingsMaxItems + 1, index => null)),
            "data-table-row-header-index-negative" => DataTable(ValidRows(), "Names", "row_header_column_index", SlackLimits.DataTableRowHeaderColumnIndexMin - 1),
            "data-table-total-content-too-long" => TwoDataTablesOverTheMessageTotal(),
            "markdown-total-too-long" => TwoMarkdownBlocksOverTheMessageTotal(),
            "plan-missing-tasks" => Typed("PlanBlock", "plan", "title", "Plan"),
            "plan-too-many-tasks" => Typed("PlanBlock", "plan", "title", "Plan", "tasks", Copies(SlackLimits.PlanTasksMaxItems + 1, index => PlanTask("task_" + index))),
            "plan-duplicate-task-ids" => Typed("PlanBlock", "plan", "title", "Plan", "tasks", Items(PlanTask("task"), PlanTask("task"))),
            "task-card-missing-status" => Typed("TaskCardBlock", "task_card", "task_id", "task", "title", "Task"),
            "task-card-pending-status" => Case("Message", Map("channel", "C123", "blocks", Items(Obj("task_card", "task_id", "task", "title", "Task", "status", "pending")))),
            "rich-text-list-indent-negative" => RichTextList("indent", SlackLimits.RichTextListIndentMin - 1),
            "rich-text-list-indent-too-large" => RichTextList("indent", SlackLimits.RichTextListIndentMax + 1),
            "rich-text-list-offset-negative" => RichTextList("offset", SlackLimits.RichTextListOffsetMin - 1),
            "rich-text-list-border-negative" => RichTextList("border", SlackLimits.RichTextListBorderMin - 1),
            "rich-text-list-border-too-large" => RichTextList("border", SlackLimits.RichTextListBorderMax + 1),
            "rich-text-quote-border-negative" => RichTextContainer("RichTextQuote", "rich_text_quote", SlackLimits.RichTextQuoteBorderMin - 1),
            "rich-text-quote-border-too-large" => RichTextContainer("RichTextQuote", "rich_text_quote", SlackLimits.RichTextQuoteBorderMax + 1),
            "rich-text-preformatted-border-negative" => RichTextContainer("RichTextCodeBlock", "rich_text_preformatted", SlackLimits.RichTextPreformattedBorderMin - 1),
            "rich-text-preformatted-border-too-large" => RichTextContainer("RichTextCodeBlock", "rich_text_preformatted", SlackLimits.RichTextPreformattedBorderMax + 1),
            "video-thumbnail-url-too-long" => InvalidVideo("thumbnail_url", Repeated("x", SlackLimits.VideoThumbnailUrlMaxLength + 1)),
            "video-url-too-long" => InvalidVideo("video_url", Repeated("x", SlackLimits.VideoVideoUrlMaxLength + 1)),
            "video-title-url-too-long" => InvalidVideo("title_url", Repeated("x", SlackLimits.VideoTitleUrlMaxLength + 1)),
            "video-provider-icon-url-too-long" => InvalidVideo("provider_icon_url", Repeated("x", SlackLimits.VideoProviderIconUrlMaxLength + 1)),
            "view-external-id-too-long" => Typed("HomeTab", "home", "blocks", Items(Divider()), "external_id", Repeated("x", SlackLimits.ViewExternalIdMaxLength + 1)),
            "attachment-missing-blocks" => Case("Attachment", Map("fallback", "Summary")),
            _ => throw new InvalidOperationException("No C# invalid construction registered for " + id),
        };

    private static JsonNode? ToNode(object? value) => value switch
    {
        null => null,
        string text => JsonValue.Create(text),
        bool flag => JsonValue.Create(flag),
        int number => JsonValue.Create(number),
        double number => JsonValue.Create(number),
        Dictionary<string, object?> map => new JsonObject(map.Select(entry => KeyValuePair.Create(entry.Key, ToNode(entry.Value)))),
        IEnumerable<object?> items => new JsonArray(items.Select(ToNode).ToArray()),
        _ => throw new InvalidOperationException("Unsupported test value " + value.GetType()),
    };

    private static Invalid HomeCharts(bool nested)
    {
        var chart = Obj("data_visualization", "title", "Chart", "chart", Obj("pie", "segments", Items(Segment("A", 1))));
        var last = nested ? Obj("layout", "label", "Layout", "rows", Items(Map("items", Items(Map("block", chart))))) : chart;
        return Case("HomeTabView", Map("type", "home", "blocks", Items(chart, chart, chart, chart, chart, chart, last)));
    }

    private static Invalid Case(string name, Dictionary<string, object?> value) => new(name, value);

    private static Invalid Typed(string name, string type, params object?[] fields) => Case(name, Obj(type, fields));

    private static Invalid Confirmation(string title, string text, string confirm, string deny) =>
        Case("Confirmation", Map("title", Plain(title), "text", Mrkdwn(text), "confirm", Plain(confirm), "deny", Plain(deny)));

    private static Invalid OptionGroup(string label, List<object?> options) =>
        Case("OptionGroup", Map("label", Plain(label), "options", options));

    private static Invalid InvalidVideo(string field, object value)
    {
        var video = ValidVideo();
        video[field] = value;
        return Case("VideoBlock", video);
    }

    private static Invalid RichTextInput(string field, int value) =>
        Typed("RichTextInputElement", "rich_text_input", "action_id", "a", field, value);

    private static Invalid RichTextList(string field, int value) =>
        Typed("RichTextList", "rich_text_list", "style", "bullet", "elements", Items(Obj("rich_text_section", "elements", Items(RichText("Item")))), field, value);

    private static Invalid RichTextContainer(string name, string type, int border) =>
        Typed(name, type, "elements", Items(RichText("Text")), "border", border);

    /// <summary>Two data tables each within the per-table limit whose cells together exceed the message total.</summary>
    private static Invalid TwoDataTablesOverTheMessageTotal()
    {
        var each = (SlackLimits.DataTableTotalContentMaxLength / 2) + 1;
        var table = Obj("data_table", "rows", Items(Items(RawText("Name")), Items(RawText(Repeated("x", each - 4)))), "caption", "Names");
        return Case("Message", Map("channel", "C123", "blocks", Items(table, table)));
    }

    /// <summary>Two markdown blocks each within the per-block limit that together exceed the message total.</summary>
    private static Invalid TwoMarkdownBlocksOverTheMessageTotal()
    {
        var markdown = Obj("markdown", "text", Repeated("x", (SlackLimits.MarkdownTotalTextMaxLength / 2) + 1));
        return Case("Message", Map("channel", "C123", "blocks", Items(markdown, markdown)));
    }

    private static Dictionary<string, object?> RichText(string value) => Obj("text", "text", value);

    private static Dictionary<string, object?> PlanTask(string id) => Map("task_id", id, "title", "Task", "status", "complete");

    private static Invalid DataTable(List<object?> rows, string caption, params object?[] fields)
    {
        var value = Obj("data_table", "rows", rows, "caption", caption);
        Put(value, fields);
        return Case("DataTableBlock", value);
    }

    private static Dictionary<string, object?> ValidVideo() =>
        Obj("video", "alt_text", "Video", "thumbnail_url", "https://example.com/thumbnail.png", "title", Plain("Title"), "video_url", "https://example.com/video.mp4");

    private static Dictionary<string, object?> Option(string text, string value) => Map("text", Plain(text), "value", value);

    private static Dictionary<string, object?> Feedback(string text, string value) => Map("text", Plain(text), "value", value);

    private static Dictionary<string, object?> Button() => Obj("button", "text", Plain("A"), "action_id", "a");

    private static Dictionary<string, object?> IconButton() => Obj("icon_button", "text", Plain("Delete"), "icon", "trash");

    private static Dictionary<string, object?> Workflow() => Map("trigger", Map("url", "https://slack.com/shortcuts/Ft0/abc"));

    private static Dictionary<string, object?> InputElement() => Obj("plain_text_input", "action_id", "a");

    private static Dictionary<string, object?> InputBlock() => Obj("input", "label", Plain("Name"), "element", InputElement());

    private static Dictionary<string, object?> Divider() => Obj("divider");

    private static Dictionary<string, object?> Card() => Obj("card", "title", Plain("Card"));

    private static Dictionary<string, object?> RawText(string value) => Obj("raw_text", "text", value);

    private static List<object?> ValidRows() => Items(Items(RawText("Name")), Items(RawText("Alice")));

    private static Dictionary<string, object?> Segment(string label, double value) => Map("label", label, "value", value);

    private static Dictionary<string, object?> Point(string label, double value) => Map("label", label, "value", value);

    private static Dictionary<string, object?> Series(string name, params object?[] points) => Map("name", name, "data", Items(points));

    private static Dictionary<string, object?> Axis(params string[] categories) => Map("categories", Items(categories));

    private static Dictionary<string, object?> Plain(string value) => TextObject("plain_text", value);

    private static Dictionary<string, object?> Mrkdwn(string value) => TextObject("mrkdwn", value);

    private static Dictionary<string, object?> TextObject(string type, string value) => Obj(type, "text", value);

    private static Dictionary<string, object?> Obj(string type, params object?[] fields)
    {
        var result = new Dictionary<string, object?>(StringComparer.Ordinal);
        if (type.Length > 0)
        {
            result["type"] = type;
        }

        Put(result, fields);
        return result;
    }

    private static Dictionary<string, object?> Map(params object?[] fields) => Obj(string.Empty, fields);

    private static void Put(Dictionary<string, object?> target, object?[] fields)
    {
        if (fields.Length % 2 != 0)
        {
            throw new ArgumentException("fields must be key/value pairs");
        }

        for (var index = 0; index < fields.Length; index += 2)
        {
            target[(string)fields[index]!] = fields[index + 1];
        }
    }

    private static List<object?> Items(params object?[] items) => [.. items];

    private static List<object?> Copies(int count, Func<int, object?> factory) => Enumerable.Range(0, count).Select(factory).ToList();

    private static string Repeated(string value, int count) => string.Concat(Enumerable.Repeat(value, count));

    private sealed record Invalid(string Name, Dictionary<string, object?> Value);
}
