package slackblocks_test

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
)

type invalidManifest struct {
	SpecVersion string `json:"spec_version"`
	Cases       []struct {
		ID       string                    `json:"id"`
		Category slackblocks.ErrorCategory `json:"category"`
	} `json:"cases"`
}

func TestSharedInvalidFixtures(t *testing.T) {
	data, err := os.ReadFile(filepath.Join("..", "spec", "fixtures", "invalid", "manifest.json"))
	if err != nil {
		t.Fatal(err)
	}
	var manifest invalidManifest
	if err := json.Unmarshal(data, &manifest); err != nil {
		t.Fatal(err)
	}
	if manifest.SpecVersion != slackblocks.SpecVersion {
		t.Fatalf("spec version = %q, want %q", slackblocks.SpecVersion, manifest.SpecVersion)
	}
	if len(manifest.Cases) == 0 {
		t.Fatal("invalid case manifest must not be empty")
	}

	for _, testCase := range manifest.Cases {
		testCase := testCase
		t.Run(testCase.ID, func(t *testing.T) {
			err := invalidConstruction(testCase.ID)
			if err == nil {
				t.Fatal("construction did not fail")
			}
			var validation *slackblocks.ValidationError
			if !errors.As(err, &validation) {
				t.Fatalf("expected ValidationError, got %T: %v", err, err)
			}
			if validation.Category != testCase.Category {
				t.Fatalf("expected %s, got %s: %v", testCase.Category, validation.Category, err)
			}
		})
	}
}

func buildError(builder slackblocks.Buildable) error { _, err := builder.Build(); return err }
func repeated(value string, count int) string        { return strings.Repeat(value, count) }
func choice() *slackblocks.OptionBuilder             { return slackblocks.NewOption().Text("A").Value("a") }
func feedbackChoice() *slackblocks.FeedbackButtonBuilder {
	return slackblocks.NewFeedbackButton().Text("Good").Value("good")
}
func validCard() *slackblocks.CardBlockBuilder         { return slackblocks.NewCardBlock().Title("Card") }
func rawText(value string) *slackblocks.RawTextBuilder { return slackblocks.NewRawText().Text(value) }
func validRows() [][]slackblocks.DataTableCell {
	return [][]slackblocks.DataTableCell{{rawText("Name")}, {rawText("Alice")}}
}
func validAxis() *slackblocks.AxisConfigBuilder { return slackblocks.NewAxisConfig().Categories("A") }
func validSeries(name string) *slackblocks.DataSeriesBuilder {
	return slackblocks.NewDataSeries().Name(name).Data(slackblocks.NewDataPoint().Label("A").Value(1))
}
func validVideo() *slackblocks.VideoBlockBuilder {
	return slackblocks.NewVideoBlock().AltText("Video").ThumbnailURL("https://example.com/thumbnail.png").Title("Title").VideoURL("https://example.com/video.mp4")
}
func validWorkflow() *slackblocks.WorkflowBuilder {
	return slackblocks.NewWorkflow().Trigger(slackblocks.NewTrigger().URL("https://slack.com/shortcuts/Ft0123/abc"))
}
func validImageURL() string { return "https://example.com/image.png" }
func validTask(id string) *slackblocks.TaskCardBlockBuilder {
	return slackblocks.NewTaskCardBlock().TaskID(id).Title("Task").Status(slackblocks.TaskStatusComplete)
}
func richTextRun() *slackblocks.RichTextBuilder { return slackblocks.NewRichText().Text("text") }
func validList() *slackblocks.RichTextListBuilder {
	return slackblocks.NewRichTextList().Style(slackblocks.RichTextListStyleBullet).Elements(slackblocks.NewRichTextSection().Elements(richTextRun()))
}

// halfAndOne builds a block list whose shared total is one character over maximum, with each
// block individually valid.
func halfAndOne(maximum int) int { return maximum/2 + 1 }

func copies[T any](count int, factory func(int) T) []T {
	values := make([]T, count)
	for index := range values {
		values[index] = factory(index)
	}
	return values
}

