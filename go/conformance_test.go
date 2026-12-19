package slackblocks_test

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"testing"

	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
)

type fixtureManifest struct {
	SpecVersion string `json:"spec_version"`
	Fixtures    []struct {
		ID string `json:"id"`
	} `json:"fixtures"`
}

func TestSharedValidFixtures(t *testing.T) {
	root := filepath.Join("..", "spec")
	manifestData, err := os.ReadFile(filepath.Join(root, "manifest.json"))
	if err != nil {
		t.Fatal(err)
	}
	var manifest fixtureManifest
	if err := json.Unmarshal(manifestData, &manifest); err != nil {
		t.Fatal(err)
	}
	if manifest.SpecVersion != slackblocks.SpecVersion {
		t.Fatalf("spec version = %q, want %q", slackblocks.SpecVersion, manifest.SpecVersion)
	}
	files := 0
	err = filepath.WalkDir(filepath.Join(root, "fixtures", "valid"), func(_ string, entry os.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if !entry.IsDir() && filepath.Ext(entry.Name()) == ".json" {
			files++
		}
		return nil
	})
	if err != nil {
		t.Fatal(err)
	}
	if len(manifest.Fixtures) != files {
		t.Fatalf("manifest has %d fixtures, disk has %d", len(manifest.Fixtures), files)
	}
	assertEmptySkipList(t)

	for _, entry := range manifest.Fixtures {
		entry := entry
		t.Run(entry.ID, func(t *testing.T) {
			data, err := os.ReadFile(filepath.Join(root, "fixtures", "valid", entry.ID+".json"))
			if err != nil {
				t.Fatal(err)
			}
			var expected any
			if err := json.Unmarshal(data, &expected); err != nil {
				t.Fatal(err)
			}
			constructed, err := constructFixture(expected, entry.ID)
			if err != nil {
				t.Fatal(err)
			}
			actual, err := materialiseFixture(constructed)
			if err != nil {
				t.Fatal(err)
			}
			if !reflect.DeepEqual(actual, expected) {
				want, _ := json.MarshalIndent(expected, "", "  ")
				got, _ := json.MarshalIndent(actual, "", "  ")
				t.Fatalf("fixture mismatch\nwant:\n%s\ngot:\n%s", want, got)
			}
		})
	}
}

