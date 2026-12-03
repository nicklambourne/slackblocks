package slackblocks_test

import (
	"encoding/json"
	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
	slack "github.com/slack-go/slack"
	"testing"
)

func TestChannelTabSDKHandoff(t *testing.T) {
	channel := slackblocks.NewRichTextChannel().ChannelID("C0261C65XNY").TabID("code")
	block := slackblocks.NewRichTextBlock().Elements(slackblocks.NewRichTextSection().Elements(channel))
	wire, err := json.Marshal(slack.Blocks{BlockSet: []slack.Block{block}})
	if err != nil {
		t.Fatal(err)
	}
	var blocks []struct {
		Elements []struct {
			Elements []struct {
				TabID string `json:"tab_id"`
			} `json:"elements"`
		} `json:"elements"`
	}
	if err := json.Unmarshal(wire, &blocks); err != nil {
		t.Fatal(err)
	}
	if len(blocks) != 1 || len(blocks[0].Elements) != 1 || len(blocks[0].Elements[0].Elements) != 1 || blocks[0].Elements[0].Elements[0].TabID != "code" {
		t.Fatalf("SDK lost tab link: %s", wire)
	}
}
