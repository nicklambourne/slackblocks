package slackblocks_test

import (
	"testing"

	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
)

func TestRichTextIntegerSettings(t *testing.T) {
	text := slackblocks.Object{"type": "text", "text": "item"}
	list := slackblocks.Object{"type": "rich_text_list", "style": "ordered", "elements": []any{slackblocks.Object{"type": "rich_text_section", "elements": []any{text}}}}
	for _, tc := range []struct {
		object slackblocks.Object
		field  string
	}{
		{list, "indent"}, {list, "offset"}, {list, "border"},
		{slackblocks.Object{"type": "rich_text_quote", "elements": []any{text}}, "border"},
		{slackblocks.Object{"type": "rich_text_preformatted", "elements": []any{text}}, "border"},
	} {
		for _, value := range []any{0, 1.0} {
			tc.object[tc.field] = value
			if err := slackblocks.Validate(tc.object); err != nil {
				t.Fatal(err)
			}
		}
		for _, value := range []any{0.5, true, "1", nil} {
			tc.object[tc.field] = value
			if err := slackblocks.Validate(tc.object); err == nil {
				t.Errorf("%s.%s accepted %#v", tc.object["type"], tc.field, value)
			}
		}
		delete(tc.object, tc.field)
	}
}
