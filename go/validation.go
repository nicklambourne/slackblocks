package slackblocks

import (
	"encoding/json"
	"fmt"
	"math"
	"regexp"
	"sort"
	"unicode/utf8"
)

var requiredFields = map[string][]string{
	"citation": {"url", "text", "details"},
	"color":    {"value"}, "rich_text_file": {"file_id"}, "canvas_message_unfurl": {"root_message_ts", "root_message_channel"},
	"date":                   {"timestamp", "format"},
	"actions":                {"elements"},
	"alert":                  {"text"},
	"auth_provider":          {"value", "name", "is_connected"},
	"area":                   {"series", "axis_config"},
	"bar":                    {"series", "axis_config"},
	"button":                 {"text"},
	"carousel":               {"elements"},
	"channel":                {"channel_id"},
	"checkboxes":             {"options"},
	"container":              {"child_blocks"},
	"layout":                 {"label", "rows"},
	"context":                {"elements"},
	"context_actions":        {"elements"},
	"data_table":             {"rows", "caption"},
	"data_visualization":     {"title", "chart"},
	"emoji":                  {"name"},
	"feedback_buttons":       {"positive_button", "negative_button"},
	"file":                   {"external_id", "source"},
	"header":                 {"text"},
	"home":                   {"blocks"},
	"icon":                   {"name"},
	"icon_button":            {"text", "icon"},
	"image":                  {"alt_text"},
	"input":                  {"label", "element"},
	"line":                   {"series", "axis_config"},
	"link":                   {"url"},
	"markdown":               {"text"},
	"modal":                  {"title", "blocks"},
	"number_input":           {"is_decimal_allowed"},
	"overflow":               {"options"},
	"pie":                    {"segments"},
	"plan":                   {"title", "tasks"},
	"radio_buttons":          {"options"},
	"raw_number":             {"value", "text"},
	"raw_text":               {"text"},
	"rich_text":              {"elements"},
	"rich_text_input":        {"action_id"},
	"rich_text_list":         {"style", "elements"},
	"rich_text_preformatted": {"elements"},
	"rich_text_quote":        {"elements"},
	"rich_text_section":      {"elements"},
	"table":                  {"rows"},
	"task_card":              {"task_id", "title", "status"},
	"text":                   {"text"},
	"url":                    {"url", "text"},
	"user":                   {"user_id"},
	"usergroup":              {"usergroup_id"},
	"video":                  {"alt_text", "thumbnail_url", "title", "video_url"},
	"workflow_button":        {"text", "workflow", "action_id"},
}

var inputElementTypes = stringSet(
	"plain_text_input", "number_input", "checkboxes", "radio_buttons", "datepicker",
	"datetimepicker", "timepicker", "channels_select", "multi_channels_select",
	"conversations_select", "multi_conversations_select", "external_select",
	"multi_external_select", "static_select", "multi_static_select", "users_select",
	"multi_users_select", "rich_text_input", "email_text_input", "url_text_input", "file_input",
)

var confirmTypes = stringSet(
	"button", "channels_select", "checkboxes", "conversations_select", "datepicker",
	"datetimepicker", "external_select", "icon_button", "multi_channels_select",
	"multi_conversations_select", "multi_external_select", "multi_static_select",
	"multi_users_select", "overflow", "radio_buttons", "static_select", "timepicker",
	"users_select", "workflow_button",
)

var inputPlaceholderMaxLengths = map[string]int{
	"external_select":            limitSelectPlaceholderMaxLength,
	"multi_external_select":      limitSelectPlaceholderMaxLength,
	"users_select":               limitSelectPlaceholderMaxLength,
	"multi_users_select":         limitSelectPlaceholderMaxLength,
	"channels_select":            limitSelectPlaceholderMaxLength,
	"multi_channels_select":      limitSelectPlaceholderMaxLength,
	"conversations_select":       limitSelectPlaceholderMaxLength,
	"multi_conversations_select": limitSelectPlaceholderMaxLength,

	"plain_text_input": limitPlainTextInputPlaceholderMaxLength,
	"email_text_input": limitEmailInputPlaceholderMaxLength,
	"url_text_input":   limitURLInputPlaceholderMaxLength,
	"number_input":     limitNumberInputPlaceholderMaxLength,
	"datepicker":       limitDatePickerPlaceholderMaxLength,
	"timepicker":       limitTimePickerPlaceholderMaxLength,
	"rich_text_input":  limitRichTextInputPlaceholderMaxLength,
}

var dateShapePattern = regexp.MustCompile(`^[0-9]{4}-[0-9]{2}-[0-9]{2}$`)
var timeShapePattern = regexp.MustCompile(`^([01][0-9]|2[0-3]):[0-5][0-9]$`)

var attachmentColorPattern = regexp.MustCompile(`^#[0-9a-fA-F]{6}$`)

var slackFileIDPattern = regexp.MustCompile(`^F[A-Z0-9]{8,}$`)

var slackIconNames = stringSet(
	"archive", "book", "bookmark", "bot", "bug", "calendar", "call", "caret-left",
	"caret-right", "check", "clipboard", "code", "comment", "compass", "copy", "cube",
	"download", "edit", "email", "eye-closed", "eye-open", "file", "flag", "folder", "gear",
	"globe", "heart", "help", "image", "info", "key", "lightbulb", "link", "map", "mobile",
	"new-window", "pin", "plus", "refine", "refresh", "rocket", "save", "screen", "share",
	"sparkle", "star", "star-filled", "tag", "thumbs-down", "thumbs-up", "trash", "upload",
	"user", "warning",
)

var (
	contextElementTypes = stringSet("plain_text", "mrkdwn", "image")
	alertLevels         = stringSet("default", "info", "warning", "error", "success")
	containerWidths     = stringSet("narrow", "standard", "wide", "full")
	taskStatuses        = stringSet("pending", "in_progress", "complete", "error")
	conversationTypes   = stringSet("im", "mpim", "private", "public")
	multiSelectTypes    = stringSet("multi_channels_select", "multi_conversations_select", "multi_external_select", "multi_static_select", "multi_users_select")
	tableCellTypes      = stringSet("raw_text", "raw_number", "rich_text")
	dataTableCellTypes  = stringSet("raw_text", "rich_text", "raw_number")
)

var surfaceBlocks = map[string]map[string]bool{
	"message": stringSet("layout", "actions", "card", "carousel", "container", "context", "context_actions", "data_table", "data_visualization", "divider", "file", "header", "image", "input", "markdown", "plan", "rich_text", "section", "table", "task_card", "video"),
	"modal":   stringSet("actions", "alert", "auth_provider", "card", "context", "divider", "header", "image", "input", "layout", "markdown", "rich_text", "section", "table", "video"),
	"home":    stringSet("actions", "alert", "auth_provider", "card", "carousel", "container", "context", "data_table", "data_visualization", "divider", "header", "image", "input", "layout", "markdown", "rich_text", "section", "table", "video"),
}

func stringSet(values ...string) map[string]bool {
	set := make(map[string]bool, len(values))
	for _, value := range values {
		set[value] = true
	}
	return set
}

// Validate recursively checks a Slack wire object.
func Validate(object Object) error { return validateObject(object, "") }

func validateCitationDetails(object Object, path string, expected string) error {
	tag, _ := object["citation_type"].(string)
	_, hasType := object["type"]
	if hasType || (expected != "" && expected != tag) {
		return validationError(TypeMismatch, child(path, "citation_type"), "expected a citation source")
	}
	for _, key := range []string{"url", "text"} {
		if _, present := object[key]; present {
			return validationError(TypeMismatch, child(path, key), "field belongs on the citation")
		}
	}
	var required, optional []string
	for _, source := range []struct {
		tag                string
		required, optional []string
	}{
		{"file", []string{"file_id"}, []string{"descriptor"}},
		{"external", []string{"app_name", "app_icon_url"}, nil},
		{"web", []string{"display_name"}, []string{"title", "snippet"}},
		{"message", []string{"channel", "message_ts"}, nil},
		{"memory", []string{"memory_id"}, nil},
	} {
		if source.tag == tag {
			required, optional = source.required, source.optional
			continue
		}
		for _, key := range append(source.required, source.optional...) {
			if _, present := object[key]; present {
				return validationError(TypeMismatch, child(path, key), "field belongs to a different citation source")
			}
		}
	}
	if required == nil {
		return validationError(TypeMismatch, child(path, "citation_type"), "expected a citation source")
	}
	return citationStrings(object, path, required, optional)
}

func citationStrings(object Object, path string, required, optional []string) error {
	for i, key := range append(required, optional...) {
		raw, ok := object[key]
		if !ok {
			if i < len(required) {
				return validationError(MissingRequired, child(path, key), "required field is missing")
			}
			continue
		}
		text, ok := raw.(string)
		if !ok {
			return validationError(TypeMismatch, child(path, key), "expected a string")
		}
		if err := stringLength(text, child(path, key), 1, 0); err != nil {
			return err
		}
	}
	return nil
}