// TestRelaxedFixturesThroughFluentBuilders pins the fixtures for rules the spec
// relaxed, built with the named fluent methods rather than the generic Set path.
func TestRelaxedFixturesThroughFluentBuilders(t *testing.T) {
	cases := map[string]slackblocks.Buildable{
		"elements/button_enabled":               slackblocks.NewButton().Text("Approve").Disabled(false),
		"elements/button_disabled":              slackblocks.NewButton().Text("Approve").Disabled(true),
		"elements/button_disabled_reason":       slackblocks.NewButton().Text("Approve").Disabled(true).DisabledReason("Pending"),
		"elements/button_disabled_at_limit":     slackblocks.NewButton().Text("Approve").Disabled(true).DisabledReason(strings.Repeat("😀", 150)),
		"elements/select_search_false":          slackblocks.NewStaticSelect().Options(slackblocks.NewOption().Text("A").Value("a")).ShowSearchInput(false),
		"elements/select_search_true":           slackblocks.NewStaticSelect().Options(slackblocks.NewOption().Text("A").Value("a")).ShowSearchInput(true),
		"blocks/plan_task_sources":              slackblocks.NewPlanBlock().Title("Plan").Tasks(slackblocks.NewTaskCardBlock().TaskID("read").Title("Read").Status("complete").Icon(slackblocks.NewSlackIcon().Name("book")).HideTitle(true).Sources(slackblocks.NewURLSource().URL("https://docs.slack.dev/").Text("Docs"))).BlockID("plan"),
		"blocks/task_icon":                      slackblocks.NewTaskCardBlock().TaskID("read").Title("Read").Status("complete").Icon(slackblocks.NewSlackIcon().Name("book")).HideTitle(false).Sources(slackblocks.NewURLSource().URL("https://docs.slack.dev/").Text("Docs")).BlockID("task"),
		"rich_text/text_content_style":          slackblocks.NewRichText().Text("Sample").Style(slackblocks.RichTextStyle{"underline": true, "highlight": true, "client_highlight": false, "unlink": false, "code": false}),
		"rich_text/link_content_style":          slackblocks.NewRichTextLink().URL("https://example.com").Style(slackblocks.RichTextStyle{"underline": true, "highlight": true, "client_highlight": false, "unlink": false, "code": false}),
		"rich_text/citation_file_minimal":       slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewFileCitationDetails().FileID("F12345678")),
		"rich_text/citation_file_full":          slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewFileCitationDetails().FileID("F12345678").Descriptor("Brief")).Index(0).FromLLM(false).IsSlackURL(false),
		"rich_text/citation_external_minimal":   slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewExternalCitationDetails().AppName("Docs").AppIconURL("https://example.com/icon.png")),
		"rich_text/citation_external_full":      slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewExternalCitationDetails().AppName("Docs").AppIconURL("https://example.com/icon.png")).Index(1).FromLLM(false).IsSlackURL(false),
		"rich_text/citation_web_minimal":        slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewWebCitationDetails().DisplayName("Slack")),
		"rich_text/citation_web_full":           slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewWebCitationDetails().DisplayName("Slack").Title("Guide").Snippet("Read the guide")).Index(1.5).FromLLM(false).IsSlackURL(false),
		"rich_text/citation_message_minimal":    slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewMessageCitationDetails().Channel("C12345678").MessageTS("1701000042.010000")),
		"rich_text/citation_message_full":       slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewMessageCitationDetails().Channel("C12345678").MessageTS("1701000042.010000")).Index(-1).FromLLM(false).IsSlackURL(true),
		"rich_text/citation_memory_minimal":     slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewMemoryCitationDetails().MemoryID("M12345678")),
		"rich_text/citation_memory_full":        slackblocks.NewRichTextCitation().URL("https://docs.slack.dev/").Text("Developer documentation").Details(slackblocks.NewMemoryCitationDetails().MemoryID("M12345678")).Index(2).FromLLM(false).IsSlackURL(false),
		"blocks/alert_plain_text_limit":         slackblocks.NewAlertBlock().TextObject(slackblocks.NewPlainText().Text(strings.Repeat("😀", 200))).Level(slackblocks.AlertLevelInfo).BlockID(strings.Repeat("a", 255)),
		"elements/button_agent_prompt":          slackblocks.NewButton().Text("Summarize").AgentPrompt("Summarize this incident."),
		"elements/button_agent_prompt_display":  slackblocks.NewButton().Text("Summarize").ActionID("summarize").AgentPrompt("Summarize this incident.").AgentPromptDisplay(strings.Repeat("x", 80)),
		"elements/button_agent_prompt_at_limit": slackblocks.NewButton().Text("Summarize").AgentPrompt(strings.Repeat("😀", 4000)),
		"elements/button_agent_prompt_empty":    slackblocks.NewButton().Text("Summarize").AgentPrompt("").AgentPromptDisplay(""),
		"elements/button_without_action_id":     slackblocks.NewButton().Text("Click Me").Value("click_me"),
		"blocks/table_sparse_defaults":          slackblocks.NewTableBlock().BlockID("fake_block_id").Rows([]slackblocks.TableCell{rawText("Defaults")}).ColumnSettings(make([]*slackblocks.ColumnSettingsBuilder, 20)...),
		"blocks/table_numeric":                  slackblocks.NewTableBlock().BlockID("fake_block_id").Rows([]slackblocks.TableCell{rawText("Count"), slackblocks.NewRawNumber().Value(42).Text("42 items"), slackblocks.NewRawNumber().Value(0).Text("0")}, []slackblocks.TableCell{slackblocks.NewRawNumber().Value(3).Text("Three")}).ColumnSettings(nil, slackblocks.NewColumnSettings().Align(slackblocks.ColumnAlignRight), nil),
		"blocks/table_text_at_limit":            slackblocks.NewTableBlock().BlockID("fake_block_id").Rows([]slackblocks.TableCell{slackblocks.NewRawNumber().Value(1).Text(strings.Repeat("😀", 10000))}),
		"messages/message_table_total_at_limit": slackblocks.NewMessage().Channel("C123").Blocks(slackblocks.NewTableBlock().BlockID("fake_block_id").Rows([]slackblocks.TableCell{rawText(strings.Repeat("😀", 5000))}), slackblocks.NewTableBlock().BlockID("fake_block_id").Rows([]slackblocks.TableCell{slackblocks.NewRawNumber().Value(1).Text(strings.Repeat("😀", 5000))})),
		"blocks/table_ragged_rows": slackblocks.NewTableBlock().BlockID("fake_block_id").Rows(
			[]slackblocks.TableCell{rawText("Header A"), rawText("Header B")},
			[]slackblocks.TableCell{rawText("Only one cell")},
		),
		"blocks/markdown_empty":      slackblocks.NewMarkdownBlock().BlockID("fake_block_id").Text(""),
		"views/modal_without_blocks": slackblocks.NewModal().Title("Empty").Blocks(),
	}
	for id, builder := range cases {
		t.Run(id, func(t *testing.T) {
			data, err := os.ReadFile(filepath.Join("..", "spec", "fixtures", "valid", id+".json"))
			if err != nil {
				t.Fatal(err)
			}
			var expected any
			if err := json.Unmarshal(data, &expected); err != nil {
				t.Fatal(err)
			}
			built, err := builder.Build()
			if err != nil {
				t.Fatal(err)
			}
			actual, err := materialiseFixture(built)
			if err != nil {
				t.Fatal(err)
			}
			if !reflect.DeepEqual(actual, expected) {
				got, _ := json.MarshalIndent(actual, "", "  ")
				t.Fatalf("fixture mismatch, got:\n%s", got)
			}
		})
	}
}

