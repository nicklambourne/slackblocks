package slackblocks_test

import (
	"errors"
	"strings"
	"testing"

	slackblocks "github.com/nicklambourne/slackblocks/go/v4"
)

func TestSectionWithEmptyFieldsIsMissingContent(t *testing.T) {
	_, err := slackblocks.NewSectionBlock().Fields().Build()
	assertValidationError(t, err, slackblocks.MissingRequired, "")
}

func TestChartRejectsDuplicatePointsForOneCategory(t *testing.T) {
	axis := slackblocks.NewAxisConfig().Categories("A", "B")
	series := slackblocks.NewDataSeries().Name("Series").Data(
		slackblocks.NewDataPoint().Label("A").Value(1),
		slackblocks.NewDataPoint().Label("A").Value(2),
	)
	_, err := slackblocks.NewLineChart().AxisConfig(axis).Series(series).Build()
	assertValidationError(t, err, slackblocks.InvalidUsage, "series[0].data")
}

func TestMessageWithoutChannelIsMissingRequired(t *testing.T) {
	_, err := slackblocks.NewMessage().Text("Hello").Build()
	assertValidationError(t, err, slackblocks.MissingRequired, "Message.channel")
}

func TestNestedValidationUsesDeterministicFieldOrder(t *testing.T) {
	payload := slackblocks.Object{
		"z": slackblocks.Object{"type": "plain_text", "text": ""},
		"a": slackblocks.Object{"type": "plain_text", "text": ""},
	}
	for iteration := 0; iteration < 100; iteration++ {
		err := slackblocks.Validate(payload)
		assertValidationError(t, err, slackblocks.LengthExceeded, "a.text")
	}
}

func TestDispatchActionConfigurationRequiresTriggers(t *testing.T) {
	_, err := slackblocks.NewPlainTextInput().ActionID("a").DispatchActionConfig(slackblocks.NewDispatchActionConfiguration()).Build()
	assertValidationError(t, err, slackblocks.MissingRequired, "DispatchActionConfiguration.trigger_actions_on")
	input := slackblocks.Object{"type": "plain_text_input", "action_id": "a", "dispatch_action_config": slackblocks.Object{}}
	err = slackblocks.Validate(input)
	assertValidationError(t, err, slackblocks.MissingRequired, "DispatchActionConfiguration.trigger_actions_on")
}

func TestDispatchActionConfigurationRejectsEmptyTriggers(t *testing.T) {
	input := slackblocks.Object{"type": "plain_text_input", "action_id": "a", "dispatch_action_config": slackblocks.Object{"trigger_actions_on": []any{}}}
	err := slackblocks.Validate(input)
	assertValidationError(t, err, slackblocks.LengthExceeded, "DispatchActionConfiguration.trigger_actions_on")
}

func assertValidationError(
	t *testing.T,
	err error,
	category slackblocks.ErrorCategory,
	path string,
) {
	t.Helper()
	if err == nil {
		t.Fatal("expected validation error")
	}
	var validation *slackblocks.ValidationError
	if !errors.As(err, &validation) {
		t.Fatalf("expected ValidationError, got %T: %v", err, err)
	}
	if validation.Category != category || validation.Path != path {
		t.Fatalf("validation error = (%s, %q), want (%s, %q): %v", validation.Category, validation.Path, category, path, err)
	}
}

func TestDataTableRejectsColumnSettings(t *testing.T) {
	rows := []any{
		[]any{slackblocks.Object{"type": "raw_text", "text": "Name"}},
		[]any{slackblocks.Object{"type": "raw_text", "text": "Ada"}},
	}
	dataTable := slackblocks.Object{"type": "data_table", "caption": "People", "rows": rows}
	if err := slackblocks.Validate(dataTable); err != nil {
		t.Fatal(err)
	}
	dataTable["column_settings"] = []any{slackblocks.Object{"align": "left"}}
	assertValidationError(t, slackblocks.Validate(dataTable), slackblocks.InvalidUsage, "column_settings")

	table := slackblocks.Object{"type": "table", "rows": rows, "column_settings": []any{slackblocks.Object{"align": "left"}}}
	if err := slackblocks.Validate(table); err != nil {
		t.Fatal(err)
	}
}