func validateBuilder(name string, object Object) error {
	switch name {
	case "FileCitationDetails":
		return validateCitationDetails(object, name, "file")
	case "ExternalCitationDetails":
		return validateCitationDetails(object, name, "external")
	case "WebCitationDetails":
		return validateCitationDetails(object, name, "web")
	case "MessageCitationDetails":
		return validateCitationDetails(object, name, "message")
	case "MemoryCitationDetails":
		return validateCitationDetails(object, name, "memory")
	case "LayoutRow":
		return validateLayoutRow(object, name)
	case "LayoutItem":
		return validateLayoutItem(object, name)
	case "Confirmation":
		return validateConfirmation(object, name)
	case "ColumnSettings":
		return validateEnumField(object, "align", name, "left", "center", "right")
	case "Option":
		return validateOption(object, name)
	case "OptionGroup":
		label, ok := object["label"]
		if !ok {
			return validationError(MissingRequired, name, "expected label")
		}
		if err := textLength(label, child(name, "label.text"), 0, limitOptionGroupLabelMaxLength); err != nil {
			return err
		}
		options, err := sliceAt(object["options"], child(name, "options"))
		if err != nil {
			return err
		}
		if err := sliceLength(options, child(name, "options"), limitOptionGroupOptionsMinItems, limitOptionGroupOptionsMaxItems); err != nil {
			return err
		}
		for index, value := range options {
			option, err := objectAt(value, fmt.Sprintf("%s[%d]", child(name, "options"), index))
			if err != nil {
				return err
			}
			if err := validateOption(option, fmt.Sprintf("%s[%d]", child(name, "options"), index)); err != nil {
				return err
			}
		}
	case "ConversationFilter":
		if _, include := object["include"]; !include {
			if _, external := object["exclude_external_shared_channels"]; !external {
				if _, bots := object["exclude_bot_users"]; !bots {
					return validationError(MissingRequired, name, "expected at least one filter field")
				}
			}
		}
		if raw, ok := object["include"]; ok {
			include, err := sliceAt(raw, child(name, "include"))
			if err != nil {
				return err
			}
			if err := sliceLength(include, child(name, "include"), limitConversationFilterIncludeMinItems, 0); err != nil {
				return err
			}
			for index, value := range include {
				if kind, ok := value.(string); !ok || !conversationTypes[kind] {
					return validationError(TypeMismatch, fmt.Sprintf("%s[%d]", child(name, "include"), index), "expected im, mpim, private, or public")
				}
			}
		}
	case "InputParameter":
		if _, ok := object["name"]; !ok {
			return validationError(MissingRequired, name, "expected name")
		}
		if _, ok := object["value"]; !ok {
			return validationError(MissingRequired, name, "expected value")
		}
	case "Trigger":
		if _, ok := object["url"]; !ok {
			return validationError(MissingRequired, name, "expected url")
		}
	case "Workflow":
		if _, ok := object["trigger"]; !ok {
			return validationError(MissingRequired, name, "expected trigger")
		}
	case "DispatchActionConfiguration":
		raw, ok := object["trigger_actions_on"]
		if !ok {
			return validationError(MissingRequired, child(name, "trigger_actions_on"), "expected trigger_actions_on")
		}
		triggers, err := sliceAt(raw, child(name, "trigger_actions_on"))
		if err != nil {
			return err
		}
		return sliceLength(triggers, child(name, "trigger_actions_on"), limitDispatchActionConfigurationTriggerActionsOnMinItems, limitDispatchActionConfigurationTriggerActionsOnMaxItems)
	case "SlackFile":
		return validateSlackFile(object, name)
	case "ChartSegment":
		return validateLabelValue(object, name, limitDataVisualizationSegmentLabelMaxLength, true)
	case "DataPoint":
		return validateLabelValue(object, name, limitDataVisualizationPointLabelMaxLength, false)
	case "DataSeries":
		nameValue, ok := object["name"].(string)
		if !ok {
			return validationError(MissingRequired, name, "expected name")
		}
		if err := stringLength(nameValue, child(name, "name"), 0, limitDataVisualizationSeriesNameMaxLength); err != nil {
			return err
		}
		data, err := sliceAt(object["data"], child(name, "data"))
		if err != nil {
			return err
		}
		return sliceLength(data, child(name, "data"), limitDataVisualizationDataMinItems, limitDataVisualizationDataMaxItems)
	case "AxisConfig":
		categories, err := sliceAt(object["categories"], child(name, "categories"))
		if err != nil {
			return err
		}
		if err := sliceLength(categories, child(name, "categories"), limitDataVisualizationCategoriesMinItems, limitDataVisualizationCategoriesMaxItems); err != nil {
			return err
		}
		seen := map[string]bool{}
		for index, raw := range categories {
			category, ok := raw.(string)
			if !ok {
				return validationError(TypeMismatch, fmt.Sprintf("%s[%d]", child(name, "categories"), index), "expected a string")
			}
			if err := stringLength(category, fmt.Sprintf("%s[%d]", child(name, "categories"), index), 0, limitDataVisualizationCategoryLabelMaxLength); err != nil {
				return err
			}
			if seen[category] {
				return validationError(InvalidUsage, child(name, "categories"), "expected unique labels")
			}
			seen[category] = true
		}
		for _, field := range []string{"x_label", "y_label"} {
			if value, ok := object[field].(string); ok {
				if err := stringLength(value, child(name, field), 0, limitDataVisualizationAxisLabelMaxLength); err != nil {
					return err
				}
			}
		}
	case "FeedbackButton":
		if _, ok := object["text"]; !ok {
			return validationError(MissingRequired, name, "expected text")
		}
		if _, ok := object["value"]; !ok {
			return validationError(MissingRequired, name, "expected value")
		}
		if err := textLength(object["text"], child(name, "text.text"), 0, limitFeedbackButtonTextMaxLength); err != nil {
			return err
		}
		if value, ok := object["value"].(string); ok {
			if err := stringLength(value, child(name, "value"), 0, limitFeedbackButtonValueMaxLength); err != nil {
				return err
			}
		}
		if label, ok := object["accessibility_label"].(string); ok {
			if err := stringLength(label, child(name, "accessibility_label"), 0, limitFeedbackButtonAccessibilityLabelMaxLength); err != nil {
				return err
			}
		}
	case "Attachment":
		if _, ok := object["blocks"]; !ok {
			return validationError(MissingRequired, child(name, "blocks"), "expected blocks")
		}
		if color, ok := object["color"].(string); ok && color != "good" && color != "warning" && color != "danger" && !attachmentColorPattern.MatchString(color) {
			return validationError(TypeMismatch, child(name, "color"), "expected a six-digit hex color or Slack alias")
		}
	case "Message":
		rawChannel, present := object["channel"]
		if !present {
			return validationError(MissingRequired, child(name, "channel"), "expected channel")
		}
		channel, ok := rawChannel.(string)
		if !ok {
			return validationError(TypeMismatch, child(name, "channel"), "expected a string")
		}
		if err := stringLength(channel, child(name, "channel"), limitMessageChannelMinLength, 0); err != nil {
			return err
		}
		return validateMessageCollections(object, name)
	case "MessageResponse", "WebhookMessage":
		if err := validateEnumField(object, "response_type", name, "in_channel", "ephemeral"); err != nil {
			return err
		}
		return validateMessageCollections(object, name)
	}
	return nil
}

func validateObject(object Object, path string) error {
	return validateObjectContext(object, path, false)
}