func assertEmptySkipList(t *testing.T) {
	t.Helper()
	data, err := os.ReadFile(filepath.Join("conformance", "skiplist.txt"))
	if err != nil {
		t.Fatal(err)
	}
	for _, line := range strings.Split(string(data), "\n") {
		line = strings.TrimSpace(line)
		if line != "" && !strings.HasPrefix(line, "#") {
			t.Fatalf("Go conformance skip list must be empty, found %q", line)
		}
	}
}

func constructFixture(value any, fixtureID string) (any, error) {
	switch typed := value.(type) {
	case []any:
		items := make([]any, 0, len(typed))
		for _, item := range typed {
			constructed, err := constructFixture(item, fixtureID)
			if err != nil {
				return nil, err
			}
			items = append(items, constructed)
		}
		return items, nil
	case map[string]any:
		builder := fixtureBuilder(typed, fixtureID)
		if builder == nil {
			object := slackblocks.Object{}
			for key, nested := range typed {
				if key == "metadata" {
					object[key] = nested
					continue
				}
				constructed, err := constructFixture(nested, fixtureID)
				if err != nil {
					return nil, err
				}
				object[key] = constructed
			}
			return object, nil
		}
		for key, nested := range typed {
			if key == "type" {
				continue
			}
			// Metadata is application JSON, not a graph of Block Kit builders.
			if key == "metadata" {
				builder.Set(key, nested)
				continue
			}
			constructed, err := constructFixture(nested, fixtureID)
			if err != nil {
				return nil, err
			}
			builder.Set(key, constructed)
		}
		return builder, nil
	default:
		return value, nil
	}
}

func materialiseFixture(value any) (any, error) {
	encoded, err := json.Marshal(value)
	if err != nil {
		return nil, err
	}
	var decoded any
	if err := json.Unmarshal(encoded, &decoded); err != nil {
		return nil, err
	}
	return decoded, nil
}

type fixtureBuilderValue interface {
	slackblocks.Buildable
	json.Marshaler
	Set(string, any) slackblocks.Buildable
}

