package slackblocks_test

import (
	"encoding/json"
	"testing"

	sb "github.com/nicklambourne/slackblocks/go/v4"
)

func TestSparseColumnsSerializeDefaultsWithoutMutatingInputs(t *testing.T) {
	right := sb.NewColumnSettings().Align(sb.ColumnAlignRight).IsWrapped(false)
	settings := []*sb.ColumnSettingsBuilder{nil, right, nil, sb.NewColumnSettings(), nil}
	table := sb.NewTableBlock().Rows([]sb.TableCell{sb.NewRawText().Text("A")}).ColumnSettings(settings...)
	built := table.MustBuild()
	encoded, err := json.Marshal(built["column_settings"])
	if err != nil {
		t.Fatal(err)
	}
	if string(encoded) != `[{},{"align":"right","is_wrapped":false},{},{},{}]` {
		t.Fatalf("settings: %s", encoded)
	}
	if settings[0] != nil || settings[2] != nil || settings[4] != nil {
		t.Fatal("input mutated")
	}
	message := sb.NewMessage().Channel("C1").Blocks(table).Metadata(map[string]any{"event_type": "test", "event_payload": map[string]any{"type": "table", "column_settings": []any{nil}}}).MustBuild()
	if _, err := json.Marshal(message); err != nil {
		t.Fatal(err)
	}
	payload := message["metadata"].(sb.Object)["event_payload"].(sb.Object)
	if payload["column_settings"].([]any)[0] != nil {
		t.Fatal("opaque metadata changed")
	}
}