func validateObjectContext(object Object, path string, inline bool) error {
	typeName, _ := object["type"].(string)
	if inline && typeName == "file" {
		typeName = "rich_text_file"
	}
	switch typeName {
	case "text", "link":
		if err := validateInlineStyle(object, path, "bold", "italic", "strike", "code", "highlight", "client_highlight", "underline", "unlink"); err != nil {
			return err
		}
	case "channel", "user", "usergroup":
		if style, ok := object["style"].(Object); ok {
			if _, present := style["underline"]; present {
				return validationError(TypeMismatch, child(path, "style.underline"), "underline is not supported by this element")
			}
		}
	}
	for _, field := range requiredFields[typeName] {
		if _, ok := object[field]; !ok {
			return validationError(MissingRequired, path, "expected %s", field)
		}
	}
	if typeName == "rich_text_preformatted" || typeName == "rich_text" || typeName == "rich_text_list" {
		elements, err := sliceAt(object["elements"], child(path, "elements"))
		if err != nil {
			return err
		}
		for index, raw := range elements {
			location := fmt.Sprintf("%s[%d]", child(path, "elements"), index)
			element, err := objectAt(raw, location)
			if err != nil {
				return err
			}
			kind := objectType(element)
			if kind == "date" || kind == "color" || kind == "file" || kind == "citation" || kind == "canvas_message_unfurl" || (kind == "emoji" && element["style"] != nil) {
				return validationError(TypeMismatch, location, "inline elements require a rich text section or quote")
			}
		}
	}
	switch typeName {
	case "citation":
		if path != "" && !inline {
			return validationError(TypeMismatch, path, "citations require a rich text section or quote")
		}
		if err := citationStrings(object, path, []string{"url", "text"}, nil); err != nil {
			return err
		}
		details, ok := object["details"].(Object)
		if !ok {
			return validationError(TypeMismatch, child(path, "details"), "expected a citation source")
		}
		if err := validateCitationDetails(details, child(path, "details"), ""); err != nil {
			return err
		}
		if raw, ok := object["index"]; ok {
			n, valid := number(raw)
			if !valid || math.IsNaN(n) || math.IsInf(n, 0) {
				return validationError(TypeMismatch, child(path, "index"), "expected a finite number")
			}
		}
		for _, key := range []string{"from_llm", "is_slack_url"} {
			if raw, ok := object[key]; ok {
				if _, ok := raw.(bool); !ok {
					return validationError(TypeMismatch, child(path, key), "expected a boolean")
				}
			}
		}
	case "color", "rich_text_file", "canvas_message_unfurl":
		fields := []string{"value"}
		if typeName == "rich_text_file" {
			fields = []string{"file_id", "text", "url"}
		}
		if typeName == "canvas_message_unfurl" {
			fields = []string{"root_message_ts", "root_message_channel"}
		}
		for _, field := range fields {
			raw, present := object[field]
			if !present {
				continue
			}
			text, ok := raw.(string)
			if !ok {
				return validationError(TypeMismatch, child(path, field), "expected a string")
			}
			if err := stringLength(text, child(path, field), 1, 0); err != nil {
				return err
			}
		}
		if raw, present := object["is_skill_invocation"]; present && typeName == "rich_text_file" {
			if _, ok := raw.(bool); !ok {
				return validationError(TypeMismatch, child(path, "is_skill_invocation"), "expected a boolean")
			}
		}
		if err := validateInlineStyle(object, path, "bold", "italic", "strike", "highlight", "client_highlight", "underline", "unlink"); err != nil {
			return err
		}
	case "date":
		timestamp, ok := number(object["timestamp"])
		if !ok || math.IsNaN(timestamp) || math.IsInf(timestamp, 0) || math.Trunc(timestamp) != timestamp {
			return validationError(TypeMismatch, child(path, "timestamp"), "expected whole Unix seconds")
		}
		for _, field := range []string{"format", "timezone", "url", "fallback"} {
			raw, present := object[field]
			if !present && field != "format" {
				continue
			}
			text, ok := raw.(string)
			if !ok {
				return validationError(TypeMismatch, child(path, field), "expected a string")
			}
			if err := stringLength(text, child(path, field), 1, 0); err != nil {
				return err
			}
		}
		if err := validateInlineStyle(object, path, "bold", "italic", "strike", "code", "highlight", "client_highlight", "underline", "unlink"); err != nil {
			return err
		}
	case "emoji":
		if err := validateInlineStyle(object, path, "bold", "italic", "strike", "highlight", "client_highlight", "underline", "unlink"); err != nil {
			return err
		}
	case "channel":
		if raw, present := object["tab_id"]; present {
			value, ok := raw.(string)
			if !ok {
				return validationError(TypeMismatch, child(path, "tab_id"), "expected a string")
			}
			if err := stringLength(value, child(path, "tab_id"), 1, 0); err != nil {
				return err
			}
		}
	case "button", "workflow_button":
		if err := validateEnumField(object, "style", path, "primary", "danger"); err != nil {
			return err
		}
	case "rich_text_list":
		if err := validateEnumField(object, "style", path, "bullet", "ordered"); err != nil {
			return err
		}
	}
	if blockID, ok := object["block_id"].(string); ok {
		if err := stringLength(blockID, child(path, "block_id"), 0, limitBlockIDMaxLength); err != nil {
			return err
		}
	}
	if actionID, ok := object["action_id"].(string); ok {
		if err := stringLength(actionID, child(path, "action_id"), 0, limitActionIDMaxLength); err != nil {
			return err
		}
	}
	if confirmTypes[typeName] {
		if confirm, ok := object["confirm"]; ok {
			value, err := objectAt(confirm, child(path, "confirm"))
			if err != nil {
				return err
			}
			if err := validateConfirmation(value, child(path, "confirm")); err != nil {
				return err
			}
		}
	}
	if maximum, ok := inputPlaceholderMaxLengths[typeName]; ok {
		if placeholder, ok := object["placeholder"]; ok {
			if err := textLength(placeholder, child(path, "placeholder.text"), 0, maximum); err != nil {
				return err
			}
		}
	}
	if typeName == "multi_external_select" {
		if _, present := object["focus_on_load"]; present {
			return validationError(InvalidUsage, child(path, "focus_on_load"), "unsupported for external multi-select menus; omit this field")
		}
	}
	if typeName == "external_select" || typeName == "multi_external_select" {
		if err := numberBetween(object, "min_query_length", path, limitSelectMinQueryLengthMin, math.MaxInt); err != nil {
			return err
		}
	}
	if typeName == "datepicker" || typeName == "timepicker" {
		field, pattern := "initial_date", dateShapePattern
		if typeName == "timepicker" {
			field, pattern = "initial_time", timeShapePattern
		}
		if value, present := object[field]; present {
			if text, ok := value.(string); !ok || !pattern.MatchString(text) {
				return validationError(TypeMismatch, child(path, field), "invalid date/time format")
			}
		}
	}
	if multiSelectTypes[typeName] {
		if err := numberBetween(object, "max_selected_items", path, limitMultiSelectMaxSelectedItemsMin, math.MaxInt); err != nil {
			return err
		}
	}
	if typeName == "conversations_select" || typeName == "multi_conversations_select" {
		if raw, ok := object["filter"]; ok {
			filter, err := objectAt(raw, child(path, "filter"))
			if err != nil {
				return err
			}
			if err := validateBuilder("ConversationFilter", filter); err != nil {
				return err
			}
		}
	}
	if config, ok := object["dispatch_action_config"]; ok {
		value, err := objectAt(config, child(path, "dispatch_action_config"))
		if err != nil {
			return err
		}
		if err := validateBuilder("DispatchActionConfiguration", value); err != nil {
			return err
		}
	}

	if inputElementTypes[typeName] || typeName == "button" || typeName == "workflow_button" || typeName == "feedback_buttons" || typeName == "icon_button" || typeName == "overflow" {
		flag, present := object["disabled"]
		if _, ok := flag.(bool); present && !ok {
			return validationError(TypeMismatch, child(path, "disabled"), "expected a boolean")
		}
		if raw, ok := object["disabled_reason"]; ok {
			if !present {
				return validationError(MissingRequired, child(path, "disabled"), "required with disabled_reason")
			}
			if flag != true {
				return validationError(InvalidUsage, child(path, "disabled"), "disabled_reason requires disabled to be true")
			}
			location := child(path, "disabled_reason")
			reason, err := objectAt(raw, location)
			if err != nil {
				return err
			}
			if objectType(reason) != "plain_text" {
				return validationError(TypeMismatch, location, "expected plain text")
			}
			if emoji, ok := reason["emoji"]; ok {
				if _, valid := emoji.(bool); !valid {
					return validationError(TypeMismatch, child(location, "emoji"), "expected a boolean")
				}
			}
			if _, ok := reason["verbatim"]; ok {
				return validationError(TypeMismatch, child(location, "verbatim"), "verbatim is only valid for mrkdwn")
			}
			if err := textLength(reason, child(location, "text"), 1, limitElementDisabledReasonMaxLength); err != nil {
				return err
			}
		}
	}
	switch typeName {
	case "raw_number":
		if err := textLength(object, child(path, "text"), 1, 0); err != nil {
			return err
		}
		if value, ok := object["value"].(json.Number); ok && !jsonNumberPattern.MatchString(string(value)) {
			return validationError(TypeMismatch, child(path, "value"), "expected valid JSON number syntax")
		}
	case "plain_text", "mrkdwn":
		return textLength(object, child(path, "text"), limitTextMinLength, limitTextMaxLength)
	case "icon":
		name, ok := object["name"].(string)
		if !ok || !slackIconNames[name] {
			return validationError(TypeMismatch, child(path, "name"), "unknown Slack icon")
		}
	case "section":
		_, hasText := object["text"]
		fieldsValue, hasFields := object["fields"]
		var fields []any
		if hasFields {
			var err error
			fields, err = sliceAt(fieldsValue, child(path, "fields"))
			if err != nil {
				return err
			}
		}
		if !hasText && len(fields) == 0 {
			return validationError(MissingRequired, path, "expected text, fields, or both")
		}
		if hasText {
			if err := textLength(object["text"], child(path, "text.text"), 0, limitSectionTextMaxLength); err != nil {
				return err
			}
		}
		if hasFields {
			if err := sliceLength(fields, child(path, "fields"), 0, limitSectionFieldsMaxItems); err != nil {
				return err
			}
			for index, field := range fields {
				if err := textLength(field, fmt.Sprintf("%s[%d].text", child(path, "fields"), index), 0, limitSectionFieldsItemMaxLength); err != nil {
					return err
				}
			}
		}
	case "header":
		return textLength(object["text"], child(path, "text.text"), 0, limitHeaderTextMaxLength)
	case "button", "workflow_button":
		if typeName == "button" {
			for _, field := range []string{"agent_prompt", "agent_prompt_display"} {
				if value, present := object[field]; present {
					if _, ok := value.(string); !ok {
						return validationError(TypeMismatch, child(path, field), "expected a string")
					}
				}
			}
			if prompt, ok := object["agent_prompt"].(string); ok {
				if err := stringLength(prompt, child(path, "agent_prompt"), 0, limitButtonAgentPromptMaxLength); err != nil {
					return err
				}
			}
			if _, display := object["agent_prompt_display"]; display {
				if _, prompt := object["agent_prompt"]; !prompt {
					return validationError(MissingRequired, child(path, "agent_prompt"), "required when agent_prompt_display is supplied")
				}
			}
		}
		textMaximum, labelMaximum := limitButtonTextMaxLength, limitButtonAccessibilityLabelMaxLength
		if typeName == "workflow_button" {
			textMaximum, labelMaximum = limitWorkflowButtonTextMaxLength, limitWorkflowButtonAccessibilityLabelMaxLength
		}
		if err := textLength(object["text"], child(path, "text.text"), 0, textMaximum); err != nil {
			return err
		}
		for field, maximum := range map[string]int{"url": limitButtonURLMaxLength, "value": limitButtonValueMaxLength, "accessibility_label": labelMaximum} {
			if value, ok := object[field].(string); ok {
				if err := stringLength(value, child(path, field), 0, maximum); err != nil {
					return err
				}
			}
		}
	case "icon_button":
		if object["icon"] != "trash" {
			return validationError(TypeMismatch, child(path, "icon"), "expected trash")
		}
		if value, ok := object["value"].(string); ok {
			if err := stringLength(value, child(path, "value"), 0, limitIconButtonValueMaxLength); err != nil {
				return err
			}
		}
		if label, ok := object["accessibility_label"].(string); ok {
			if err := stringLength(label, child(path, "accessibility_label"), 0, limitIconButtonAccessibilityLabelMaxLength); err != nil {
				return err
			}
		}
		if users, ok := object["visible_to_user_ids"].([]any); ok {
			if err := sliceLength(users, child(path, "visible_to_user_ids"), 0, limitIconButtonVisibleToUserIDsMaxItems); err != nil {
				return err
			}
		}
	case "feedback_buttons":
		for _, field := range []string{"positive_button", "negative_button"} {
			button, err := objectAt(object[field], child(path, field))
			if err != nil {
				return err
			}
			if err := validateBuilder("FeedbackButton", button); err != nil {
				return err
			}
		}
	case "file_input":
		if value, ok := number(object["max_files"]); ok && (value < limitFileInputMaxFilesMin || value > limitFileInputMaxFilesMax) {
			return validationError(OutOfRange, child(path, "max_files"), "expected a value between %d and %d", limitFileInputMaxFilesMin, limitFileInputMaxFilesMax)
		}
	case "plain_text_input":
		minimum, hasMin := number(object["min_length"])
		maximum, hasMax := number(object["max_length"])
		if hasMin && hasMax && minimum > maximum {
			return validationError(OutOfRange, child(path, "min_length"), "cannot exceed max_length")
		}
		if value, ok := number(object["max_length"]); ok && value > limitPlainTextInputMaxLengthMax {
			return validationError(OutOfRange, child(path, "max_length"), "exceeds maximum %d", limitPlainTextInputMaxLengthMax)
		}
		if err := numberBetween(object, "max_length", path, limitPlainTextInputMaxLengthMin, limitPlainTextInputMaxLengthMax); err != nil {
			return err
		}
		if err := numberBetween(object, "min_length", path, limitPlainTextInputMinLengthMin, limitPlainTextInputMinLengthMax); err != nil {
			return err
		}
	case "rich_text_input":
		if err := numberBetween(object, "min_lines", path, limitRichTextInputMinLinesMin, limitRichTextInputMinLinesMax); err != nil {
			return err
		}
		if err := numberBetween(object, "max_lines", path, limitRichTextInputMaxLinesMin, limitRichTextInputMaxLinesMax); err != nil {
			return err
		}
	case "rich_text_list":
		if err := integerBetween(object, "indent", path, limitRichTextListIndentMin, limitRichTextListIndentMax); err != nil {
			return err
		}
		if err := integerBetween(object, "offset", path, limitRichTextListOffsetMin, math.MaxInt); err != nil {
			return err
		}
		if err := integerBetween(object, "border", path, limitRichTextListBorderMin, limitRichTextListBorderMax); err != nil {
			return err
		}
	case "rich_text_quote":
		if err := integerBetween(object, "border", path, limitRichTextQuoteBorderMin, limitRichTextQuoteBorderMax); err != nil {
			return err
		}
	case "rich_text_preformatted":
		if err := integerBetween(object, "border", path, limitRichTextPreformattedBorderMin, limitRichTextPreformattedBorderMax); err != nil {
			return err
		}
	case "overflow", "checkboxes", "radio_buttons":
		options, err := sliceAt(object["options"], child(path, "options"))
		if err != nil {
			return err
		}
		minimumOptions, maximumOptions := limitCheckboxesOptionsMinItems, limitCheckboxesOptionsMaxItems
		switch typeName {
		case "overflow":
			minimumOptions, maximumOptions = limitOverflowOptionsMinItems, limitOverflowOptionsMaxItems
		case "radio_buttons":
			minimumOptions, maximumOptions = limitRadioButtonsOptionsMinItems, limitRadioButtonsOptionsMaxItems
		}
		if err := sliceLength(options, child(path, "options"), minimumOptions, maximumOptions); err != nil {
			return err
		}
		if err := validateOptions(options, child(path, "options")); err != nil {
			return err
		}
	case "static_select", "multi_static_select":
		if raw, ok := object["initial_option"]; ok && typeName == "static_select" {
			location := child(path, "initial_option")
			option, err := objectAt(raw, location)
			if err != nil {
				return err
			}
			if err := validateOption(option, location); err != nil {
				return err
			}
		}
		if raw, ok := object["show_search_input"]; ok && typeName == "static_select" {
			if _, ok := raw.(bool); !ok {
				return validationError(TypeMismatch, child(path, "show_search_input"), "expected a boolean")
			}
		}
		_, hasOptions := object["options"]
		_, hasGroups := object["option_groups"]
		if hasOptions && hasGroups {
			return validationError(MutuallyExclusive, path, "options and option_groups cannot be provided together")
		}
		if hasOptions {
			options, err := sliceAt(object["options"], child(path, "options"))
			if err != nil {
				return err
			}
			if err := sliceLength(options, child(path, "options"), limitSelectOptionsMinItems, limitSelectOptionsMaxItems); err != nil {
				return err
			}
			if err := validateOptions(options, child(path, "options")); err != nil {
				return err
			}
		}
		if hasGroups {
			groups, err := sliceAt(object["option_groups"], child(path, "option_groups"))
			if err != nil {
				return err
			}
			if err := sliceLength(groups, child(path, "option_groups"), limitSelectOptionGroupsMinItems, limitSelectOptionGroupsMaxItems); err != nil {
				return err
			}
			for index, raw := range groups {
				group, err := objectAt(raw, fmt.Sprintf("%s[%d]", child(path, "option_groups"), index))
				if err != nil {
					return err
				}
				if err := validateBuilder("OptionGroup", group); err != nil {
					return err
				}
			}
		}
		if placeholder, ok := object["placeholder"]; ok {
			if err := textLength(placeholder, child(path, "placeholder.text"), 0, limitSelectPlaceholderMaxLength); err != nil {
				return err
			}
		}
	case "number_input":
		bounds := map[string]string{}
		for _, field := range []string{"min_value", "max_value"} {
			if raw, exists := object[field]; exists {
				text, ok := raw.(string)
				if !ok || !decimalBoundPattern.MatchString(text) {
					return validationError(TypeMismatch, child(path, field), "expected a numeric string")
				}
				bounds[field] = text
			}
		}
		minimum, hasMin := bounds["min_value"]
		maximum, hasMax := bounds["max_value"]
		if hasMin && hasMax && compareDecimal(minimum, maximum) > 0 {
			return validationError(OutOfRange, path, "min_value cannot exceed max_value")
		}
	case "image":
		_, imageURL := object["image_url"]
		_, slackFile := object["slack_file"]
		if !imageURL && !slackFile {
			return validationError(MissingRequired, path, "expected image_url or slack_file")
		}
		if imageURL && slackFile {
			return validationError(MutuallyExclusive, path, "image_url and slack_file cannot be provided together")
		}
		if slackFile {
			file, err := objectAt(object["slack_file"], child(path, "slack_file"))
			if err != nil {
				return err
			}
			if err := validateSlackFile(file, child(path, "slack_file")); err != nil {
				return err
			}
		}
		// Image blocks and image elements share the "image" type. Only a block can carry a
		// title or block_id; anything else is checked against the image element's limits.
		urlMaximum, altMaximum := limitImageElementImageURLMaxLength, limitImageElementAltTextMaxLength
		_, title := object["title"]
		_, blockID := object["block_id"]
		if title || blockID {
			urlMaximum, altMaximum = limitImageImageURLMaxLength, limitImageAltTextMaxLength
		}
		if value, ok := object["image_url"].(string); ok {
			if err := stringLength(value, child(path, "image_url"), 0, urlMaximum); err != nil {
				return err
			}
		}
		if value, ok := object["alt_text"].(string); ok {
			if err := stringLength(value, child(path, "alt_text"), 0, altMaximum); err != nil {
				return err
			}
		}
		if title {
			if err := textLength(object["title"], child(path, "title.text"), 0, limitImageTitleMaxLength); err != nil {
				return err
			}
		}
	case "context":
		elements, err := sliceAt(object["elements"], child(path, "elements"))
		if err != nil {
			return err
		}
		if err := sliceLength(elements, child(path, "elements"), 0, limitContextElementsMaxItems); err != nil {
			return err
		}
		for index, raw := range elements {
			element, err := objectAt(raw, fmt.Sprintf("%s[%d]", child(path, "elements"), index))
			if err != nil {
				return err
			}
			if !contextElementTypes[objectType(element)] {
				return validationError(TypeMismatch, fmt.Sprintf("%s[%d]", child(path, "elements"), index), "expected text or image element")
			}
		}
	case "actions":
		elements, err := sliceAt(object["elements"], child(path, "elements"))
		if err != nil {
			return err
		}
		return sliceLength(elements, child(path, "elements"), 0, limitActionsElementsMaxItems)
	case "auth_provider":
		return validateAuthProvider(object, path)
	case "alert":
		if err := textLength(object["text"], child(path, "text.text"), 0, limitAlertTextMaxLength); err != nil {
			return err
		}
		if level, ok := object["level"].(string); ok && !alertLevels[level] {
			return validationError(TypeMismatch, child(path, "level"), "unknown alert level")
		}
	case "card":
		_, hero := object["hero_image"]
		_, title := object["title"]
		_, actions := object["actions"]
		_, body := object["body"]
		if !hero && !title && !actions && !body {
			return validationError(MissingRequired, path, "expected hero_image, title, actions, or body")
		}
		if _, icon := object["icon"]; icon {
			if _, slackIcon := object["slack_icon"]; slackIcon {
				return validationError(MutuallyExclusive, path, "icon and slack_icon cannot be provided together")
			}
		}
		for field, maximum := range map[string]int{"title": limitCardTitleMaxLength, "subtitle": limitCardSubtitleMaxLength, "body": limitCardBodyMaxLength, "subtext": limitCardSubtextMaxLength} {
			if value, ok := object[field]; ok {
				if err := textLength(value, child(path, field+".text"), 0, maximum); err != nil {
					return err
				}
			}
		}
		if values, ok := object["actions"].([]any); ok {
			if err := sliceLength(values, child(path, "actions"), 0, limitCardActionsMaxItems); err != nil {
				return err
			}
		}
	case "carousel":
		values, err := sliceAt(object["elements"], child(path, "elements"))
		if err != nil {
			return err
		}
		if err := sliceLength(values, child(path, "elements"), limitCarouselElementsMinItems, limitCarouselElementsMaxItems); err != nil {
			return err
		}
		for index, raw := range values {
			card, err := objectAt(raw, fmt.Sprintf("%s[%d]", child(path, "elements"), index))
			if err != nil {
				return err
			}
			if objectType(card) != "card" {
				return validationError(TypeMismatch, fmt.Sprintf("%s[%d]", child(path, "elements"), index), "expected a card")
			}
		}
	case "layout":
		if err := validateLayout(object, path); err != nil {
			return err
		}
	case "container":
		if err := validateCompositeDepth(object, path, 0, false); err != nil {
			return err
		}
		_, title := object["title"]
		_, richTitle := object["rich_text_title"]
		if !title && !richTitle {
			return validationError(MissingRequired, path, "expected title or rich_text_title")
		}
		if title {
			if err := textLength(object["title"], child(path, "title.text"), 0, limitContainerTitleMaxLength); err != nil {
				return err
			}
		}
		if value, ok := object["subtitle"]; ok {
			if err := textLength(value, child(path, "subtitle.text"), 0, limitContainerSubtitleMaxLength); err != nil {
				return err
			}
		}
		blocks, err := sliceAt(object["child_blocks"], child(path, "child_blocks"))
		if err != nil {
			return err
		}
		if err := sliceLength(blocks, child(path, "child_blocks"), limitContainerChildBlocksMinItems, limitContainerChildBlocksMaxItems); err != nil {
			return err
		}
		if width, ok := object["width"].(string); ok && !containerWidths[width] {
			return validationError(TypeMismatch, child(path, "width"), "unknown container width")
		}
		if object["default_collapsed"] == true && object["is_collapsible"] != true {
			return validationError(InvalidUsage, child(path, "default_collapsed"), "requires is_collapsible")
		}
		if object["has_header_divider"] == true && object["is_collapsible"] == true {
			return validationError(InvalidUsage, child(path, "has_header_divider"), "requires a non-collapsible container")
		}
	case "context_actions":
		values, err := sliceAt(object["elements"], child(path, "elements"))
		if err != nil {
			return err
		}
		if err := sliceLength(values, child(path, "elements"), 1, limitContextActionsElementsMaxItems); err != nil {
			return err
		}
	case "data_table":
		if err := validateTable(object, path, true); err != nil {
			return err
		}
	case "table":
		if err := validateTable(object, path, false); err != nil {
			return err
		}
	case "data_visualization":
		if title, ok := object["title"].(string); ok {
			if err := stringLength(title, child(path, "title"), 0, limitDataVisualizationTitleMaxLength); err != nil {
				return err
			}
		}
		if _, err := objectAt(object["chart"], child(path, "chart")); err != nil {
			return err
		}
	case "pie":
		segments, err := sliceAt(object["segments"], child(path, "segments"))
		if err != nil {
			return err
		}
		if err := sliceLength(segments, child(path, "segments"), limitDataVisualizationSegmentsMinItems, limitDataVisualizationSegmentsMaxItems); err != nil {
			return err
		}
		for index, raw := range segments {
			segment, err := objectAt(raw, fmt.Sprintf("%s[%d]", child(path, "segments"), index))
			if err != nil {
				return err
			}
			if err := validateLabelValue(segment, fmt.Sprintf("%s[%d]", child(path, "segments"), index), limitDataVisualizationSegmentLabelMaxLength, true); err != nil {
				return err
			}
		}
	case "bar", "area", "line":
		if err := validateSeriesChart(object, path); err != nil {
			return err
		}
	case "task_card":
		if err := validateTaskOptions(object, path); err != nil {
			return err
		}
		if status, ok := object["status"].(string); !ok || !taskStatuses[status] {
			return validationError(TypeMismatch, child(path, "status"), "unknown task status")
		}
		if object["status"] == "pending" {
			return validationError(TypeMismatch, child(path, "status"), "pending is only valid for plan tasks")
		}
	case "plan":
		if err := validatePlanTasks(object["tasks"], child(path, "tasks")); err != nil {
			return err
		}
	case "input":
		if err := textLength(object["label"], child(path, "label.text"), 0, limitInputLabelMaxLength); err != nil {
			return err
		}
		if value, ok := object["hint"]; ok {
			if err := textLength(value, child(path, "hint.text"), 0, limitInputHintMaxLength); err != nil {
				return err
			}
		}
		element, err := objectAt(object["element"], child(path, "element"))
		if err != nil {
			return err
		}
		if !inputElementTypes[objectType(element)] {
			return validationError(TypeMismatch, child(path, "element"), "expected an input-compatible element")
		}
	case "markdown":
		value, _ := object["text"].(string)
		return stringLength(value, child(path, "text"), 0, limitMarkdownTextMaxLength)
	case "video":
		if value, ok := object["alt_text"].(string); ok {
			if err := stringLength(value, child(path, "alt_text"), 0, limitVideoAltTextMaxLength); err != nil {
				return err
			}
		}
		if err := textLength(object["title"], child(path, "title.text"), 0, limitVideoTitleMaxLength); err != nil {
			return err
		}
		for field, maximum := range map[string]int{
			"author_name":       limitVideoAuthorNameMaxLength,
			"provider_name":     limitVideoProviderNameMaxLength,
			"thumbnail_url":     limitVideoThumbnailURLMaxLength,
			"video_url":         limitVideoVideoURLMaxLength,
			"title_url":         limitVideoTitleURLMaxLength,
			"provider_icon_url": limitVideoProviderIconURLMaxLength,
		} {
			if value, ok := object[field].(string); ok {
				if err := stringLength(value, child(path, field), 0, maximum); err != nil {
					return err
				}
			}
		}
		if value, ok := object["description"]; ok {
			if err := textLength(value, child(path, "description.text"), 0, limitVideoDescriptionMaxLength); err != nil {
				return err
			}
		}
	case "modal", "home":
		blocks, err := sliceAt(object["blocks"], child(path, "blocks"))
		if err != nil {
			return err
		}
		if err := sliceLength(blocks, child(path, "blocks"), 0, limitViewBlocksMaxItems); err != nil {
			return err
		}
		if err := validateSurface(blocks, typeName, child(path, "blocks")); err != nil {
			return err
		}
		if typeName == "home" && chartCount(object["blocks"]) > limitHomeDataVisualizationsMaxItems {
			return validationError(LengthExceeded, path, "Home chart count exceeds maximum %d", limitHomeDataVisualizationsMaxItems)
		}
		markdown, _, _ := messageTotals(object["blocks"])
		if markdown > limitMarkdownTotalTextMaxLength {
			return validationError(LengthExceeded, path, "view markdown total exceeds maximum %d", limitMarkdownTotalTextMaxLength)
		}
		if value, ok := object["private_metadata"].(string); ok {
			if err := stringLength(value, child(path, "private_metadata"), 0, limitViewPrivateMetadataMaxLength); err != nil {
				return err
			}
		}
		if value, ok := object["callback_id"].(string); ok {
			if err := stringLength(value, child(path, "callback_id"), 0, limitViewCallbackIDMaxLength); err != nil {
				return err
			}
		}
		if value, ok := object["external_id"].(string); ok {
			if err := stringLength(value, child(path, "external_id"), 0, limitViewExternalIDMaxLength); err != nil {
				return err
			}
		}
		if typeName == "modal" {
			if _, submit := object["submit"]; !submit {
				for _, raw := range blocks {
					if block, ok := raw.(Object); ok && containsInput(block) {
						return validationError(MissingRequired, child(path, "submit"), "required when the modal contains an input block")
					}
				}
			}
			for field, maximum := range map[string]int{"title": limitViewTitleMaxLength, "close": limitViewCloseMaxLength, "submit": limitViewSubmitMaxLength} {
				if value, ok := object[field]; ok {
					if err := textLength(value, child(path, field+".text"), 0, maximum); err != nil {
						return err
					}
				}
			}
		}
	}

	fields := make([]string, 0, len(object))
	for field := range object {
		fields = append(fields, field)
	}
	sort.Strings(fields)
	for _, field := range fields {
		if field == "type" || field == "event_payload" || (typeName == "plan" && field == "tasks") {
			continue
		}
		value := object[field]
		if err := validateNestedContext(value, child(path, field), field == "elements" && (typeName == "rich_text_section" || typeName == "rich_text_quote" || typeName == "rich_text_preformatted")); err != nil {
			return err
		}
	}
	return nil
}