func TestVideoAltTextAcceptsEmptyAndMaximumLength(t *testing.T) {
	for _, altText := range []string{"", strings.Repeat("x", slackblocks.LimitVideoAltTextMaxLength)} {
		if _, err := validVideo().AltText(altText).Build(); err != nil {
			t.Fatalf("alt text of %d characters: %v", len(altText), err)
		}
	}
}

func TestPlanTasksMayBePendingButStandaloneTaskCardsMayNot(t *testing.T) {
	pending := func() *slackblocks.TaskCardBlockBuilder {
		return slackblocks.NewTaskCardBlock().TaskID("deploy").Title("Deploy").Status(slackblocks.TaskStatusPending)
	}
	if _, err := slackblocks.NewPlanBlock().Title("Plan").Tasks(pending()).Build(); err != nil {
		t.Fatal(err)
	}
	_, err := slackblocks.NewMessage().Channel("C123").Blocks(pending()).Build()
	assertValidationError(t, err, slackblocks.TypeMismatch, "status")

	plan := slackblocks.Object{"type": "plan", "title": "Plan", "tasks": []any{
		slackblocks.Object{"task_id": "deploy", "title": "Deploy", "status": "pending"},
	}}
	if err := slackblocks.Validate(plan); err != nil {
		t.Fatal(err)
	}
	plan["tasks"] = []any{slackblocks.Object{"task_id": "deploy", "title": "Deploy"}}
	assertValidationError(t, slackblocks.Validate(plan), slackblocks.MissingRequired, "tasks[0]")
}

func TestRawValidationChecksNestedFiltersAndSlackFiles(t *testing.T) {
	selectMenu := slackblocks.Object{"type": "conversations_select", "action_id": "a", "filter": slackblocks.Object{"include": []any{"channel"}}}
	assertValidationError(t, slackblocks.Validate(selectMenu), slackblocks.TypeMismatch, "ConversationFilter.include[0]")

	image := slackblocks.Object{"type": "image", "alt_text": "Alt", "slack_file": slackblocks.Object{"id": "F0123456"}}
	assertValidationError(t, slackblocks.Validate(image), slackblocks.TypeMismatch, "slack_file.id")
	image["slack_file"] = slackblocks.Object{"id": "F0123ABC456"}
	if err := slackblocks.Validate(image); err != nil {
		t.Fatal(err)
	}
}

func TestTableColumnSettingsNeedNotMatchColumnCount(t *testing.T) {
	_, err := slackblocks.NewTableBlock().
		Rows([]slackblocks.TableCell{rawText("A"), rawText("B")}).
		ColumnSettings(slackblocks.NewColumnSettings().IsWrapped(true)).
		Build()
	if err != nil {
		t.Fatal(err)
	}
}

func TestInputBlocksAreAllowedInMessages(t *testing.T) {
	_, err := slackblocks.NewMessage().Channel("C123").Blocks(
		slackblocks.NewInputBlock().Label("Name").Element(slackblocks.NewPlainTextInput().ActionID("name")),
	).Build()
	if err != nil {
		t.Fatal(err)
	}
}

func TestRelaxedRulesKeepTheirDocumentedLimits(t *testing.T) {
	for _, typeName := range []string{
		"button", "channels_select", "checkboxes", "conversations_select", "datepicker",
		"datetimepicker", "email_text_input", "external_select", "file_input",
		"multi_channels_select", "multi_conversations_select", "multi_external_select",
		"multi_static_select", "multi_users_select", "number_input", "overflow",
		"plain_text_input", "radio_buttons", "static_select", "timepicker",
		"url_text_input", "users_select",
	} {
		if err := slackblocks.Validate(slackblocks.Object{"type": typeName}); err != nil && strings.Contains(err.Error(), "action_id") {
			t.Fatalf("%s: action_id should be optional: %v", typeName, err)
		}
	}
	assertValidationError(t, slackblocks.Validate(slackblocks.Object{"type": "rich_text_input"}), slackblocks.MissingRequired, "")
	assertValidationError(t, buildError(slackblocks.NewButton().Text("A").ActionID(repeated("x", 256))), slackblocks.LengthExceeded, "action_id")

	for _, url := range []string{"", repeated("x", 30000)} {
		if _, err := slackblocks.NewURLSource().URL(url).Text("Source").Build(); err != nil {
			t.Fatalf("url_source.url of length %d: %v", len(url), err)
		}
	}

	_, err := slackblocks.NewDataTableBlock().Caption("Scores").Rows(
		[]slackblocks.DataTableCell{rawText("A"), rawText("B")},
		[]slackblocks.DataTableCell{rawText("C")},
	).Build()
	assertValidationError(t, err, slackblocks.InvalidUsage, "rows[1]")
}

