package slackblocks_test

import (
	"testing"

	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
)

func TestCitationSourceAndPlacement(t *testing.T) {
	details := slackblocks.Object{"citation_type": "web", "display_name": "Docs", "title": "Reference", "future_field": "value"}
	citation := slackblocks.Object{"type": "citation", "url": "https://example.com", "text": "Source", "details": details, "index": 0.5}
	for _, kind := range []string{"rich_text_section", "rich_text_quote"} {
		if err := slackblocks.Validate(slackblocks.Object{"type": kind, "elements": []any{citation}}); err != nil {
			t.Fatal(err)
		}
	}
	for key, value := range (slackblocks.Object{"type": nil, "url": "https://example.com", "file_id": "F123", "descriptor": "File"}) {
		details[key] = value
		if err := slackblocks.Validate(citation); err == nil {
			t.Errorf("accepted web citation with %s", key)
		}
		delete(details, key)
	}
	if err := slackblocks.Validate(slackblocks.Object{"type": "section", "text": slackblocks.Object{"type": "plain_text", "text": "Title"}, "accessory": citation}); err == nil {
		t.Error("accepted a citation outside inline rich text")
	}
}