func validateNestedContext(value any, path string, inline bool) error {
	switch typed := value.(type) {
	case Object:
		return validateObjectContext(typed, path, inline)
	case []any:
		for index, nested := range typed {
			if err := validateNestedContext(nested, fmt.Sprintf("%s[%d]", path, index), inline); err != nil {
				return err
			}
		}
	case float64:
		if math.IsNaN(typed) || math.IsInf(typed, 0) {
			return validationError(TypeMismatch, path, "expected a finite number")
		}
	}
	return nil
}

func validateConfirmation(object Object, path string) error {
	if err := validateEnumField(object, "style", path, "primary", "danger"); err != nil {
		return err
	}
	for field, maximum := range map[string]int{"title": limitConfirmationTitleMaxLength, "text": limitConfirmationTextMaxLength, "confirm": limitConfirmationConfirmMaxLength, "deny": limitConfirmationDenyMaxLength} {
		value, ok := object[field]
		if !ok {
			return validationError(MissingRequired, path, "expected %s", field)
		}
		if err := textLength(value, child(path, field+".text"), 0, maximum); err != nil {
			return err
		}
	}
	return nil
}

func validateOption(object Object, path string) error {
	for _, field := range []string{"text", "value"} {
		if _, ok := object[field]; !ok {
			return validationError(MissingRequired, path, "expected %s", field)
		}
	}
	if err := textLength(object["text"], child(path, "text.text"), 0, limitOptionTextMaxLength); err != nil {
		return err
	}
	if value, ok := object["value"].(string); ok {
		if err := stringLength(value, child(path, "value"), 0, limitOptionValueMaxLength); err != nil {
			return err
		}
	}
	if value, ok := object["description"]; ok {
		if err := textLength(value, child(path, "description.text"), 0, limitOptionDescriptionMaxLength); err != nil {
			return err
		}
	}
	if value, ok := object["url"].(string); ok {
		if err := stringLength(value, child(path, "url"), 0, limitOptionURLMaxLength); err != nil {
			return err
		}
	}
	return nil
}