// Application event payloads may use names that also occur in Block Kit JSON.
func TestMessageTotalsExcludeApplicationMetadata(t *testing.T) {
	metadata := slackblocks.Object{"event_payload": slackblocks.Object{
		"type": "markdown", "text": strings.Repeat("x", 12001),
	}}
	if _, err := slackblocks.NewWebhookMessage().Metadata(metadata).Build(); err != nil {
		t.Fatal(err)
	}
	if _, err := slackblocks.NewMessage().Channel("C123").Metadata(metadata).Build(); err != nil {
		t.Fatal(err)
	}
}

func TestTableBudgetsIgnoreOpaqueCellExtensions(t *testing.T) {
	cell := slackblocks.Object{"type": "raw_number", "value": 42, "text": "42", "audit": slackblocks.Object{"text": strings.Repeat("x", 10001)}}
	table := slackblocks.Object{"type": "table", "rows": []any{[]any{cell}}}
	for _, payload := range []slackblocks.Object{table, {"blocks": []any{table}}} {
		if err := slackblocks.Validate(payload); err != nil {
			t.Fatal(err)
		}
	}
}

func TestDisabledReasonPlainTextOptions(t *testing.T) {
	reason := slackblocks.Object{"type": "plain_text", "text": "Waiting", "emoji": false}
	control := slackblocks.Object{"type": "button", "text": slackblocks.Object{"type": "plain_text", "text": "Approve"}, "disabled": true, "disabled_reason": reason}
	if err := slackblocks.Validate(control); err != nil {
		t.Fatal(err)
	}
	reason["emoji"] = "false"
	assertValidationError(t, slackblocks.Validate(control), slackblocks.TypeMismatch, "disabled_reason.emoji")
	delete(reason, "emoji")
	reason["verbatim"] = false
	assertValidationError(t, slackblocks.Validate(control), slackblocks.TypeMismatch, "disabled_reason.verbatim")
}

func TestGroupedSearchInitialOption(t *testing.T) {
	label := slackblocks.Object{"type": "plain_text", "text": "A"}
	choice := slackblocks.Object{"text": label, "value": "a"}
	group := slackblocks.Object{"label": label, "options": []any{choice}}
	menu := slackblocks.Object{
		"type": "static_select", "option_groups": []any{group},
		"initial_option": choice, "show_search_input": true,
	}
	if err := slackblocks.Validate(menu); err != nil {
		t.Fatal(err)
	}
	menu["initial_option"] = group
	assertValidationError(t, slackblocks.Validate(menu), slackblocks.MissingRequired, "initial_option")
}

func TestTaskURLSources(t *testing.T) {
	for _, sources := range []any{"bad", []any{slackblocks.Object{"type": "image"}}, []any{slackblocks.Object{"type": "url", "url": false, "text": "Docs"}}} {
		task := slackblocks.Object{"task_id": "read", "title": "Read", "status": "complete", "sources": sources}
		plan := slackblocks.Object{"type": "plan", "title": "Plan", "tasks": []any{task}}
		if err := slackblocks.Validate(plan); err == nil {
			t.Fatal("accepted invalid plan source", sources)
		}
		task["type"] = "task_card"
		if err := slackblocks.Validate(task); err == nil {
			t.Fatal("accepted invalid task source", sources)
		}
	}
}