func invalidConstruction(id string) error {
	switch id {
	case "rich-text-color-value-empty":
		return buildError(slackblocks.NewRichTextColor().Value(""))
	case "rich-text-color-preformatted":
		return buildError(slackblocks.NewRichTextCodeBlock().Elements([]slackblocks.RichTextSectionElement{slackblocks.NewRichTextColor().Value("#aBc")}...))
	case "rich-text-file-file-id-empty":
		return buildError(slackblocks.NewRichTextFile().FileID(""))
	case "rich-text-file-preformatted":
		return buildError(slackblocks.NewRichTextCodeBlock().Elements([]slackblocks.RichTextSectionElement{slackblocks.NewRichTextFile().FileID("F12345678")}...))
	case "rich-text-canvas-message-unfurl-root-message-ts-empty":
		return buildError(slackblocks.NewRichTextCanvasMessageUnfurl().RootMessageTS("").RootMessageChannel("C12345678"))
	case "rich-text-canvas-message-unfurl-root-message-channel-empty":
		return buildError(slackblocks.NewRichTextCanvasMessageUnfurl().RootMessageTS("1797026400.123456").RootMessageChannel(""))
	case "rich-text-canvas-message-unfurl-preformatted":
		return buildError(slackblocks.NewRichTextCodeBlock().Elements([]slackblocks.RichTextSectionElement{slackblocks.NewRichTextCanvasMessageUnfurl().RootMessageTS("1797026400.123456").RootMessageChannel("C12345678")}...))
	case "rich-text-file-text-empty":
		return buildError(slackblocks.NewRichTextFile().FileID("F12345678").Text(""))
	case "rich-text-citation-file-id-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewFileCitationDetails().FileID("").Descriptor("Brief")))
	case "rich-text-citation-descriptor-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewFileCitationDetails().FileID("F12345678").Descriptor("")))
	case "rich-text-citation-app-name-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewExternalCitationDetails().AppName("").AppIconURL("https://example.com/icon.png")))
	case "rich-text-citation-app-icon-url-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewExternalCitationDetails().AppName("Docs").AppIconURL("")))
	case "rich-text-citation-display-name-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewWebCitationDetails().DisplayName("").Title("Guide").Snippet("Read the guide")))
	case "rich-text-citation-title-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewWebCitationDetails().DisplayName("Slack").Title("").Snippet("Read the guide")))
	case "rich-text-citation-snippet-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewWebCitationDetails().DisplayName("Slack").Title("Guide").Snippet("")))
	case "rich-text-citation-url-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("").Text("Developer documentation").Details(slackblocks.NewWebCitationDetails().DisplayName("Slack").Title("Guide").Snippet("Read the guide")))
	case "rich-text-citation-text-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("").Details(slackblocks.NewWebCitationDetails().DisplayName("Slack").Title("Guide").Snippet("Read the guide")))
	case "rich-text-citation-channel-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewMessageCitationDetails().Channel("").MessageTS("1701000042.010000")))
	case "rich-text-citation-message-ts-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewMessageCitationDetails().Channel("C12345678").MessageTS("")))
	case "rich-text-citation-memory-id-empty":
		return buildError(slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewMemoryCitationDetails().MemoryID("")))
	case "rich-text-file-url-empty":
		return buildError(slackblocks.NewRichTextFile().FileID("F12345678").URL(""))

	case "rich-text-date-format-empty":
		return buildError(slackblocks.NewRichTextDate().Timestamp(0).Format(""))
	case "rich-text-date-timezone-empty":
		return buildError(slackblocks.NewRichTextDate().Timestamp(0).Format("{date_short}").Timezone(""))
	case "rich-text-date-url-empty":
		return buildError(slackblocks.NewRichTextDate().Timestamp(0).Format("{date_short}").URL(""))
	case "rich-text-date-fallback-empty":
		return buildError(slackblocks.NewRichTextDate().Timestamp(0).Format("{date_short}").Fallback(""))
	case "rich-text-date-preformatted":
		return buildError(slackblocks.NewRichTextCodeBlock().Elements([]slackblocks.RichTextSectionElement{slackblocks.NewRichTextDate().Timestamp(0).Format("{date_short}")}...))

	case "auth-provider-value-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false))
	case "auth-provider-value-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value(strings.Repeat("😀", 151)).NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false))
	case "auth-provider-name-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("")).IsConnected(false))
	case "auth-provider-name-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text(strings.Repeat("😀", 76))).IsConnected(false))
	case "auth-provider-description-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DescriptionObject(slackblocks.NewPlainText().Text("")))
	case "auth-provider-description-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DescriptionObject(slackblocks.NewPlainText().Text(strings.Repeat("😀", 151))))
	case "auth-provider-connected-identity-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).ConnectedIdentityObject(slackblocks.NewPlainText().Text("")))
	case "auth-provider-connected-identity-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).ConnectedIdentityObject(slackblocks.NewPlainText().Text(strings.Repeat("😀", 76))))
	case "auth-provider-connected-context-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).ConnectedContextObject(slackblocks.NewPlainText().Text("")))
	case "auth-provider-connected-context-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).ConnectedContextObject(slackblocks.NewPlainText().Text(strings.Repeat("😀", 76))))
	case "auth-provider-icon-url-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).IconURL(""))
	case "auth-provider-icon-url-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).IconURL("https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"))
	case "auth-provider-icon-url-http":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).IconURL("http://example.com/connect"))
	case "auth-provider-icon-url-userinfo":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).IconURL("https://user@example.com"))
	case "auth-provider-icon-url-control":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).IconURL("https://example.com/\n"))
	case "auth-provider-icon-url-no-host":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).IconURL("https:///connect"))
	case "auth-provider-auth-url-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).AuthURL(""))
	case "auth-provider-auth-url-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).AuthURL("https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"))
	case "auth-provider-auth-url-http":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).AuthURL("http://example.com/connect"))
	case "auth-provider-auth-url-userinfo":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).AuthURL("https://user@example.com"))
	case "auth-provider-auth-url-control":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).AuthURL("https://example.com/\n"))
	case "auth-provider-auth-url-no-host":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).AuthURL("https:///connect"))
	case "auth-provider-disconnect-url-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DisconnectURL(""))
	case "auth-provider-disconnect-url-too-long":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DisconnectURL("https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"))
	case "auth-provider-disconnect-url-http":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DisconnectURL("http://example.com/connect"))
	case "auth-provider-disconnect-url-userinfo":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DisconnectURL("https://user@example.com"))
	case "auth-provider-disconnect-url-control":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DisconnectURL("https://example.com/\n"))
	case "auth-provider-disconnect-url-no-host":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).DisconnectURL("https:///connect"))
	case "auth-provider-icon-loopback":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).IconURL("http://localhost/icon"))
	case "auth-provider-localhost-prefix":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).AuthURL("http://localhost.evil.example/"))
	case "auth-provider-fallback-empty":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).Fallback([]slackblocks.AuthProviderFallback{}...))
	case "auth-provider-reserved-connect":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).Accessory(slackblocks.NewOverflow().ActionID("auth_provider_connect").Options([]*slackblocks.OptionBuilder{slackblocks.NewOption().TextObject(slackblocks.NewPlainText().Text("Account")).Value("account"), slackblocks.NewOption().TextObject(slackblocks.NewPlainText().Text("Settings")).Value("settings")}...)))
	case "auth-provider-reserved-disconnect":
		return buildError(slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false).Accessory(slackblocks.NewOverflow().ActionID("auth_provider_disconnect").Options([]*slackblocks.OptionBuilder{slackblocks.NewOption().TextObject(slackblocks.NewPlainText().Text("Account")).Value("account"), slackblocks.NewOption().TextObject(slackblocks.NewPlainText().Text("Settings")).Value("settings")}...)))
	case "auth-provider-message-surface":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks([]slackblocks.Block{slackblocks.NewAuthProviderBlock().Value("github").NameObject(slackblocks.NewPlainText().Text("GitHub")).IsConnected(false)}...))

	case "channel-tab-id-empty":
		return buildError(slackblocks.NewRichTextChannel().ChannelID("C0261C65XNY").TabID(""))
	case "home-invalid-block-surface":
		return buildError(slackblocks.NewHomeTab().Blocks([]slackblocks.Block{slackblocks.NewFileBlock().ExternalID("synthetic").Source("remote")}...))
	case "modal-invalid-block-surface":
		return buildError(slackblocks.NewModal().Title("Surface updates").Blocks([]slackblocks.Block{slackblocks.NewFileBlock().ExternalID("synthetic").Source("remote")}...))
	case "layout-home-file":
		return buildError(slackblocks.NewHomeTab().Blocks([]slackblocks.Block{slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewFileBlock().ExternalID("synthetic").Source("remote"))}...)}...).BlockID("layout")}...))
	case "home-markdown-total-too-long":
		return buildError(slackblocks.NewHomeTab().Blocks([]slackblocks.Block{slackblocks.NewMarkdownBlock().Text(strings.Repeat("😀", 6000)).BlockID("first"), slackblocks.NewMarkdownBlock().Text(strings.Repeat("😀", 6001)).BlockID("second")}...))
	case "modal-markdown-total-too-long":
		return buildError(slackblocks.NewModal().Title("Surface updates").Blocks([]slackblocks.Block{slackblocks.NewMarkdownBlock().Text(strings.Repeat("😀", 6000)).BlockID("first"), slackblocks.NewMarkdownBlock().Text(strings.Repeat("😀", 6001)).BlockID("second")}...))

	case "layout-chart-three-items":
		return buildError(slackblocks.NewLayoutRow().Items(
			slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock()),
			slackblocks.NewLayoutItem().Block(slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments(slackblocks.NewChartSegment().Label("One").Value(1)))),
			slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock()),
		))
	case "layout-nested-table-total":
		nested := func() slackblocks.Block {
			return slackblocks.NewLayoutBlock().Label("Layout").Rows(slackblocks.NewLayoutRow().Items(slackblocks.NewLayoutItem().Block(
				slackblocks.NewDataTableBlock().Caption("Data").Rows([]slackblocks.DataTableCell{rawText("H")}, []slackblocks.DataTableCell{rawText(strings.Repeat("x", 10000))}),
			)))
		}
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(slackblocks.NewContainerBlock().Title("Group").ChildBlocks(nested(), nested())))

	case "layout-message-budget":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(copies(51, func(int) slackblocks.Block {
			return slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...)
		})...))
	case "layout-view-budget":
		return buildError(slackblocks.NewHomeTab().Blocks(copies(101, func(int) slackblocks.Block {
			return slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...)
		})...))
	case "layout-label-empty":
		return buildError(slackblocks.NewLayoutBlock().Label("").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...))
	case "layout-label-too-long":
		return buildError(slackblocks.NewLayoutBlock().Label(strings.Repeat("😀", 151)).Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...))
	case "layout-rows-empty":
		return buildError(slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{}...))
	case "layout-too-many-rows":
		return buildError(slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...), slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...), slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...), slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...), slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...), slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...))
	case "layout-items-empty":
		return buildError(slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{}...))
	case "layout-too-many-items":
		return buildError(slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock()), slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock()), slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock()), slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...))
	case "layout-markdown-child":
		return buildError(slackblocks.NewLayoutItem().Set("block", slackblocks.NewMarkdownBlock().Text("No")))
	case "layout-direct-child":
		return buildError(slackblocks.NewLayoutItem().Set("block", slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...)))
	case "layout-fallback-actions":
		return buildError(slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...).Set("fallback", []any{slackblocks.NewActionsBlock().Elements([]slackblocks.Element{slackblocks.NewButton().Text("Go")}...)}))
	case "layout-wide-siblings":
		return buildError(slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewCarouselBlock().Elements([]*slackblocks.CardBlockBuilder{slackblocks.NewCardBlock().Title("Card")}...)), slackblocks.NewLayoutItem().Block(slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments([]*slackblocks.ChartSegmentBuilder{slackblocks.NewChartSegment().Label("One").Value(1)}...)))}...))
	case "layout-chart-half":
		return buildError(slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments([]*slackblocks.ChartSegmentBuilder{slackblocks.NewChartSegment().Label("One").Value(1)}...))), slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...))
	case "layout-depth-three":
		return buildError(slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewContainerBlock().Title("Container").ChildBlocks([]slackblocks.Block{slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDividerBlock())}...)}...)}...))}...)}...))
	case "layout-message-alert":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks([]slackblocks.Block{slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewAlertBlock().Text("Modal only"))}...)}...)}...))
	case "layout-modal-input-submit":
		return buildError(slackblocks.NewModal().Title("Input").Blocks([]slackblocks.Block{slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewInputBlock().Label("Name").Element(slackblocks.NewPlainTextInput().ActionID("name")))}...)}...)}...))
	case "layout-three-charts":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks([]slackblocks.Block{slackblocks.NewLayoutBlock().Label("Layout").Rows([]*slackblocks.LayoutRowBuilder{slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments([]*slackblocks.ChartSegmentBuilder{slackblocks.NewChartSegment().Label("One").Value(1)}...)))}...), slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments([]*slackblocks.ChartSegmentBuilder{slackblocks.NewChartSegment().Label("One").Value(1)}...)))}...), slackblocks.NewLayoutRow().Items([]*slackblocks.LayoutItemBuilder{slackblocks.NewLayoutItem().Block(slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments([]*slackblocks.ChartSegmentBuilder{slackblocks.NewChartSegment().Label("One").Value(1)}...)))}...)}...)}...))

	case "raw-number-empty-text":
		return buildError(slackblocks.NewRawNumber().Value(0).Text(""))
	case "text-empty":
		return buildError(slackblocks.NewPlainText().Text(""))
	case "text-too-long":
		return buildError(slackblocks.NewPlainText().Text(repeated("x", 3001)))
	case "disabled-reason-missing-flag":
		return buildError(slackblocks.NewButton().Text("Approve").DisabledReason("Pending"))
	case "disabled-reason-false":
		return buildError(slackblocks.NewButton().Text("Approve").Disabled(false).DisabledReason("Pending"))
	case "disabled-reason-too-long":
		return buildError(slackblocks.NewButton().Text("Approve").Disabled(true).DisabledReason(strings.Repeat("😀", 151)))
	case "button-agent-prompt-too-long":
		return buildError(slackblocks.NewButton().Text("A").AgentPrompt(strings.Repeat("😀", 4001)))
	case "button-agent-prompt-display-without-prompt":
		return buildError(slackblocks.NewButton().Text("A").AgentPromptDisplay(""))
	case "button-action-id-too-long":
		return buildError(slackblocks.NewButton().Text("A").ActionID(repeated("x", 256)))
	case "button-text-too-long":
		return buildError(slackblocks.NewButton().Text(repeated("x", 76)).ActionID("a"))
	case "button-url-too-long":
		return buildError(slackblocks.NewButton().Text("A").ActionID("a").URL(repeated("x", 3001)))
	case "button-value-too-long":
		return buildError(slackblocks.NewButton().Text("A").ActionID("a").Value(repeated("x", 2001)))
	case "confirmation-title-too-long":
		return buildError(slackblocks.NewConfirmation().Title(repeated("x", 101)).Text("Text").Confirm("Yes").Deny("No"))
	case "confirmation-text-too-long":
		return buildError(slackblocks.NewConfirmation().Title("Title").Text(repeated("x", 301)).Confirm("Yes").Deny("No"))
	case "confirmation-confirm-too-long":
		return buildError(slackblocks.NewConfirmation().Title("Title").Text("Text").Confirm(repeated("x", 31)).Deny("No"))
	case "confirmation-deny-too-long":
		return buildError(slackblocks.NewConfirmation().Title("Title").Text("Text").Confirm("Yes").Deny(repeated("x", 31)))
	case "option-text-too-long":
		return buildError(slackblocks.NewOption().Text(repeated("x", 76)).Value("a"))
	case "option-value-too-long":
		return buildError(slackblocks.NewOption().Text("A").Value(repeated("x", 151)))
	case "option-url-too-long":
		return buildError(slackblocks.NewOption().Text("A").Value("a").URL(repeated("🙂", 3001)))
	case "option-description-too-long":
		return buildError(slackblocks.NewStaticSelect().ActionID("a").Options(slackblocks.NewOption().Text("A").Value("a").Description(repeated("x", 76))))
	case "option-group-label-too-long":
		return buildError(slackblocks.NewOptionGroup().Label(repeated("x", 76)).Options(choice()))
	case "option-group-empty":
		return buildError(slackblocks.NewOptionGroup().Label("Group").Set("options", []any{}))
	case "option-group-too-many-options":
		return buildError(slackblocks.NewOptionGroup().Label("Group").Options(copies(101, func(int) *slackblocks.OptionBuilder { return choice() })...))
	case "select-placeholder-too-long":
		return buildError(slackblocks.NewStaticSelect().ActionID("a").Options(choice()).Placeholder(repeated("x", 151)))
	case "plain-text-input-placeholder-too-long":
		return buildError(slackblocks.NewPlainTextInput().ActionID("a").Placeholder(repeated("x", 151)))
	case "email-input-placeholder-too-long":
		return buildError(slackblocks.NewEmailInput().ActionID("a").Placeholder(repeated("x", 151)))
	case "url-input-placeholder-too-long":
		return buildError(slackblocks.NewURLInput().ActionID("a").Placeholder(repeated("x", 151)))
	case "number-input-placeholder-too-long":
		return buildError(slackblocks.NewNumberInput().ActionID("a").IsDecimalAllowed(false).Placeholder(repeated("x", 151)))
	case "date-picker-placeholder-too-long":
		return buildError(slackblocks.NewDatePicker().ActionID("a").Placeholder(repeated("x", 151)))
	case "time-picker-placeholder-too-long":
		return buildError(slackblocks.NewTimePicker().ActionID("a").Placeholder(repeated("x", 151)))
	case "rich-text-input-placeholder-too-long":
		return buildError(slackblocks.NewRichTextInput().ActionID("a").Placeholder(repeated("x", 151)))
	case "select-too-many-options":
		return buildError(slackblocks.NewStaticSelect().ActionID("a").Options(copies(101, func(int) *slackblocks.OptionBuilder { return choice() })...))
	case "select-too-many-option-groups":
		return buildError(slackblocks.NewStaticSelect().ActionID("a").OptionGroups(copies(101, func(int) *slackblocks.OptionGroupBuilder {
			return slackblocks.NewOptionGroup().Label("Group").Options(choice())
		})...))
	case "overflow-empty":
		return buildError(slackblocks.NewOverflow().ActionID("a").Set("options", []any{}))
	case "overflow-too-many-options":
		return buildError(slackblocks.NewOverflow().ActionID("a").Options(copies(6, func(int) *slackblocks.OptionBuilder { return choice() })...))
	case "checkboxes-empty":
		return buildError(slackblocks.NewCheckboxes().ActionID("a").Set("options", []any{}))
	case "checkboxes-too-many-options":
		return buildError(slackblocks.NewCheckboxes().ActionID("a").Options(copies(11, func(int) *slackblocks.OptionBuilder { return choice() })...))
	case "radio-buttons-empty":
		return buildError(slackblocks.NewRadioButtons().ActionID("a").Set("options", []any{}))
	case "radio-buttons-too-many-options":
		return buildError(slackblocks.NewRadioButtons().ActionID("a").Options(copies(11, func(int) *slackblocks.OptionBuilder { return choice() })...))
	case "table-too-many-rows":
		return buildError(slackblocks.NewTableBlock().Rows(copies(101, func(int) []slackblocks.TableCell { return []slackblocks.TableCell{rawText("A")} })...))
	case "table-too-many-columns":
		return buildError(slackblocks.NewTableBlock().Rows(copies(21, func(int) slackblocks.TableCell { return rawText("A") })))
	case "file-input-max-files-too-small":
		return buildError(slackblocks.NewFileInput().ActionID("a").MaxFiles(0))
	case "file-input-max-files-too-large":
		return buildError(slackblocks.NewFileInput().ActionID("a").MaxFiles(11))
	case "dispatch-action-no-triggers":
		return buildError(slackblocks.NewDispatchActionConfiguration().Set("trigger_actions_on", []any{}))
	case "dispatch-action-missing-triggers":
		return buildError(slackblocks.NewDispatchActionConfiguration())
	case "dispatch-action-too-many-triggers":
		return buildError(slackblocks.NewDispatchActionConfiguration().TriggerActionsOn("on_enter_pressed", "on_character_entered", "on_enter_pressed"))
	case "plain-text-input-max-length-too-large":
		return buildError(slackblocks.NewPlainTextInput().ActionID("a").MaxLength(3001))
	case "actions-too-many-elements":
		return buildError(slackblocks.NewActionsBlock().Elements(copies(26, func(int) slackblocks.Element { return slackblocks.NewButton().Text("A").ActionID("a") })...))
	case "context-too-many-elements":
		return buildError(slackblocks.NewContextBlock().Elements(copies(11, func(int) slackblocks.ContextElement { return slackblocks.NewMarkdown().Text("A") })...))
	case "header-text-too-long":
		return buildError(slackblocks.NewHeaderBlock().Text(repeated("x", 151)))
	case "image-url-too-long":
		return buildError(slackblocks.NewImageBlock().ImageURL(repeated("x", 3001)).AltText("Alt"))
	case "image-alt-text-too-long":
		return buildError(slackblocks.NewImageBlock().ImageURL("https://example.com/image.png").AltText(repeated("x", 2001)))
	case "input-label-too-long":
		return buildError(slackblocks.NewInputBlock().Label(repeated("x", 2001)).Element(slackblocks.NewPlainTextInput().ActionID("a")))
	case "input-hint-too-long":
		return buildError(slackblocks.NewInputBlock().Label("Label").Hint(repeated("x", 2001)).Element(slackblocks.NewPlainTextInput().ActionID("a")))
	case "markdown-too-long":
		return buildError(slackblocks.NewMarkdownBlock().Text(repeated("x", 12001)))
	case "section-text-too-long":
		return buildError(slackblocks.NewSectionBlock().Text(repeated("x", 3001)))
	case "section-too-many-fields":
		return buildError(slackblocks.NewSectionBlock().Fields(copies(11, func(int) string { return "x" })...))
	case "section-field-too-long":
		return buildError(slackblocks.NewSectionBlock().Fields(repeated("x", 2001)))
	case "video-alt-text-too-long":
		return buildError(validVideo().AltText(repeated("x", slackblocks.LimitVideoAltTextMaxLength+1)))
	case "video-title-too-long":
		return buildError(validVideo().Title(repeated("x", 201)))
	case "video-author-name-too-long":
		return buildError(validVideo().AuthorName(repeated("x", 51)))
	case "video-description-too-long":
		return buildError(validVideo().Description(repeated("x", 201)))
	case "video-provider-name-too-long":
		return buildError(validVideo().ProviderName(repeated("x", 51)))
	case "message-channel-empty":
		return buildError(slackblocks.NewMessage().Channel(""))
	case "message-too-many-blocks":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(copies(51, func(int) slackblocks.Block { return slackblocks.NewDividerBlock() })...))
	case "message-too-many-attachments":
		return buildError(slackblocks.NewMessage().Channel("C123").Attachments(copies(101, func(int) *slackblocks.AttachmentBuilder {
			return slackblocks.NewAttachment().Blocks(slackblocks.NewDividerBlock())
		})...))
	case "message-invalid-block-surface":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(slackblocks.NewAlertBlock().Text("Modal only")))
	case "modal-input-requires-submit":
		return buildError(slackblocks.NewModal().Title("Missing submit").Blocks(slackblocks.NewInputBlock().Label("Name").Element(slackblocks.NewPlainTextInput().ActionID("name"))))
	case "view-too-many-blocks":
		return buildError(slackblocks.NewHomeTab().Blocks(copies(101, func(int) slackblocks.Block { return slackblocks.NewDividerBlock() })...))
	case "view-private-metadata-too-long":
		return buildError(slackblocks.NewHomeTab().Blocks(slackblocks.NewDividerBlock()).PrivateMetadata(repeated("x", 3001)))
	case "view-callback-id-too-long":
		return buildError(slackblocks.NewHomeTab().Blocks(slackblocks.NewDividerBlock()).Set("callback_id", repeated("x", 256)))
	case "view-title-too-long":
		return buildError(slackblocks.NewModal().Title(repeated("x", 25)).Blocks(slackblocks.NewDividerBlock()))
	case "view-close-too-long":
		return buildError(slackblocks.NewModal().Title("Title").Close(repeated("x", 25)).Blocks(slackblocks.NewDividerBlock()))
	case "view-submit-too-long":
		return buildError(slackblocks.NewModal().Title("Title").Submit(repeated("x", 25)).Blocks(slackblocks.NewDividerBlock()))
	case "section-missing-content":
		return buildError(slackblocks.NewSectionBlock())
	case "section-empty-fields":
		return buildError(slackblocks.NewSectionBlock().Fields())
	case "static-select-options-and-groups":
		return buildError(slackblocks.NewStaticSelect().ActionID("a").Options(choice()).Set("option_groups", []any{slackblocks.Object{"label": slackblocks.NewPlainText().Text("A")}}))
	case "image-url-and-slack-file":
		return buildError(slackblocks.NewImageElement().AltText("image").ImageURL("https://example.com/image.png").SlackFile(slackblocks.NewSlackFile().SlackFileID("F0123ABC456")))
	case "number-bound-inverted-large-integer":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue("9007199254740993").MaxValue("9007199254740992"))
	case "number-bound-inverted-long-fraction":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue("0.10000000000000001").MaxValue("0.1"))
	case "number-bound-hex":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue("0x10"))
	case "number-bound-underscore":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue("1_000"))
	case "number-bound-leading-space":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue(" 1"))
	case "number-bound-trailing-space":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue("1 "))
	case "number-bound-nan":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue("NaN"))
	case "number-bound-infinity":
		return buildError(slackblocks.NewNumberInput().IsDecimalAllowed(true).MinValue("Infinity"))
	case "external-multi-focus-false":
		return buildError(slackblocks.NewExternalMultiSelect().FocusOnLoad(false))
	case "external-multi-focus-true":
		return buildError(slackblocks.NewExternalMultiSelect().FocusOnLoad(true))
	case "external-query-negative":
		return buildError(slackblocks.NewExternalSelect().MinQueryLength(-1))
	case "external-multi-query-negative":
		return buildError(slackblocks.NewExternalMultiSelect().MinQueryLength(-1))
	case "date-picker-invalid-format":
		return buildError(slackblocks.NewDatePicker().InitialDate("February 29, 2028"))
	case "time-picker-invalid-format":
		return buildError(slackblocks.NewTimePicker().InitialTime("9:00"))
	case "time-picker-invalid-range":
		return buildError(slackblocks.NewTimePicker().InitialTime("25:99"))
	case "static-select-empty-options":
		return buildError(slackblocks.NewStaticSelect().Options())
	case "static-multi-select-empty-options":
		return buildError(slackblocks.NewStaticMultiSelect().Options())
	case "static-select-empty-groups":
		return buildError(slackblocks.NewStaticSelect().OptionGroups())
	case "static-multi-select-empty-groups":
		return buildError(slackblocks.NewStaticMultiSelect().OptionGroups())
	case "plain-text-input-inverted-range":
		return buildError(slackblocks.NewPlainTextInput().MinLength(20).MaxLength(10))
	case "number-input-inverted-range":
		return buildError(slackblocks.NewNumberInput().ActionID("a").IsDecimalAllowed(true).MinValue(2).MaxValue(1))
	case "context-invalid-element":
		return buildError( // The typed API rejects a divider here at compile time; Set checks the runtime validator.
			slackblocks.NewContextBlock().Set("elements", []any{slackblocks.NewDividerBlock()}))
	case "input-invalid-element":
		return buildError( // The typed API rejects a button here at compile time; Set checks the runtime validator.
			slackblocks.NewInputBlock().Label("Label").Set("element", slackblocks.NewButton().Text("A").ActionID("a")))
	case "block-id-too-long":
		return buildError(slackblocks.NewDividerBlock().BlockID(repeated("x", 256)))
	case "button-accessibility-label-too-long":
		return buildError(slackblocks.NewButton().Text("A").ActionID("a").AccessibilityLabel(repeated("x", 76)))
	case "workflow-button-text-too-long":
		return buildError(slackblocks.NewWorkflowButton().Text(repeated("x", 76)).Workflow(validWorkflow()).ActionID("run"))
	case "workflow-button-accessibility-label-too-long":
		return buildError(slackblocks.NewWorkflowButton().Text("Run").Workflow(validWorkflow()).ActionID("run").AccessibilityLabel(repeated("x", 76)))
	case "alert-text-too-long":
		return buildError(slackblocks.NewAlertBlock().Text(repeated("x", 201)))
	case "card-title-too-long":
		return buildError(slackblocks.NewCardBlock().Title(repeated("x", 151)))
	case "card-subtitle-too-long":
		return buildError(slackblocks.NewCardBlock().Title("Card").Subtitle(repeated("x", 151)))
	case "card-body-too-long":
		return buildError(slackblocks.NewCardBlock().Body(repeated("x", 201)))
	case "card-too-many-actions":
		return buildError(slackblocks.NewCardBlock().Actions(copies(4, func(int) *slackblocks.ButtonBuilder { return slackblocks.NewButton().Text("A").ActionID("a") })...))
	case "card-subtext-too-long":
		return buildError(slackblocks.NewCardBlock().Title("Card").Subtext(repeated("x", 201)))
	case "carousel-empty":
		return buildError(slackblocks.NewCarouselBlock().Set("elements", []any{}))
	case "carousel-too-many-cards":
		return buildError(slackblocks.NewCarouselBlock().Elements(copies(11, func(int) *slackblocks.CardBlockBuilder { return validCard() })...))
	case "container-title-too-long":
		return buildError(slackblocks.NewContainerBlock().Title(repeated("x", 151)).ChildBlocks(slackblocks.NewDividerBlock()))
	case "container-subtitle-too-long":
		return buildError(slackblocks.NewContainerBlock().Title("Container").Subtitle(repeated("x", 151)).ChildBlocks(slackblocks.NewDividerBlock()))
	case "container-too-many-child-blocks":
		return buildError(slackblocks.NewContainerBlock().Title("Container").ChildBlocks(copies(11, func(int) slackblocks.Block { return slackblocks.NewDividerBlock() })...))
	case "context-actions-too-many-elements":
		return buildError(slackblocks.NewContextActionsBlock().Elements(copies(6, func(int) slackblocks.ContextActionsElement { return slackblocks.NewIconButton().Text("Delete") })...))
	case "feedback-button-text-too-long":
		return buildError(slackblocks.NewFeedbackButtons().PositiveButton(slackblocks.NewFeedbackButton().Text(repeated("x", 76)).Value("good")).NegativeButton(feedbackChoice()))
	case "feedback-button-value-too-long":
		return buildError(slackblocks.NewFeedbackButtons().PositiveButton(slackblocks.NewFeedbackButton().Text("Good").Value(repeated("x", 2001))).NegativeButton(feedbackChoice()))
	case "feedback-button-accessibility-label-too-long":
		return buildError(slackblocks.NewFeedbackButtons().PositiveButton(slackblocks.NewFeedbackButton().Text("Good").Value("good").AccessibilityLabel(repeated("x", 76))).NegativeButton(feedbackChoice()))
	case "icon-button-too-many-visible-users":
		return buildError(slackblocks.NewIconButton().Text("Delete").VisibleToUserIDs(copiesStrings(11)...))
	case "icon-button-value-too-long":
		return buildError(slackblocks.NewIconButton().Text("Delete").Value(repeated("x", 2001)))
	case "icon-button-accessibility-label-too-long":
		return buildError(slackblocks.NewIconButton().Text("Delete").AccessibilityLabel(repeated("x", 76)))
	case "data-table-too-few-rows":
		return buildError(slackblocks.NewDataTableBlock().Rows([]slackblocks.DataTableCell{rawText("Name")}).Caption("Names"))
	case "data-table-too-many-rows":
		return buildError(slackblocks.NewDataTableBlock().Rows(copies(202, func(int) []slackblocks.DataTableCell { return []slackblocks.DataTableCell{rawText("A")} })...).Caption("Names"))
	case "data-table-too-few-columns":
		return buildError(slackblocks.NewDataTableBlock().Rows([]slackblocks.DataTableCell{}, []slackblocks.DataTableCell{}).Caption("Empty"))
	case "data-table-too-many-columns":
		return buildError(slackblocks.NewDataTableBlock().Rows(copies(2, func(int) []slackblocks.DataTableCell {
			return copies(21, func(int) slackblocks.DataTableCell { return rawText("A") })
		})...).Caption("Wide"))
	case "data-table-page-size-too-small":
		return buildError(slackblocks.NewDataTableBlock().Rows(validRows()...).Caption("Names").PageSize(0))
	case "data-table-page-size-too-large":
		return buildError(slackblocks.NewDataTableBlock().Rows(validRows()...).Caption("Names").PageSize(101))
	case "data-table-cell-text-empty":
		return buildError(slackblocks.NewDataTableBlock().Rows([]slackblocks.DataTableCell{rawText("Name")}, []slackblocks.DataTableCell{rawText("")}).Caption("Names"))
	case "table-layout-fallback-total-too-long":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(slackblocks.NewLayoutBlock().Label("Table").Rows(slackblocks.NewLayoutRow().Items(slackblocks.NewLayoutItem().Block(slackblocks.NewTableBlock().Rows([]slackblocks.TableCell{rawText(repeated("😀", 5000))})))).Fallback(slackblocks.NewTableBlock().Rows([]slackblocks.TableCell{rawText(repeated("😀", 5001))}))))
	case "table-content-too-long":
		return buildError(slackblocks.NewTableBlock().Rows([]slackblocks.TableCell{slackblocks.NewRawNumber().Value(1).Text(repeated("😀", 10001))}))
	case "table-total-content-too-long":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(slackblocks.NewTableBlock().Rows([]slackblocks.TableCell{rawText(repeated("😀", 5000))}), slackblocks.NewTableBlock().Rows([]slackblocks.TableCell{slackblocks.NewRawNumber().Value(1).Text(repeated("😀", 5001))})))
	case "data-table-content-too-long":
		return buildError(slackblocks.NewDataTableBlock().Rows([]slackblocks.DataTableCell{rawText("Name")}, []slackblocks.DataTableCell{rawText(repeated("x", 20000))}).Caption("Names"))
	case "home-seven-charts", "home-layout-seventh-chart":
		chart := slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments(slackblocks.NewChartSegment().Label("A").Value(1)))
		var last slackblocks.Block = chart
		if id == "home-layout-seventh-chart" {
			last = slackblocks.NewLayoutBlock().Label("Layout").Rows(slackblocks.NewLayoutRow().Items(slackblocks.NewLayoutItem().Block(chart)))
		}
		return buildError(slackblocks.NewHomeTab().Blocks(chart, chart, chart, chart, chart, chart, last))
	case "message-too-many-charts":
		chart := slackblocks.NewDataVisualizationBlock().Title("Chart").Chart(slackblocks.NewPieChart().Segments(slackblocks.NewChartSegment().Label("A").Value(1)))
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(chart, chart, chart))
	case "data-visualization-title-too-long":
		return buildError(slackblocks.NewDataVisualizationBlock().Title(repeated("x", 51)).Chart(slackblocks.NewPieChart().Segments(slackblocks.NewChartSegment().Label("A").Value(1))))
	case "pie-chart-empty":
		return buildError(slackblocks.NewPieChart().Set("segments", []any{}))
	case "pie-chart-too-many-segments":
		return buildError(slackblocks.NewPieChart().Segments(copies(13, func(int) *slackblocks.ChartSegmentBuilder { return slackblocks.NewChartSegment().Label("S").Value(1) })...))
	case "chart-segment-label-too-long":
		return buildError(slackblocks.NewChartSegment().Label(repeated("x", 21)).Value(1))
	case "chart-segment-value-not-positive":
		return buildError(slackblocks.NewChartSegment().Label("A").Value(0))
	case "chart-series-empty":
		return buildError(slackblocks.NewLineChart().AxisConfig(validAxis()).Set("series", []any{}))
	case "chart-duplicate-point-labels":
		return buildError(slackblocks.NewLineChart().
			AxisConfig(slackblocks.NewAxisConfig().Categories("A", "B")).
			Series(slackblocks.NewDataSeries().Name("Series").Data(
				slackblocks.NewDataPoint().Label("A").Value(1),
				slackblocks.NewDataPoint().Label("A").Value(2),
			)))
	case "chart-too-many-series":
		return buildError(slackblocks.NewLineChart().Series(copies(13, func(int) *slackblocks.DataSeriesBuilder { return validSeries("S") })...).AxisConfig(validAxis()))
	case "data-series-name-too-long":
		return buildError(slackblocks.NewDataSeries().Name(repeated("x", 21)).Data(slackblocks.NewDataPoint().Label("A").Value(1)))
	case "data-series-empty":
		return buildError(slackblocks.NewDataSeries().Name("Series").Set("data", []any{}))
	case "data-series-too-many-points":
		return buildError(slackblocks.NewDataSeries().Name("Series").Data(copies(21, func(index int) *slackblocks.DataPointBuilder {
			return slackblocks.NewDataPoint().Label("P").Value(float64(index))
		})...))
	case "data-point-label-too-long":
		return buildError(slackblocks.NewDataPoint().Label(repeated("x", 21)).Value(1))
	case "axis-categories-empty":
		return buildError(slackblocks.NewAxisConfig().Set("categories", []any{}))
	case "axis-too-many-categories":
		return buildError(slackblocks.NewAxisConfig().Categories(copiesStrings(21)...))
	case "axis-category-label-too-long":
		return buildError(slackblocks.NewAxisConfig().Categories(repeated("x", 21)))
	case "axis-label-too-long":
		return buildError(slackblocks.NewAxisConfig().Categories("A").XLabel(repeated("x", 51)))
	case "plain-text-input-min-length-negative":
		return buildError(slackblocks.NewPlainTextInput().ActionID("a").MinLength(slackblocks.LimitPlainTextInputMinLengthMin - 1))
	case "plain-text-input-min-length-too-large":
		return buildError(slackblocks.NewPlainTextInput().ActionID("a").MinLength(slackblocks.LimitPlainTextInputMinLengthMax + 1))
	case "plain-text-input-max-length-too-small":
		return buildError(slackblocks.NewPlainTextInput().ActionID("a").MaxLength(slackblocks.LimitPlainTextInputMaxLengthMin - 1))
	case "rich-text-input-min-lines-too-small":
		return buildError(slackblocks.NewRichTextInput().ActionID("a").MinLines(slackblocks.LimitRichTextInputMinLinesMin - 1))
	case "rich-text-input-min-lines-too-large":
		return buildError(slackblocks.NewRichTextInput().ActionID("a").MinLines(slackblocks.LimitRichTextInputMinLinesMax + 1))
	case "rich-text-input-max-lines-too-small":
		return buildError(slackblocks.NewRichTextInput().ActionID("a").MaxLines(slackblocks.LimitRichTextInputMaxLinesMin - 1))
	case "rich-text-input-max-lines-too-large":
		return buildError(slackblocks.NewRichTextInput().ActionID("a").MaxLines(slackblocks.LimitRichTextInputMaxLinesMax + 1))
	case "multi-select-max-selected-items-too-small":
		return buildError(slackblocks.NewStaticMultiSelect().ActionID("a").Options(choice()).MaxSelectedItems(slackblocks.LimitMultiSelectMaxSelectedItemsMin - 1))
	case "conversation-filter-include-empty":
		return buildError(slackblocks.NewConversationFilter().Include())
	case "conversation-filter-unknown-include":
		return buildError(slackblocks.NewConversationFilter().Include("public", "channel"))
	case "workflow-button-missing-action-id":
		return buildError(slackblocks.NewWorkflowButton().Text("Run").Workflow(validWorkflow()))
	case "number-input-missing-decimal-flag":
		return buildError(slackblocks.NewNumberInput().ActionID("a"))
	case "slack-icon-missing-name":
		return buildError(slackblocks.NewSlackIcon())
	case "slack-file-id-malformed":
		return buildError(slackblocks.NewSlackFile().SlackFileID("F0123456"))
	case "image-element-url-too-long":
		return buildError(slackblocks.NewImageElement().ImageURL(repeated("x", slackblocks.LimitImageElementImageURLMaxLength+1)).AltText("Alt"))
	case "image-element-alt-text-too-long":
		return buildError(slackblocks.NewImageElement().ImageURL(validImageURL()).AltText(repeated("x", slackblocks.LimitImageElementAltTextMaxLength+1)))
	case "image-block-title-too-long":
		return buildError(slackblocks.NewImageBlock().ImageURL(validImageURL()).AltText("Alt").Title(repeated("x", slackblocks.LimitImageTitleMaxLength+1)))
	case "image-block-url-and-slack-file":
		return buildError(slackblocks.NewImageBlock().ImageURL(validImageURL()).SlackFile(slackblocks.NewSlackFile().SlackFileID("F0123ABC456")).AltText("Alt"))
	case "image-block-missing-source":
		return buildError(slackblocks.NewImageBlock().AltText("Alt"))
	case "container-no-child-blocks":
		return buildError(slackblocks.NewContainerBlock().Title("Container").ChildBlocks())
	case "table-too-many-column-settings":
		return buildError(slackblocks.NewTableBlock().Rows([]slackblocks.TableCell{rawText("A")}).ColumnSettings(copies(slackblocks.LimitTableColumnSettingsMaxItems+1, func(int) *slackblocks.ColumnSettingsBuilder {
			return nil
		})...))
	case "data-table-row-header-index-negative":
		return buildError(slackblocks.NewDataTableBlock().Rows(validRows()...).Caption("Names").RowHeaderColumnIndex(slackblocks.LimitDataTableRowHeaderColumnIndexMin - 1))
	case "data-table-total-content-too-long":
		table := func(int) slackblocks.Block {
			header := "Name"
			return slackblocks.NewDataTableBlock().Caption("Names").Rows(
				[]slackblocks.DataTableCell{rawText(header)},
				[]slackblocks.DataTableCell{rawText(repeated("x", halfAndOne(slackblocks.LimitDataTableTotalContentMaxLength)-len(header)))},
			)
		}
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(copies(2, table)...))
	case "markdown-total-too-long":
		return buildError(slackblocks.NewMessage().Channel("C123").Blocks(copies(2, func(int) slackblocks.Block {
			return slackblocks.NewMarkdownBlock().Text(repeated("x", halfAndOne(slackblocks.LimitMarkdownTotalTextMaxLength)))
		})...))
	case "plan-missing-tasks":
		return buildError(slackblocks.NewPlanBlock().Title("Plan"))
	case "plan-too-many-tasks":
		return buildError(slackblocks.NewPlanBlock().Title("Plan").Tasks(copies(slackblocks.LimitPlanTasksMaxItems+1, func(index int) *slackblocks.TaskCardBlockBuilder {
			return validTask(fmt.Sprintf("task_%d", index))
		})...))
	case "plan-duplicate-task-ids":
		return buildError(slackblocks.NewPlanBlock().Title("Plan").Tasks(validTask("task_1"), validTask("task_1")))
	case "task-card-missing-status":
		return buildError(slackblocks.NewTaskCardBlock().TaskID("task_1").Title("Task"))
	case "task-card-pending-status":
		return buildError(slackblocks.NewTaskCardBlock().TaskID("task_1").Title("Task").Status(slackblocks.TaskStatusPending))
	case "rich-text-list-indent-negative":
		return buildError(validList().Indent(slackblocks.LimitRichTextListIndentMin - 1))
	case "rich-text-list-indent-too-large":
		return buildError(validList().Indent(slackblocks.LimitRichTextListIndentMax + 1))
	case "rich-text-list-offset-negative":
		return buildError(validList().Offset(slackblocks.LimitRichTextListOffsetMin - 1))
	case "rich-text-list-border-negative":
		return buildError(validList().Border(slackblocks.LimitRichTextListBorderMin - 1))
	case "rich-text-list-border-too-large":
		return buildError(validList().Border(slackblocks.LimitRichTextListBorderMax + 1))
	case "rich-text-quote-border-negative":
		return buildError(slackblocks.NewRichTextQuote().Elements(richTextRun()).Border(slackblocks.LimitRichTextQuoteBorderMin - 1))
	case "rich-text-quote-border-too-large":
		return buildError(slackblocks.NewRichTextQuote().Elements(richTextRun()).Border(slackblocks.LimitRichTextQuoteBorderMax + 1))
	case "rich-text-preformatted-border-negative":
		return buildError(slackblocks.NewRichTextCodeBlock().Elements(richTextRun()).Border(slackblocks.LimitRichTextPreformattedBorderMin - 1))
	case "rich-text-preformatted-border-too-large":
		return buildError(slackblocks.NewRichTextCodeBlock().Elements(richTextRun()).Border(slackblocks.LimitRichTextPreformattedBorderMax + 1))
	case "video-thumbnail-url-too-long":
		return buildError(validVideo().ThumbnailURL(repeated("x", slackblocks.LimitVideoThumbnailURLMaxLength+1)))
	case "video-url-too-long":
		return buildError(validVideo().VideoURL(repeated("x", slackblocks.LimitVideoVideoURLMaxLength+1)))
	case "video-title-url-too-long":
		return buildError(validVideo().TitleURL(repeated("x", slackblocks.LimitVideoTitleURLMaxLength+1)))
	case "video-provider-icon-url-too-long":
		return buildError(validVideo().ProviderIconURL(repeated("x", slackblocks.LimitVideoProviderIconURLMaxLength+1)))
	case "view-external-id-too-long":
		return buildError(slackblocks.NewHomeTab().Blocks(slackblocks.NewDividerBlock()).ExternalID(repeated("x", slackblocks.LimitViewExternalIDMaxLength+1)))
	case "attachment-missing-blocks":
		return buildError(slackblocks.NewAttachment().Fallback("Summary"))
	default:
		return nil
	}
}

func copiesStrings(count int) []string {
	values := make([]string, count)
	for index := range values {
		values[index] = "X"
	}
	return values
}