func validateOptions(values []any, path string) error {
	for index, raw := range values {
		option, err := objectAt(raw, fmt.Sprintf("%s[%d]", path, index))
		if err != nil {
			return err
		}
		if err := validateOption(option, fmt.Sprintf("%s[%d]", path, index)); err != nil {
			return err
		}
	}
	return nil
}

func validateTable(object Object, path string, dataTable bool) error {
	rows, err := sliceAt(object["rows"], child(path, "rows"))
	if err != nil {
		return err
	}
	minRows, maxRows, minColumns, maxColumns := 1, limitTableRowsMaxItems, 0, limitTableColumnsMaxItems
	if dataTable {
		minRows, maxRows, minColumns, maxColumns = limitDataTableRowsMinItems, limitDataTableRowsMaxItems, limitDataTableColumnsMinItems, limitDataTableColumnsMaxItems
	}
	if err := sliceLength(rows, child(path, "rows"), minRows, maxRows); err != nil {
		return err
	}
	columns := -1
	contentLength := 0
	for rowIndex, raw := range rows {
		row, ok := raw.([]any)
		if !ok {
			return validationError(TypeMismatch, fmt.Sprintf("%s[%d]", child(path, "rows"), rowIndex), "expected an array")
		}
		if err := sliceLength(row, fmt.Sprintf("%s[%d]", child(path, "rows"), rowIndex), minColumns, maxColumns); err != nil {
			return err
		}
		// Only data tables require every row to have the same number of cells.
		if dataTable {
			if columns < 0 {
				columns = len(row)
			} else if len(row) != columns {
				return validationError(InvalidUsage, fmt.Sprintf("%s[%d]", child(path, "rows"), rowIndex), "column count differs")
			}
		}
		for cellIndex, rawCell := range row {
			cellPath := fmt.Sprintf("%s[%d][%d]", child(path, "rows"), rowIndex, cellIndex)
			cell, err := objectAt(rawCell, cellPath)
			if err != nil {
				return err
			}
			allowed := tableCellTypes
			if dataTable {
				allowed = dataTableCellTypes
			}
			if !allowed[objectType(cell)] {
				return validationError(TypeMismatch, cellPath, "unsupported table cell")
			}
			if dataTable && rowIndex == 0 && objectType(cell) == "rich_text" {
				return validationError(TypeMismatch, cellPath, "header cells cannot contain rich text")
			}
			contentLength += textCharacterCount(cell)
			if dataTable && (objectType(cell) == "raw_text" || objectType(cell) == "raw_number") {
				if text, ok := cell["text"].(string); ok {
					if err := stringLength(text, child(cellPath, "text"), limitDataTableCellTextMinLength, 0); err != nil {
						return err
					}
				}
			}
		}
	}
	if settings, ok := object["column_settings"]; ok {
		if dataTable {
			return validationError(InvalidUsage, child(path, "column_settings"), "data tables do not support column_settings")
		}
		values, err := sliceAt(settings, child(path, "column_settings"))
		if err != nil {
			return err
		}
		if err := sliceLength(values, child(path, "column_settings"), 0, limitTableColumnSettingsMaxItems); err != nil {
			return err
		}
		for index, raw := range values {
			// Slack permits null entries to retain a column's default settings.
			if raw == nil {
				continue
			}
			settingPath := fmt.Sprintf("%s[%d]", child(path, "column_settings"), index)
			setting, err := objectAt(raw, settingPath)
			if err != nil {
				return err
			}
			if err := validateEnumField(setting, "align", settingPath, "left", "center", "right"); err != nil {
				return err
			}
			if wrapped, present := setting["is_wrapped"]; present {
				if _, valid := wrapped.(bool); !valid {
					return validationError(TypeMismatch, child(settingPath, "is_wrapped"), "expected a boolean")
				}
			}
		}
	}
	if !dataTable && contentLength > limitTableContentMaxLength {
		return validationError(LengthExceeded, child(path, "rows"), "table content exceeds maximum %d", limitTableContentMaxLength)
	}
	if dataTable {
		if pageSize, ok := number(object["page_size"]); ok && (pageSize < limitDataTablePageSizeMin || pageSize > limitDataTablePageSizeMax) {
			return validationError(OutOfRange, child(path, "page_size"), "expected a value between %d and %d", limitDataTablePageSizeMin, limitDataTablePageSizeMax)
		}
		if err := numberBetween(object, "row_header_column_index", path, limitDataTableRowHeaderColumnIndexMin, math.MaxInt); err != nil {
			return err
		}
		caption, ok := object["caption"].(string)
		if !ok {
			return validationError(TypeMismatch, child(path, "caption"), "expected a string")
		}
		if err := stringLength(caption, child(path, "caption"), 1, 0); err != nil {
			return err
		}
		if contentLength > limitDataTableContentMaxLength {
			return validationError(LengthExceeded, child(path, "rows"), "content exceeds maximum %d", limitDataTableContentMaxLength)
		}
	}
	return nil
}