func fixtureBuilder(object map[string]any, fixtureID string) fixtureBuilderValue {
	if _, ok := object["items"]; ok {
		return slackblocks.NewLayoutRow()
	}
	if _, ok := object["block"]; ok {
		return slackblocks.NewLayoutItem()
	}
	typeName, _ := object["type"].(string)
	switch typeName {
	case "actions":
		return slackblocks.NewActionsBlock()
	case "auth_provider":
		return slackblocks.NewAuthProviderBlock()
	case "alert":
		return slackblocks.NewAlertBlock()
	case "area":
		return slackblocks.NewAreaChart()
	case "bar":
		return slackblocks.NewBarChart()
	case "button":
		return slackblocks.NewButton()
	case "card":
		return slackblocks.NewCardBlock()
	case "carousel":
		return slackblocks.NewCarouselBlock()
	case "channel":
		return slackblocks.NewRichTextChannel()
	case "channels_select":
		return slackblocks.NewChannelSelect()
	case "checkboxes":
		return slackblocks.NewCheckboxes()
	case "layout":
		return slackblocks.NewLayoutBlock()
	case "container":
		return slackblocks.NewContainerBlock()
	case "context":
		return slackblocks.NewContextBlock()
	case "context_actions":
		return slackblocks.NewContextActionsBlock()
	case "conversations_select":
		return slackblocks.NewConversationSelect()
	case "data_table":
		return slackblocks.NewDataTableBlock()
	case "data_visualization":
		return slackblocks.NewDataVisualizationBlock()
	case "datepicker":
		return slackblocks.NewDatePicker()
	case "datetimepicker":
		return slackblocks.NewDateTimePicker()
	case "divider":
		return slackblocks.NewDividerBlock()
	case "email_text_input":
		return slackblocks.NewEmailInput()
	case "color":
		return slackblocks.NewRichTextColor()
	case "citation":
		return slackblocks.NewRichTextCitation()
	case "canvas_message_unfurl":
		return slackblocks.NewRichTextCanvasMessageUnfurl()
	case "date":
		return slackblocks.NewRichTextDate()
	case "emoji":
		return slackblocks.NewRichTextEmoji()
	case "external_select":
		return slackblocks.NewExternalSelect()
	case "feedback_buttons":
		return slackblocks.NewFeedbackButtons()
	case "file":
		if filepath.Dir(fixtureID) == "rich_text" {
			return slackblocks.NewRichTextFile()
		}
		return slackblocks.NewFileBlock()
	case "file_input":
		return slackblocks.NewFileInput()
	case "header":
		return slackblocks.NewHeaderBlock()
	case "home":
		return slackblocks.NewHomeTab()
	case "icon":
		return slackblocks.NewSlackIcon()
	case "icon_button":
		return slackblocks.NewIconButton()
	case "image":
		if filepath.Dir(fixtureID) == "blocks" {
			return slackblocks.NewImageBlock()
		}
		return slackblocks.NewImageElement()
	case "input":
		return slackblocks.NewInputBlock()
	case "line":
		return slackblocks.NewLineChart()
	case "link":
		return slackblocks.NewRichTextLink()
	case "markdown":
		return slackblocks.NewMarkdownBlock()
	case "modal":
		return slackblocks.NewModal()
	case "mrkdwn":
		return slackblocks.NewMarkdown()
	case "multi_channels_select":
		return slackblocks.NewChannelMultiSelect()
	case "multi_conversations_select":
		return slackblocks.NewConversationMultiSelect()
	case "multi_external_select":
		return slackblocks.NewExternalMultiSelect()
	case "multi_static_select":
		return slackblocks.NewStaticMultiSelect()
	case "multi_users_select":
		return slackblocks.NewUserMultiSelect()
	case "number_input":
		return slackblocks.NewNumberInput()
	case "overflow":
		return slackblocks.NewOverflow()
	case "pie":
		return slackblocks.NewPieChart()
	case "plain_text":
		return slackblocks.NewPlainText()
	case "plain_text_input":
		return slackblocks.NewPlainTextInput()
	case "plan":
		return slackblocks.NewPlanBlock()
	case "radio_buttons":
		return slackblocks.NewRadioButtons()
	case "raw_number":
		return slackblocks.NewRawNumber()
	case "raw_text":
		return slackblocks.NewRawText()
	case "rich_text":
		return slackblocks.NewRichTextBlock()
	case "rich_text_input":
		return slackblocks.NewRichTextInput()
	case "rich_text_list":
		return slackblocks.NewRichTextList()
	case "rich_text_preformatted":
		return slackblocks.NewRichTextCodeBlock()
	case "rich_text_quote":
		return slackblocks.NewRichTextQuote()
	case "rich_text_section":
		return slackblocks.NewRichTextSection()
	case "section":
		return slackblocks.NewSectionBlock()
	case "static_select":
		return slackblocks.NewStaticSelect()
	case "table":
		return slackblocks.NewTableBlock()
	case "task_card":
		return slackblocks.NewTaskCardBlock()
	case "text":
		return slackblocks.NewRichText()
	case "timepicker":
		return slackblocks.NewTimePicker()
	case "url":
		return slackblocks.NewURLSource()
	case "url_text_input":
		return slackblocks.NewURLInput()
	case "user":
		return slackblocks.NewRichTextUser()
	case "usergroup":
		return slackblocks.NewRichTextUserGroup()
	case "users_select":
		return slackblocks.NewUserSelect()
	case "video":
		return slackblocks.NewVideoBlock()
	case "workflow_button":
		return slackblocks.NewWorkflowButton()
	case "":
		return nil
	default:
		panic(fmt.Sprintf("no Go builder registered for Slack type %q", typeName))
	}
}
