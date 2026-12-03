package slackblocks_test

import (
	"encoding/json"
	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
	slack "github.com/slack-go/slack"
	"testing"
)

func TestAuthProviderSDKHandoff(t *testing.T) {
	provider := slackblocks.NewAuthProviderBlock().Value("github").Name("GitHub").IsConnected(false).AuthURL("https://example.com/connect").Fallback(slackblocks.NewDividerBlock()).BlockID("provider")
	wire, err := json.Marshal(slack.Blocks{BlockSet: []slack.Block{provider}})
	if err != nil {
		t.Fatal(err)
	}
	var blocks []map[string]any
	if err := json.Unmarshal(wire, &blocks); err != nil {
		t.Fatal(err)
	}
	if len(blocks) != 1 || blocks[0]["is_connected"] != false || blocks[0]["type"] != "auth_provider" {
		t.Fatalf("SDK lost provider fields: %s", wire)
	}
	if _, err := slackblocks.NewAuthProviderBlock().Value("github").Name("GitHub").Build(); err == nil {
		t.Fatal("missing connection state accepted")
	}
	for _, value := range []any{nil, "false", 0} {
		if _, err := slackblocks.NewAuthProviderBlock().Value("github").Name("GitHub").Set("is_connected", value).Build(); err == nil {
			t.Fatalf("invalid state accepted: %v", value)
		}
	}
}