func validateSeriesChart(object Object, path string) error {
	series, err := sliceAt(object["series"], child(path, "series"))
	if err != nil {
		return err
	}
	if err := sliceLength(series, child(path, "series"), limitDataVisualizationSeriesMinItems, limitDataVisualizationSeriesMaxItems); err != nil {
		return err
	}
	axis, err := objectAt(object["axis_config"], child(path, "axis_config"))
	if err != nil {
		return err
	}
	if err := validateBuilder("AxisConfig", axis); err != nil {
		return err
	}
	categories, _ := axis["categories"].([]any)
	categorySet := map[string]bool{}
	for _, raw := range categories {
		if value, ok := raw.(string); ok {
			categorySet[value] = true
		}
	}
	names := map[string]bool{}
	for index, raw := range series {
		itemPath := fmt.Sprintf("%s[%d]", child(path, "series"), index)
		item, err := objectAt(raw, itemPath)
		if err != nil {
			return err
		}
		if err := validateBuilder("DataSeries", item); err != nil {
			return err
		}
		name, _ := item["name"].(string)
		if names[name] {
			return validationError(InvalidUsage, child(path, "series"), "series names must be unique")
		}
		names[name] = true
		points, _ := item["data"].([]any)
		seen := map[string]bool{}
		for pointIndex, rawPoint := range points {
			point, err := objectAt(rawPoint, fmt.Sprintf("%s.data[%d]", itemPath, pointIndex))
			if err != nil {
				return err
			}
			if err := validateLabelValue(point, fmt.Sprintf("%s.data[%d]", itemPath, pointIndex), limitDataVisualizationPointLabelMaxLength, false); err != nil {
				return err
			}
			label, _ := point["label"].(string)
			seen[label] = true
		}
		if len(points) != len(categorySet) || len(seen) != len(categorySet) {
			return validationError(InvalidUsage, child(itemPath, "data"), "expected exactly one point for every axis category")
		}
		for label := range seen {
			if !categorySet[label] {
				return validationError(InvalidUsage, child(itemPath, "data"), "expected exactly one point for every axis category")
			}
		}
	}
	return nil
}

