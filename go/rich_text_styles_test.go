package slackblocks_test

import (
	"encoding/json"
	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
	slack "github.com/slack-go/slack"
	"testing"
)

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
