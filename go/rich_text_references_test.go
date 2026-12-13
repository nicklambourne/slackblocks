package slackblocks_test

import (
	"encoding/json"
	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
	slack "github.com/slack-go/slack"
	"strings"
	"testing"
)

func TestInlineFileTableBudget(t *testing.T) {
	table := func(count int) error {
		file := slackblocks.NewRichTextFile().FileID("F12345678").Text(strings.Repeat("😀", count)).URL("https://example.com")
		cell := slackblocks.NewRichTextBlock().Elements(slackblocks.NewRichTextSection().Elements(file))
		_, err := slackblocks.NewTableBlock().Rows([]slackblocks.TableCell{cell}).Build()
		return err
	}
	if err := table(10000); err != nil {
		t.Fatal(err)
	}
	if err := table(10001); err == nil {
		t.Fatal("file label exceeded table budget")
	}
}

func TestReferenceFileContextAndSDK(t *testing.T) {
	file := slackblocks.NewRichTextFile().FileID("F12345678").IsSkillInvocation(false)
	canvas := slackblocks.NewRichTextCanvasMessageUnfurl().RootMessageTS("1.12345678901234567890").RootMessageChannel("C12345678")
	section := slackblocks.NewRichTextSection().Elements(slackblocks.NewRichTextColor().Value("#abc"), file, canvas)
	block := slackblocks.NewRichTextBlock().Elements(section)
	wire, err := json.Marshal(slack.Blocks{BlockSet: []slack.Block{block}})
	if err != nil {
		t.Fatal(err)
	}
	var blocks []map[string]any
	if err = json.Unmarshal(wire, &blocks); err != nil {
		t.Fatal(err)
	}
	elements := blocks[0]["elements"].([]any)[0].(map[string]any)["elements"].([]any)
	if elements[1].(map[string]any)["is_skill_invocation"] != false || elements[2].(map[string]any)["root_message_ts"] != "1.12345678901234567890" {
		t.Fatalf("lost fields: %s", wire)
	}
	if _, err := slackblocks.NewFileBlock().ExternalID("legacy").Build(); err != nil {
		t.Fatal(err)
	}
	for _, v := range []slackblocks.Object{{"type": "rich_text_section", "elements": []any{slackblocks.Object{"type": "file", "external_id": "legacy", "source": "remote"}}}, {"type": "file", "file_id": "F12345678"}, {"type": "rich_text_section", "elements": []any{slackblocks.Object{"type": "file", "file_id": "F12345678", "is_skill_invocation": "false"}}}} {
		if slackblocks.Validate(v) == nil {
			t.Fatalf("accepted wrong context: %#v", v)
		}
	}
	for _, b := range []slackblocks.Buildable{slackblocks.NewRichTextColor().Value("#abc").Style(slackblocks.RichTextStyle{"code": false}), slackblocks.NewRichTextFile().FileID("F12345678").Style(slackblocks.RichTextStyle{"code": false}), canvas.Style(slackblocks.RichTextStyle{"code": false})} {
		if _, err := b.Build(); err == nil {
			t.Fatal("accepted code:false")
		}
	}
}