func validateLabelValue(object Object, path string, labelMax int, positive bool) error {
	label, ok := object["label"].(string)
	if !ok {
		return validationError(MissingRequired, path, "expected label")
	}
	if err := stringLength(label, child(path, "label"), 0, labelMax); err != nil {
		return err
	}
	value, ok := number(object["value"])
	if !ok || math.IsNaN(value) || math.IsInf(value, 0) {
		return validationError(TypeMismatch, child(path, "value"), "expected a finite number")
	}
	if positive && value <= limitDataVisualizationSegmentValueExclusiveMin {
		return validationError(OutOfRange, child(path, "value"), "expected a value greater than %d", limitDataVisualizationSegmentValueExclusiveMin)
	}
	return nil
}

func validateMessageCollections(object Object, path string) error {
	if raw, ok := object["blocks"]; ok {
		blocks, err := sliceAt(raw, child(path, "blocks"))
		if err != nil {
			return err
		}
		if err := sliceLength(blocks, child(path, "blocks"), 0, limitMessageBlocksMaxItems); err != nil {
			return err
		}
		if err := validateSurface(blocks, "message", child(path, "blocks")); err != nil {
			return err
		}
	}
	if raw, ok := object["attachments"]; ok {
		attachments, err := sliceAt(raw, child(path, "attachments"))
		if err != nil {
			return err
		}
		if err := sliceLength(attachments, child(path, "attachments"), 0, limitMessageAttachmentsMaxItems); err != nil {
			return err
		}
	}
	charts := chartCount(object["blocks"])
	if attachments, ok := object["attachments"].([]any); ok {
		for _, raw := range attachments {
			if attachment, ok := raw.(Object); ok {
				charts += chartCount(attachment["blocks"])
			}
		}
	}
	if charts > limitMessageDataVisualizationsMaxItems {
		return validationError(LengthExceeded, path, "a message may contain at most two data visualization blocks")
	}
	markdown, tableContent, plainTableContent := messageTotals(object["blocks"])
	if attachments, ok := object["attachments"].([]any); ok {
		for _, raw := range attachments {
			if attachment, ok := raw.(Object); ok {
				nestedMarkdown, nestedContent, nestedPlainContent := messageTotals(attachment["blocks"])
				markdown += nestedMarkdown
				tableContent += nestedContent
				plainTableContent += nestedPlainContent
			}
		}
	}
	if markdown > limitMarkdownTotalTextMaxLength {
		return validationError(LengthExceeded, path, "markdown block text totals %d characters, exceeding maximum %d", markdown, limitMarkdownTotalTextMaxLength)
	}
	if plainTableContent > limitTableTotalContentMaxLength {
		return validationError(LengthExceeded, path, "message table content exceeds maximum %d", limitTableTotalContentMaxLength)
	}
	if tableContent > limitDataTableTotalContentMaxLength {
		return validationError(LengthExceeded, path, "data table cell text totals %d characters, exceeding maximum %d", tableContent, limitDataTableTotalContentMaxLength)
	}
	return nil
}

func chartCount(value any) int {
	switch v := value.(type) {
	case Object:
		if objectType(v) == "data_visualization" {
			return 1
		}
		if objectType(v) == "container" || objectType(v) == "layout" {
			return chartCount(compositeSurfaceChildren(v))
		}
	case []any:
		total := 0
		for _, child := range v {
			total += chartCount(child)
		}
		return total
	}
	return 0
}

// messageTotals visits modeled blocks and container children, keeping application JSON opaque.
func messageTotals(value any) (markdown, tableContent, plainTableContent int) {
	switch typed := value.(type) {
	case Object:
		switch objectType(typed) {
		case "markdown":
			text, _ := typed["text"].(string)
			return utf8.RuneCountInString(text), 0, 0
		case "data_table":
			return 0, textCharacterCount(typed["rows"]), 0
		case "table":
			return 0, 0, textCharacterCount(typed["rows"])
		}
		if objectType(typed) == "container" || objectType(typed) == "layout" {
			return messageTotals(compositeSurfaceChildren(typed))
		}
	case []any:
		for _, nested := range typed {
			nestedMarkdown, nestedContent, nestedPlainContent := messageTotals(nested)
			markdown += nestedMarkdown
			tableContent += nestedContent
			plainTableContent += nestedPlainContent
		}
	}
	return markdown, tableContent, plainTableContent
}

func validateTaskOptions(task map[string]any, path string) error {
	if raw, ok := task["icon"]; ok {
		icon, err := objectAt(raw, child(path, "icon"))
		if err != nil || icon["type"] != "icon" {
			return validationError(TypeMismatch, child(path, "icon"), "expected a Slack icon")
		}
	}
	if raw, ok := task["sources"]; ok {
		location := child(path, "sources")
		sources, err := sliceAt(raw, location)
		if err != nil {
			return err
		}
		for i, rawSource := range sources {
			source, _ := rawSource.(Object)
			_, urlOK := source["url"].(string)
			_, textOK := source["text"].(string)
			if source["type"] != "url" || !urlOK || !textOK {
				return validationError(TypeMismatch, fmt.Sprintf("%s[%d]", location, i), "expected a URL source with a URL and text")
			}
		}
	}
	if raw, ok := task["hide_title"]; ok {
		if _, ok := raw.(bool); !ok {
			return validationError(TypeMismatch, child(path, "hide_title"), "expected a boolean")
		}
	}
	return nil
}

// validatePlanTasks checks a plan's task cards. Plan tasks are sent without a type and, unlike
// standalone task cards, may be pending.
func validatePlanTasks(value any, path string) error {
	tasks, err := sliceAt(value, path)
	if err != nil {
		return err
	}
	if err := sliceLength(tasks, path, 0, limitPlanTasksMaxItems); err != nil {
		return err
	}
	seen := map[string]bool{}
	for index, raw := range tasks {
		taskPath := fmt.Sprintf("%s[%d]", path, index)
		task, err := objectAt(raw, taskPath)
		if err != nil {
			return err
		}
		if err := validateTaskOptions(task, taskPath); err != nil {
			return err
		}
		for _, field := range requiredFields["task_card"] {
			if _, ok := task[field]; !ok {
				return validationError(MissingRequired, taskPath, "expected %s", field)
			}
		}
		if status, ok := task["status"].(string); !ok || !taskStatuses[status] {
			return validationError(TypeMismatch, child(taskPath, "status"), "unknown task status")
		}
		if id, ok := task["task_id"].(string); ok {
			if seen[id] {
				return validationError(InvalidUsage, child(taskPath, "task_id"), "task IDs must be unique within a plan")
			}
			seen[id] = true
		}
		untyped := Object{}
		for key, nested := range task {
			if key != "type" {
				untyped[key] = nested
			}
		}
		if err := validateObject(untyped, taskPath); err != nil {
			return err
		}
	}
	return nil
}

