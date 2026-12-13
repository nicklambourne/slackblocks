package slackblocks_test

import (
	"encoding/json"
	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
	slack "github.com/slack-go/slack"
	"testing"
)

func TestPreformattedEmojiStyle(t *testing.T) {
	plain := slackblocks.NewRichTextEmoji().Name("wave")
	if _, err := slackblocks.NewRichTextCodeBlock().Elements(plain).Build(); err != nil {
		t.Fatal(err)
	}
	styled := slackblocks.NewRichTextEmoji().Name("wave").Style(slackblocks.RichTextStyle{"underline": false})
	if _, err := slackblocks.NewRichTextCodeBlock().Elements(styled).Build(); err == nil {
		t.Fatal("accepted styled emoji in preformatted text")
	}
}

func TestStyledEmojiNeedsAnInlineParent(t *testing.T) {
	emoji := slackblocks.Object{"type": "emoji", "name": "wave", "style": slackblocks.Object{"underline": false}}
	for _, parent := range []string{"rich_text", "rich_text_list"} {
		if err := slackblocks.Validate(slackblocks.Object{"type": parent, "style": "bullet", "elements": []any{emoji}}); err == nil {
			t.Fatalf("accepted emoji directly in %s", parent)
		}
	}
}

func TestEmojiStylesAndSDKHandoff(t *testing.T) {
	emoji := slackblocks.NewRichTextEmoji().Name("wave").SkinTone(2).Style(slackblocks.RichTextStyle{"underline": true, "unlink": false})
	block := slackblocks.NewRichTextBlock().Elements(slackblocks.NewRichTextSection().Elements(emoji))
	wire, err := json.Marshal(slack.Blocks{BlockSet: []slack.Block{block}})
	if err != nil {
		t.Fatal(err)
	}
	var payload []map[string]any
	if err = json.Unmarshal(wire, &payload); err != nil {
		t.Fatal(err)
	}
	style := payload[0]["elements"].([]any)[0].(map[string]any)["elements"].([]any)[0].(map[string]any)["style"].(map[string]any)
	if style["underline"] != true || style["unlink"] != false {
		t.Fatalf("lost flags: %s", wire)
	}
	for _, flags := range []slackblocks.RichTextStyle{{"code": false}, {"unknown": false}} {
		if _, err := slackblocks.NewRichTextEmoji().Name("wave").Style(flags).Build(); err == nil {
			t.Fatalf("accepted %#v", flags)
		}
	}
}

func TestUnderlineDoesNotExpandLegacyLinkStyles(t *testing.T) {
	if _, err := slackblocks.NewRichTextLink().URL("https://example.com").Style(slackblocks.RichTextStyle{"underline": false}).Build(); err == nil {
		t.Fatal("legacy link accepted underline")
	}
}