func validateSlackFile(object Object, path string) error {
	_, hasID := object["id"]
	_, hasURL := object["url"]
	if hasID == hasURL {
		return validationError(MutuallyExclusive, path, "expected exactly one of id or url")
	}
	if id, ok := object["id"].(string); ok && !slackFileIDPattern.MatchString(id) {
		return validationError(TypeMismatch, child(path, "id"), "expected an ID matching %s", slackFileIDPattern)
	}
	return nil
}

// numberBetween checks an optional numeric field against an inclusive range. Pass math.MaxInt
// as the maximum for a field with only a lower bound.
func integerBetween(object Object, field, path string, minimum, maximum int) error {
	raw, present := object[field]
	if !present {
		return nil
	}
	value, ok := number(raw)
	if !ok || math.Trunc(value) != value || math.IsInf(value, 0) {
		return validationError(TypeMismatch, child(path, field), "expected an integer")
	}
	return numberBetween(object, field, path, minimum, maximum)
}

func numberBetween(object Object, field, path string, minimum, maximum int) error {
	value, ok := number(object[field])
	if !ok || (value >= float64(minimum) && value <= float64(maximum)) {
		return nil
	}
	if maximum == math.MaxInt {
		return validationError(OutOfRange, child(path, field), "expected a value of at least %d", minimum)
	}
	return validationError(OutOfRange, child(path, field), "expected a value between %d and %d", minimum, maximum)
}

func validateSurface(blocks []any, surface, path string) error {
	allowed := surfaceBlocks[surface]
	for index, raw := range blocks {
		block, err := objectAt(raw, fmt.Sprintf("%s[%d]", path, index))
		if err != nil {
			return err
		}
		if err := validateSurface(compositeChildren(block), surface, fmt.Sprintf("%s[%d].children", path, index)); err != nil {
			return err
		}
		blockType := objectType(block)
		if blockType == "layout" {
			fallback, _ := block["fallback"].([]any)
			if err := validateSurface(fallback, surface, fmt.Sprintf("%s[%d].fallback", path, index)); err != nil {
				return err
			}
		}
		if !allowed[blockType] {
			return validationError(TypeMismatch, fmt.Sprintf("%s[%d].type", path, index), "block type %s is not supported on %s surfaces", blockType, surface)
		}
	}
	return nil
}

func objectType(object Object) string {
	value, _ := object["type"].(string)
	return value
}

func objectAt(value any, path string) (Object, error) {
	object, ok := value.(Object)
	if !ok {
		return nil, validationError(TypeMismatch, path, "expected an object")
	}
	return object, nil
}

func sliceAt(value any, path string) ([]any, error) {
	values, ok := value.([]any)
	if !ok {
		return nil, validationError(TypeMismatch, path, "expected an array")
	}
	return values, nil
}

func textValue(value any) (string, bool) {
	if text, ok := value.(string); ok {
		return text, true
	}
	if object, ok := value.(Object); ok {
		text, ok := object["text"].(string)
		return text, ok
	}
	return "", false
}

func textLength(value any, path string, minimum, maximum int) error {
	text, ok := textValue(value)
	if !ok {
		return validationError(TypeMismatch, path, "expected text")
	}
	return stringLength(text, path, minimum, maximum)
}

func stringLength(value, path string, minimum, maximum int) error {
	size := utf8.RuneCountInString(value)
	if minimum > 0 && size < minimum {
		return validationError(LengthExceeded, path, "%d is less than minimum %d", size, minimum)
	}
	if maximum > 0 && size > maximum {
		return validationError(LengthExceeded, path, "%d exceeds maximum %d", size, maximum)
	}
	return nil
}

func sliceLength(value []any, path string, minimum, maximum int) error {
	if minimum > 0 && len(value) < minimum {
		return validationError(LengthExceeded, path, "%d is less than minimum %d", len(value), minimum)
	}
	if maximum > 0 && len(value) > maximum {
		return validationError(LengthExceeded, path, "%d exceeds maximum %d", len(value), maximum)
	}
	return nil
}

func number(value any) (float64, bool) {
	switch typed := value.(type) {
	case int:
		return float64(typed), true
	case int32:
		return float64(typed), true
	case int64:
		return float64(typed), true
	case float32:
		return float64(typed), true
	case float64:
		return typed, true
	default:
		return 0, false
	}
}

func textCharacterCount(value any) int {
	switch typed := value.(type) {
	case Object:
		switch objectType(typed) {
		case "raw_text", "raw_number", "text", "link", "file", "citation":
			text, _ := typed["text"].(string)
			return utf8.RuneCountInString(text)
		case "rich_text", "rich_text_section", "rich_text_list", "rich_text_quote", "rich_text_preformatted":
			return textCharacterCount(typed["elements"])
		}
	case []any:
		total := 0
		for _, nested := range typed {
			total += textCharacterCount(nested)
		}
		return total
	}
	return 0
}

func validateAuthProvider(object Object, path string) error {
	value, ok := object["value"].(string)
	if !ok {
		return validationError(TypeMismatch, child(path, "value"), "expected a string")
	}
	if err := stringLength(value, child(path, "value"), limitAuthProviderValueMinLength, limitAuthProviderValueMaxLength); err != nil {
		return err
	}
	if _, ok := object["is_connected"].(bool); !ok {
		return validationError(TypeMismatch, child(path, "is_connected"), "expected a boolean")
	}
	for field, maximum := range map[string]int{"name": limitAuthProviderNameMaxLength, "description": limitAuthProviderDescriptionMaxLength, "connected_identity": limitAuthProviderConnectedIdentityMaxLength, "connected_context": limitAuthProviderConnectedContextMaxLength} {
		raw, exists := object[field]
		if !exists {
			continue
		}
		text, err := objectAt(raw, child(path, field))
		if err != nil {
			return err
		}
		if objectType(text) != "plain_text" {
			return validationError(TypeMismatch, child(path, field), "expected plain text")
		}
		if err := textLength(text, child(path, field), 1, maximum); err != nil {
			return err
		}
	}
	for _, field := range []string{"icon_url", "auth_url", "disconnect_url"} {
		raw, exists := object[field]
		if !exists {
			continue
		}
		url, ok := raw.(string)
		if !ok {
			return validationError(TypeMismatch, child(path, field), "expected a string")
		}
		if err := stringLength(url, child(path, field), limitAuthProviderURLMinLength, limitAuthProviderURLMaxLength); err != nil {
			return err
		}
		allowed := authProviderURL.MatchString(url)
		if field == "icon_url" {
			allowed = authProviderIconURL.MatchString(url)
		}
		if !allowed {
			return validationError(InvalidUsage, child(path, field), "expected HTTPS or permitted development loopback URL")
		}
	}
	if raw, exists := object["accessory"]; exists {
		accessory, err := objectAt(raw, child(path, "accessory"))
		if err != nil {
			return err
		}
		if objectType(accessory) != "overflow" {
			return validationError(TypeMismatch, child(path, "accessory"), "expected overflow")
		}
		if accessory["action_id"] == "auth_provider_connect" || accessory["action_id"] == "auth_provider_disconnect" {
			return validationError(InvalidUsage, child(path, "accessory.action_id"), "reserved action ID")
		}
	}
	if raw, exists := object["fallback"]; exists {
		blocks, err := sliceAt(raw, child(path, "fallback"))
		if err != nil {
			return err
		}
		if err := sliceLength(blocks, child(path, "fallback"), limitAuthProviderFallbackMinItems, 0); err != nil {
			return err
		}
		allowed := stringSet("context", "divider", "header", "image", "section", "table", "video")
		for i, raw := range blocks {
			p := fmt.Sprintf("%s[%d]", child(path, "fallback"), i)
			b, err := objectAt(raw, p)
			if err != nil {
				return err
			}
			if !allowed[objectType(b)] {
				return validationError(TypeMismatch, p, "unsupported auth-provider fallback block")
			}
		}
	}
	return nil
}

var authProviderURL = regexp.MustCompile(`^(https://[^/?#@\x00-\x20\x7f]+|http://(?:localhost|127\.0\.0\.1)(?::[0-9]+)?)(?:[/?#][^\x00-\x20\x7f]*)?$`)
var authProviderIconURL = regexp.MustCompile(`^https://[^/?#@\x00-\x20\x7f]+(?:[/?#][^\x00-\x20\x7f]*)?$`)

// validateInlineStyle checks the receiving element's complete flag set, including false.
func validateInlineStyle(value Object, path string, allowed ...string) error {
	raw, present := value["style"]
	if !present {
		return nil
	}
	style, err := objectAt(raw, child(path, "style"))
	if err != nil {
		return err
	}
	for flag, enabled := range style {
		valid := false
		for _, candidate := range allowed {
			if flag == candidate {
				valid = true
				break
			}
		}
		if _, ok := enabled.(bool); !valid || !ok {
			return validationError(TypeMismatch, child(child(path, "style"), flag), "unsupported or non-boolean style flag")
		}
	}
	return nil
}
