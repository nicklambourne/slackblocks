package io.github.nicklambourne.slackblocks.internal;

import io.github.nicklambourne.slackblocks.ErrorCategory;
import io.github.nicklambourne.slackblocks.ValidationException;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.regex.Pattern;
import org.jspecify.annotations.Nullable;

/** Central, language-neutral Slack wire validation. */
public final class Validator {
  private static final Map<String, List<String>> REQUIRED_FIELDS =
      Map.ofEntries(
          entry("actions", "elements"),
          entry("alert", "text"),
          entry("auth_provider", "value", "name", "is_connected"),
          entry("area", "series", "axis_config"),
          entry("bar", "series", "axis_config"),
          entry("button", "text"),
          entry("carousel", "elements"),
          entry("channel", "channel_id"),
          entry("checkboxes", "options"),
          entry("container", "child_blocks"),
          entry("context", "elements"),
          entry("context_actions", "elements"),
          entry("data_table", "rows", "caption"),
          entry("data_visualization", "title", "chart"),
          entry("color", "value"),
          entry("rich_text_file", "file_id"),
          entry("canvas_message_unfurl", "root_message_ts", "root_message_channel"),
          entry("date", "timestamp", "format"),
          entry("emoji", "name"),
          entry("feedback_buttons", "positive_button", "negative_button"),
          entry("file", "external_id", "source"),
          entry("header", "text"),
          entry("home", "blocks"),
          entry("icon", "name"),
          entry("icon_button", "text", "icon"),
          entry("image", "alt_text"),
          entry("input", "label", "element"),
          entry("line", "series", "axis_config"),
          entry("link", "url"),
          entry("markdown", "text"),
          entry("modal", "title", "blocks"),
          entry("number_input", "is_decimal_allowed"),
          entry("overflow", "options"),
          entry("pie", "segments"),
          entry("plan", "title", "tasks"),
          entry("radio_buttons", "options"),
          entry("raw_number", "value", "text"),
          entry("raw_text", "text"),
          entry("rich_text", "elements"),
          entry("rich_text_input", "action_id"),
          entry("rich_text_list", "style", "elements"),
          entry("rich_text_preformatted", "elements"),
          entry("rich_text_quote", "elements"),
          entry("rich_text_section", "elements"),
          entry("table", "rows"),
          entry("task_card", "task_id", "title", "status"),
          entry("text", "text"),
          entry("url", "url", "text"),
          entry("user", "user_id"),
          entry("usergroup", "usergroup_id"),
          entry("video", "alt_text", "thumbnail_url", "title", "video_url"),
          entry("workflow_button", "text", "workflow", "action_id"));

  private static final Set<String> INPUT_ELEMENT_TYPES =
      Set.of(
          "plain_text_input",
          "number_input",
          "checkboxes",
          "radio_buttons",
          "datepicker",
          "datetimepicker",
          "timepicker",
          "channels_select",
          "multi_channels_select",
          "conversations_select",
          "multi_conversations_select",
          "external_select",
          "multi_external_select",
          "static_select",
          "multi_static_select",
          "users_select",
          "multi_users_select",
          "rich_text_input",
          "email_text_input",
          "url_text_input",
          "file_input");

  private static final Set<String> CONFIRM_TYPES =
      Set.of(
          "button",
          "channels_select",
          "checkboxes",
          "conversations_select",
          "datepicker",
          "datetimepicker",
          "external_select",
          "icon_button",
          "multi_channels_select",
          "multi_conversations_select",
          "multi_external_select",
          "multi_static_select",
          "multi_users_select",
          "overflow",
          "radio_buttons",
          "static_select",
          "timepicker",
          "users_select",
          "workflow_button");

  private static final Set<String> MULTI_SELECT_TYPES =
      Set.of(
          "multi_channels_select",
          "multi_conversations_select",
          "multi_external_select",
          "multi_static_select",
          "multi_users_select");

  private static final Set<String> CONVERSATION_FILTER_INCLUDES =
      Set.of("im", "mpim", "private", "public");

  private static final Set<String> CONTEXT_ELEMENT_TYPES = Set.of("plain_text", "mrkdwn", "image");
  private static final Set<String> ALERT_LEVELS =
      Set.of("default", "info", "warning", "error", "success");
  private static final Set<String> CONTAINER_WIDTHS = Set.of("narrow", "standard", "wide", "full");
  private static final Set<String> TASK_STATUSES =
      Set.of("pending", "in_progress", "complete", "error");
  private static final Set<String> TABLE_CELL_TYPES = Set.of("raw_text", "raw_number", "rich_text");
  private static final Set<String> DATA_TABLE_CELL_TYPES =
      Set.of("raw_text", "rich_text", "raw_number");

  private static final Pattern ATTACHMENT_COLOR = Pattern.compile("^#[0-9a-fA-F]{6}$");
  private static final Pattern SLACK_FILE_ID = Pattern.compile("^F[A-Z0-9]{8,}$");

  /** Matches a path ending in a block list item, where an {@code image} is an image block. */
  private static final Pattern BLOCK_LIST_ITEM = Pattern.compile("(^|\\.)(child_)?blocks\\[\\d+]$");

  private Validator() {}

  /** Validates one fully materialized Slack object at build time. */
  public static void validate(String name, Map<String, Object> value) {
    if (name.isEmpty()) {
      throw new IllegalArgumentException("builder name must not be empty");
    }
    if (value.isEmpty() && !name.equals("ColumnSettings")) {
      fail(ErrorCategory.MISSING_REQUIRED, name, "expected at least one field");
    }
    validateBuilder(name, value);
    validateObject(value, name, name.equals("RichTextFile"));
  }

  private static Map.Entry<String, List<String>> entry(String type, String... fields) {
    return Map.entry(type, List.of(fields));
  }

  private static void validateBuilder(String name, Map<String, Object> value) {
    switch (name) {
      case "FileCitationDetails" -> {
        require(value, "file_id", name);
        if (value.containsKey("file_id"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("file_id")),
              child(name, "file_id"),
              1,
              Integer.MAX_VALUE);
        if (value.containsKey("descriptor"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("descriptor")),
              child(name, "descriptor"),
              1,
              Integer.MAX_VALUE);
      }
      case "ExternalCitationDetails" -> {
        require(value, "app_name", name);
        if (value.containsKey("app_name"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("app_name")),
              child(name, "app_name"),
              1,
              Integer.MAX_VALUE);
        require(value, "app_icon_url", name);
        if (value.containsKey("app_icon_url"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("app_icon_url")),
              child(name, "app_icon_url"),
              1,
              Integer.MAX_VALUE);
      }
      case "WebCitationDetails" -> {
        require(value, "display_name", name);
        if (value.containsKey("display_name"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("display_name")),
              child(name, "display_name"),
              1,
              Integer.MAX_VALUE);
        if (value.containsKey("title"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("title")),
              child(name, "title"),
              1,
              Integer.MAX_VALUE);
        if (value.containsKey("snippet"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("snippet")),
              child(name, "snippet"),
              1,
              Integer.MAX_VALUE);
      }
      case "MessageCitationDetails" -> {
        require(value, "channel", name);
        if (value.containsKey("channel"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("channel")),
              child(name, "channel"),
              1,
              Integer.MAX_VALUE);
        require(value, "message_ts", name);
        if (value.containsKey("message_ts"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("message_ts")),
              child(name, "message_ts"),
              1,
              Integer.MAX_VALUE);
      }
      case "MemoryCitationDetails" -> {
        require(value, "memory_id", name);
        if (value.containsKey("memory_id"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("memory_id")),
              child(name, "memory_id"),
              1,
              Integer.MAX_VALUE);
      }
      case "RichTextCitation" -> {
        require(value, "url", name);
        if (value.containsKey("url"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("url")),
              child(name, "url"),
              1,
              Integer.MAX_VALUE);
        require(value, "text", name);
        if (value.containsKey("text"))
          stringLength(
              java.util.Objects.requireNonNull((String) value.get("text")),
              child(name, "text"),
              1,
              Integer.MAX_VALUE);
        require(value, "details", name);
      }
      case "LayoutRow" -> validateLayoutRow(value, name);
      case "LayoutItem" -> validateLayoutItem(value, name);
      case "Confirmation" -> validateConfirmation(value, name);
      case "Option" -> validateOption(value, name);
      case "OptionGroup" -> validateOptionGroup(value, name);
      case "ConversationFilter" -> validateConversationFilter(value, name);
      case "InputParameter" -> {
        require(value, "name", name);
        require(value, "value", name);
      }
      case "Trigger" -> require(value, "url", name);
      case "Workflow" -> require(value, "trigger", name);
      case "SlackFile" -> validateSlackFile(value, name);
      case "ChartSegment" ->
          validateLabelValue(
              value, name, SlackLimits.DATA_VISUALIZATION_SEGMENT_LABEL_MAX_LENGTH, true);
      case "DataPoint" ->
          validateLabelValue(
              value, name, SlackLimits.DATA_VISUALIZATION_POINT_LABEL_MAX_LENGTH, false);
      case "DataSeries" -> validateDataSeries(value, name);
      case "AxisConfig" -> validateAxisConfig(value, name);
      case "FeedbackButton" -> validateFeedbackButton(value, name);
      case "DispatchActionConfiguration" -> validateDispatchActionConfiguration(value, name);
      case "Attachment" -> {
        require(value, "blocks", name);
        Object raw = value.get("color");
        if (raw instanceof String color
            && !Set.of("good", "warning", "danger").contains(color)
            && !ATTACHMENT_COLOR.matcher(color).matches()) {
          fail(
              ErrorCategory.TYPE_MISMATCH,
              child(name, "color"),
              "expected a six-digit hex color or Slack alias");
        }
      }
      case "MessagePayload" -> {
        require(value, "channel", name);
        Object raw = value.get("channel");
        if (!(raw instanceof String channel)) {
          fail(ErrorCategory.TYPE_MISMATCH, child(name, "channel"), "expected a string");
        } else {
          stringLength(channel, child(name, "channel"), SlackLimits.MESSAGE_CHANNEL_MIN_LENGTH, 0);
        }
        validateMessageCollections(value, name);
      }
      case "MessageResponse", "WebhookMessage" -> validateMessageCollections(value, name);
      default -> {
        // Most builders are completely described by their wire discriminator.
      }
    }
  }

  private static void validateObject(Map<String, Object> value, String path, boolean inline) {
    String wireType = value.get("type") instanceof String text ? text : "";
    String type = inline && wireType.equals("file") ? "rich_text_file" : wireType;
    if (INPUT_ELEMENT_TYPES.contains(type)
        || Set.of("button", "workflow_button", "feedback_buttons", "icon_button", "overflow")
            .contains(type)) {
      if (value.containsKey("disabled") && !(value.get("disabled") instanceof Boolean)) {
        fail(ErrorCategory.TYPE_MISMATCH, child(path, "disabled"), "expected a boolean");
      }
      if (value.containsKey("disabled_reason")) {
        if (!value.containsKey("disabled"))
          fail(
              ErrorCategory.MISSING_REQUIRED,
              child(path, "disabled"),
              "required with disabled_reason");
        if (!Boolean.TRUE.equals(value.get("disabled")))
          fail(
              ErrorCategory.INVALID_USAGE,
              child(path, "disabled"),
              "disabled_reason requires disabled to be true");
        String location = child(path, "disabled_reason");
        Map<String, Object> reason = objectAt(value.get("disabled_reason"), location);
        if (!"plain_text".equals(objectType(reason)))
          fail(ErrorCategory.TYPE_MISMATCH, location, "expected plain text");
        textLength(
            reason, child(location, "text"), 1, SlackLimits.ELEMENT_DISABLED_REASON_MAX_LENGTH);
      }
    }
    for (String field : REQUIRED_FIELDS.getOrDefault(type, List.of())) {
      require(value, field, path);
    }
    if (value.get("block_id") instanceof String blockId) {
      stringLength(blockId, child(path, "block_id"), 0, SlackLimits.BLOCK_ID_MAX_LENGTH);
    }
    if (value.get("action_id") instanceof String actionId) {
      stringLength(actionId, child(path, "action_id"), 0, SlackLimits.ACTION_ID_MAX_LENGTH);
    }
    if (CONFIRM_TYPES.contains(type) && value.containsKey("confirm")) {
      validateConfirmation(
          objectAt(value.get("confirm"), child(path, "confirm")), child(path, "confirm"));
    }
    if (value.containsKey("dispatch_action_config")) {
      validateDispatchActionConfiguration(
          objectAt(value.get("dispatch_action_config"), child(path, "dispatch_action_config")),
          child(path, "dispatch_action_config"));
    }
    if (type.equals("multi_external_select") && value.containsKey("focus_on_load")) {
      fail(
          ErrorCategory.INVALID_USAGE,
          child(path, "focus_on_load"),
          "unsupported for external multi-select menus; omit this field");
    }
    if (type.equals("external_select") || type.equals("multi_external_select")) {
      checkRange(
          value,
          "min_query_length",
          path,
          SlackLimits.SELECT_MIN_QUERY_LENGTH_MIN,
          Integer.MAX_VALUE);
    }
    if (type.equals("datepicker")
        && value.containsKey("initial_date")
        && (!(value.get("initial_date") instanceof String text)
            || !text.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}"))) {
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "initial_date"), "expected YYYY-MM-DD");
    }
    if (type.equals("timepicker")
        && value.containsKey("initial_time")
        && (!(value.get("initial_time") instanceof String text)
            || !text.matches("([01][0-9]|2[0-3]):[0-5][0-9]"))) {
      fail(
          ErrorCategory.TYPE_MISMATCH,
          child(path, "initial_time"),
          "expected HH:mm in 24-hour time");
    }
    if (MULTI_SELECT_TYPES.contains(type)) {
      checkRange(
          value,
          "max_selected_items",
          path,
          SlackLimits.MULTI_SELECT_MAX_SELECTED_ITEMS_MIN,
          Integer.MAX_VALUE);
    }
    if ((type.equals("conversations_select") || type.equals("multi_conversations_select"))
        && value.containsKey("filter")) {
      validateConversationFilter(
          objectAt(value.get("filter"), child(path, "filter")), child(path, "filter"));
    }

    if (Set.of("channel", "user", "usergroup").contains(type)
        && value.get("style") instanceof Map<?, ?> style
        && style.containsKey("underline")) {
      fail(
          ErrorCategory.TYPE_MISMATCH,
          child(path, "style.underline"),
          "underline is not supported by this element");
    }
    if (Set.of("rich_text", "rich_text_list", "rich_text_preformatted").contains(type)) {
      List<?> elements = listAt(value.get("elements"), child(path, "elements"));
      for (int i = 0; i < elements.size(); i++) {
        if (elements.get(i) instanceof Map<?, ?> element
            && element.get("type") instanceof String kind
            && (Set.of("date", "color", "file", "citation", "canvas_message_unfurl").contains(kind)
                || (kind.equals("emoji") && element.containsKey("style")))) {
          fail(
              ErrorCategory.TYPE_MISMATCH,
              child(path, "elements[" + i + "]"),
              "inline elements require a rich text section or quote");
        }
      }
    }
    switch (type) {
      case "color", "rich_text_file", "canvas_message_unfurl" -> {
        List<String> fields =
            switch (type) {
              case "color" -> List.of("value");
              case "rich_text_file" -> List.of("file_id", "text", "url");
              default -> List.of("root_message_ts", "root_message_channel");
            };
        for (String field : fields) {
          if (!value.containsKey(field)) continue;
          if (!(value.get(field) instanceof String))
            fail(ErrorCategory.TYPE_MISMATCH, child(path, field), "expected a string");
          stringLength(
              java.util.Objects.requireNonNull((String) value.get(field)),
              child(path, field),
              1,
              Integer.MAX_VALUE);
        }
        if (type.equals("rich_text_file")
            && value.containsKey("is_skill_invocation")
            && !(value.get("is_skill_invocation") instanceof Boolean))
          fail(
              ErrorCategory.TYPE_MISMATCH,
              child(path, "is_skill_invocation"),
              "expected a boolean");
        validateInlineStyle(
            value,
            path,
            Set.of(
                "bold",
                "italic",
                "strike",
                "highlight",
                "client_highlight",
                "underline",
                "unlink"));
      }
      case "text", "link" ->
          validateInlineStyle(
              value,
              path,
              Set.of(
                  "bold",
                  "italic",
                  "strike",
                  "code",
                  "highlight",
                  "client_highlight",
                  "underline",
                  "unlink"));
      case "date" -> {
        Object timestamp = value.get("timestamp");
        if (!(timestamp instanceof Number number)
            || !Double.isFinite(number.doubleValue())
            || Math.rint(number.doubleValue()) != number.doubleValue()
            || (number instanceof java.math.BigDecimal decimal
                && decimal.stripTrailingZeros().scale() > 0))
          fail(
              ErrorCategory.TYPE_MISMATCH, child(path, "timestamp"), "expected whole Unix seconds");
        for (String field : List.of("format", "timezone", "url", "fallback")) {
          if (!value.containsKey(field) && !field.equals("format")) continue;
          if (!(value.get(field) instanceof String))
            fail(ErrorCategory.TYPE_MISMATCH, child(path, field), "expected a string");
          stringLength(
              java.util.Objects.requireNonNull((String) value.get(field)),
              child(path, field),
              1,
              Integer.MAX_VALUE);
        }
        validateInlineStyle(
            value,
            path,
            Set.of(
                "bold",
                "italic",
                "strike",
                "code",
                "highlight",
                "client_highlight",
                "underline",
                "unlink"));
      }
      case "emoji" ->
          validateInlineStyle(
              value,
              path,
              Set.of(
                  "bold",
                  "italic",
                  "strike",
                  "highlight",
                  "client_highlight",
                  "underline",
                  "unlink"));
      case "channel" -> {
        if (value.containsKey("tab_id")) {
          stringLength(
              stringAt(value.get("tab_id"), child(path, "tab_id")),
              child(path, "tab_id"),
              SlackLimits.RICH_TEXT_CHANNEL_TAB_ID_MIN_LENGTH,
              0);
        }
      }
      case "raw_number" -> textLength(value, child(path, "text"), 1, 0);
      case "plain_text", "mrkdwn" ->
          textLength(
              value, child(path, "text"), SlackLimits.TEXT_MIN_LENGTH, SlackLimits.TEXT_MAX_LENGTH);
      case "icon" -> {
        if (!(value.get("name") instanceof String name)
            || !SlackVocabulary.SLACK_ICON_NAMES.contains(name)) {
          fail(ErrorCategory.TYPE_MISMATCH, child(path, "name"), "unknown Slack icon");
        }
      }
      case "section" -> validateSection(value, path);
      case "header" ->
          textLength(
              value.get("text"), child(path, "text.text"), 0, SlackLimits.HEADER_TEXT_MAX_LENGTH);
      case "button" -> validateButton(value, path);
      case "workflow_button" -> validateWorkflowButton(value, path);
      case "icon_button" -> validateIconButton(value, path);
      case "feedback_buttons" -> {
        for (String field : List.of("positive_button", "negative_button")) {
          validateFeedbackButton(
              objectAt(value.get(field), child(path, field)), child(path, field));
        }
      }
      case "file_input" -> {
        Double number = number(value.get("max_files"));
        if (number != null
            && (number < SlackLimits.FILE_INPUT_MAX_FILES_MIN
                || number > SlackLimits.FILE_INPUT_MAX_FILES_MAX)) {
          fail(
              ErrorCategory.OUT_OF_RANGE,
              child(path, "max_files"),
              "expected a value between "
                  + SlackLimits.FILE_INPUT_MAX_FILES_MIN
                  + " and "
                  + SlackLimits.FILE_INPUT_MAX_FILES_MAX);
        }
      }
      case "plain_text_input" -> {
        Double minimum = number(value.get("min_length"));
        Double maximum = number(value.get("max_length"));
        if (minimum != null && maximum != null && minimum > maximum) {
          fail(ErrorCategory.OUT_OF_RANGE, child(path, "min_length"), "cannot exceed max_length");
        }
        checkRange(
            value,
            "min_length",
            path,
            SlackLimits.PLAIN_TEXT_INPUT_MIN_LENGTH_MIN,
            SlackLimits.PLAIN_TEXT_INPUT_MIN_LENGTH_MAX);
        checkRange(
            value,
            "max_length",
            path,
            SlackLimits.PLAIN_TEXT_INPUT_MAX_LENGTH_MIN,
            SlackLimits.PLAIN_TEXT_INPUT_MAX_LENGTH_MAX);
        if (value.containsKey("placeholder")) {
          textLength(
              value.get("placeholder"),
              child(path, "placeholder.text"),
              0,
              SlackLimits.PLAIN_TEXT_INPUT_PLACEHOLDER_MAX_LENGTH);
        }
      }
      case "external_select",
          "multi_external_select",
          "users_select",
          "multi_users_select",
          "channels_select",
          "multi_channels_select",
          "conversations_select",
          "multi_conversations_select" ->
          checkOptionalText(value, "placeholder", path, SlackLimits.SELECT_PLACEHOLDER_MAX_LENGTH);
      case "email_text_input" ->
          checkOptionalText(
              value, "placeholder", path, SlackLimits.EMAIL_INPUT_PLACEHOLDER_MAX_LENGTH);
      case "url_text_input" ->
          checkOptionalText(
              value, "placeholder", path, SlackLimits.URL_INPUT_PLACEHOLDER_MAX_LENGTH);
      case "datepicker" ->
          checkOptionalText(
              value, "placeholder", path, SlackLimits.DATE_PICKER_PLACEHOLDER_MAX_LENGTH);
      case "timepicker" ->
          checkOptionalText(
              value, "placeholder", path, SlackLimits.TIME_PICKER_PLACEHOLDER_MAX_LENGTH);
      case "rich_text_input" -> {
        checkOptionalText(
            value, "placeholder", path, SlackLimits.RICH_TEXT_INPUT_PLACEHOLDER_MAX_LENGTH);
        checkRange(
            value,
            "min_lines",
            path,
            SlackLimits.RICH_TEXT_INPUT_MIN_LINES_MIN,
            SlackLimits.RICH_TEXT_INPUT_MIN_LINES_MAX);
        checkRange(
            value,
            "max_lines",
            path,
            SlackLimits.RICH_TEXT_INPUT_MAX_LINES_MIN,
            SlackLimits.RICH_TEXT_INPUT_MAX_LINES_MAX);
        if (value.containsKey("initial_value")
            && !"rich_text"
                .equals(
                    objectType(
                        objectAt(value.get("initial_value"), child(path, "initial_value"))))) {
          fail(
              ErrorCategory.TYPE_MISMATCH,
              child(path, "initial_value"),
              "expected a rich_text block");
        }
      }
      case "rich_text_list" -> {
        checkRange(
            value,
            "indent",
            path,
            SlackLimits.RICH_TEXT_LIST_INDENT_MIN,
            SlackLimits.RICH_TEXT_LIST_INDENT_MAX);
        checkRange(value, "offset", path, SlackLimits.RICH_TEXT_LIST_OFFSET_MIN, Integer.MAX_VALUE);
        checkRange(
            value,
            "border",
            path,
            SlackLimits.RICH_TEXT_LIST_BORDER_MIN,
            SlackLimits.RICH_TEXT_LIST_BORDER_MAX);
      }
      case "rich_text_quote" ->
          checkRange(
              value,
              "border",
              path,
              SlackLimits.RICH_TEXT_QUOTE_BORDER_MIN,
              SlackLimits.RICH_TEXT_QUOTE_BORDER_MAX);
      case "rich_text_preformatted" ->
          checkRange(
              value,
              "border",
              path,
              SlackLimits.RICH_TEXT_PREFORMATTED_BORDER_MIN,
              SlackLimits.RICH_TEXT_PREFORMATTED_BORDER_MAX);
      case "overflow", "checkboxes", "radio_buttons" -> {
        List<?> options = listAt(value.get("options"), child(path, "options"));
        sliceLength(
            options,
            child(path, "options"),
            switch (type) {
              case "overflow" -> SlackLimits.OVERFLOW_OPTIONS_MIN_ITEMS;
              case "checkboxes" -> SlackLimits.CHECKBOXES_OPTIONS_MIN_ITEMS;
              default -> SlackLimits.RADIO_BUTTONS_OPTIONS_MIN_ITEMS;
            },
            switch (type) {
              case "overflow" -> SlackLimits.OVERFLOW_OPTIONS_MAX_ITEMS;
              case "checkboxes" -> SlackLimits.CHECKBOXES_OPTIONS_MAX_ITEMS;
              default -> SlackLimits.RADIO_BUTTONS_OPTIONS_MAX_ITEMS;
            });
        validateOptions(options, child(path, "options"));
      }
      case "url" -> stringAt(value.get("url"), child(path, "url"));
      case "static_select", "multi_static_select" -> validateStaticSelect(value, path);
      case "number_input" -> {
        String minimum = decimalBound(value.get("min_value"), child(path, "min_value"));
        String maximum = decimalBound(value.get("max_value"), child(path, "max_value"));
        if (minimum != null && maximum != null && compareDecimal(minimum, maximum) > 0) {
          fail(ErrorCategory.OUT_OF_RANGE, path, "min_value cannot exceed max_value");
        }
        checkOptionalText(
            value, "placeholder", path, SlackLimits.NUMBER_INPUT_PLACEHOLDER_MAX_LENGTH);
      }
      case "image" -> validateImage(value, path);
      case "context" -> validateContext(value, path);
      case "actions" ->
          sliceLength(
              listAt(value.get("elements"), child(path, "elements")),
              child(path, "elements"),
              0,
              SlackLimits.ACTIONS_ELEMENTS_MAX_ITEMS);
      case "auth_provider" -> validateAuthProvider(value, path);
      case "alert" -> {
        textLength(
            value.get("text"), child(path, "text.text"), 0, SlackLimits.ALERT_TEXT_MAX_LENGTH);
        if (value.get("level") instanceof String level && !ALERT_LEVELS.contains(level)) {
          fail(ErrorCategory.TYPE_MISMATCH, child(path, "level"), "unknown alert level");
        }
      }
      case "card" -> validateCard(value, path);
      case "carousel" -> validateCarousel(value, path);
      case "layout" -> validateLayout(value, path);
      case "container" -> {
        validateContainer(value, path);
        validateCompositeDepth(value, path, 0, false);
      }
      case "context_actions" ->
          sliceLength(
              listAt(value.get("elements"), child(path, "elements")),
              child(path, "elements"),
              1,
              SlackLimits.CONTEXT_ACTIONS_ELEMENTS_MAX_ITEMS);
      case "data_table" -> validateTable(value, path, true);
      case "table" -> validateTable(value, path, false);
      case "data_visualization" -> {
        if (value.get("title") instanceof String title) {
          stringLength(
              title, child(path, "title"), 0, SlackLimits.DATA_VISUALIZATION_TITLE_MAX_LENGTH);
        }
        objectAt(value.get("chart"), child(path, "chart"));
      }
      case "pie" -> validatePie(value, path);
      case "bar", "area", "line" -> validateSeriesChart(value, path);
      case "task_card" -> {
        validateTaskStatus(value, path);
        // A TaskCardBlock is built before it is placed, and plan tasks (which carry no type on the
        // wire) may be pending, so the builder itself accepts pending. Anywhere a task card
        // appears as a block, it is standalone and cannot be pending.
        if ("pending".equals(value.get("status")) && !path.equals("TaskCardBlock")) {
          fail(
              ErrorCategory.TYPE_MISMATCH,
              child(path, "status"),
              "a standalone task card cannot be pending");
        }
      }
      case "plan" -> validatePlan(value, path);
      case "input" -> validateInput(value, path);
      case "markdown" ->
          stringLength(
              stringAt(value.get("text"), child(path, "text")),
              child(path, "text"),
              0,
              SlackLimits.MARKDOWN_TEXT_MAX_LENGTH);
      case "video" -> validateVideo(value, path);
      case "modal", "home" -> validateView(value, path, type);
      default -> {
        // Generic required-field and nested checks still apply.
      }
    }

    for (Map.Entry<String, Object> field : value.entrySet()) {
      if (!field.getKey().equals("type") && !field.getKey().equals("event_payload")) {
        validateNested(
            field.getValue(),
            child(path, field.getKey()),
            type.equals("table") && field.getKey().equals("column_settings"),
            field.getKey().equals("elements")
                && Set.of("rich_text_section", "rich_text_quote", "rich_text_preformatted")
                    .contains(type));
      }
    }
  }

  private static void validateSection(Map<String, Object> value, String path) {
    boolean hasText = value.containsKey("text");
    List<?> fields =
        value.containsKey("fields")
            ? listAt(value.get("fields"), child(path, "fields"))
            : List.of();
    if (!hasText && fields.isEmpty()) {
      fail(ErrorCategory.MISSING_REQUIRED, path, "expected text, fields, or both");
    }
    if (hasText) {
      textLength(
          value.get("text"), child(path, "text.text"), 0, SlackLimits.SECTION_TEXT_MAX_LENGTH);
    }
    if (value.containsKey("fields")) {
      sliceLength(fields, child(path, "fields"), 0, SlackLimits.SECTION_FIELDS_MAX_ITEMS);
      for (int index = 0; index < fields.size(); index++) {
        textLength(
            fields.get(index),
            child(path, "fields") + "[" + index + "].text",
            0,
            SlackLimits.SECTION_FIELDS_ITEM_MAX_LENGTH);
      }
    }
  }

  private static void validateButton(Map<String, Object> value, String path) {
    for (String field : List.of("agent_prompt", "agent_prompt_display")) {
      if (value.containsKey(field) && !(value.get(field) instanceof String)) {
        fail(ErrorCategory.TYPE_MISMATCH, child(path, field), "expected a string");
      }
    }
    checkOptionalString(value, "agent_prompt", path, SlackLimits.BUTTON_AGENT_PROMPT_MAX_LENGTH);
    if (value.containsKey("agent_prompt_display") && !value.containsKey("agent_prompt")) {
      fail(
          ErrorCategory.MISSING_REQUIRED,
          child(path, "agent_prompt"),
          "required when agent_prompt_display is supplied");
    }
    textLength(value.get("text"), child(path, "text.text"), 0, SlackLimits.BUTTON_TEXT_MAX_LENGTH);
    checkOptionalString(value, "url", path, SlackLimits.BUTTON_URL_MAX_LENGTH);
    checkOptionalString(value, "value", path, SlackLimits.BUTTON_VALUE_MAX_LENGTH);
    checkOptionalString(
        value, "accessibility_label", path, SlackLimits.BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH);
  }

  private static void validateWorkflowButton(Map<String, Object> value, String path) {
    textLength(
        value.get("text"),
        child(path, "text.text"),
        0,
        SlackLimits.WORKFLOW_BUTTON_TEXT_MAX_LENGTH);
    checkOptionalString(
        value,
        "accessibility_label",
        path,
        SlackLimits.WORKFLOW_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH);
  }

  private static void validateIconButton(Map<String, Object> value, String path) {
    if (!"trash".equals(value.get("icon"))) {
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "icon"), "expected trash");
    }
    checkOptionalString(value, "value", path, SlackLimits.ICON_BUTTON_VALUE_MAX_LENGTH);
    checkOptionalString(
        value, "accessibility_label", path, SlackLimits.ICON_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH);
    if (value.get("visible_to_user_ids") instanceof List<?> users) {
      sliceLength(
          users,
          child(path, "visible_to_user_ids"),
          0,
          SlackLimits.ICON_BUTTON_VISIBLE_TO_USER_IDS_MAX_ITEMS);
    }
  }

  private static void validateStaticSelect(Map<String, Object> value, String path) {
    boolean hasOptions = value.containsKey("options");
    boolean hasGroups = value.containsKey("option_groups");
    if (hasOptions && hasGroups) {
      fail(
          ErrorCategory.MUTUALLY_EXCLUSIVE,
          path,
          "options and option_groups cannot be provided together");
    }
    if (hasOptions) {
      List<?> options = listAt(value.get("options"), child(path, "options"));
      sliceLength(
          options,
          child(path, "options"),
          SlackLimits.SELECT_OPTIONS_MIN_ITEMS,
          SlackLimits.SELECT_OPTIONS_MAX_ITEMS);
      validateOptions(options, child(path, "options"));
    }
    if (hasGroups) {
      List<?> groups = listAt(value.get("option_groups"), child(path, "option_groups"));
      sliceLength(
          groups,
          child(path, "option_groups"),
          SlackLimits.SELECT_OPTION_GROUPS_MIN_ITEMS,
          SlackLimits.SELECT_OPTION_GROUPS_MAX_ITEMS);
      for (int index = 0; index < groups.size(); index++) {
        validateOptionGroup(
            objectAt(groups.get(index), child(path, "option_groups") + "[" + index + "]"),
            child(path, "option_groups") + "[" + index + "]");
      }
    }
    if (value.containsKey("placeholder")) {
      textLength(
          value.get("placeholder"),
          child(path, "placeholder.text"),
          0,
          SlackLimits.SELECT_PLACEHOLDER_MAX_LENGTH);
    }
  }

  private static void validateImage(Map<String, Object> value, String path) {
    boolean hasUrl = value.containsKey("image_url");
    boolean hasSlackFile = value.containsKey("slack_file");
    if (!hasUrl && !hasSlackFile) {
      fail(ErrorCategory.MISSING_REQUIRED, path, "expected image_url or slack_file");
    }
    if (hasUrl && hasSlackFile) {
      fail(
          ErrorCategory.MUTUALLY_EXCLUSIVE,
          path,
          "image_url and slack_file cannot be provided together");
    }
    if (hasSlackFile) {
      validateSlackFile(
          objectAt(value.get("slack_file"), child(path, "slack_file")), child(path, "slack_file"));
    }
    boolean block = path.equals("ImageBlock") || BLOCK_LIST_ITEM.matcher(path).find();
    checkOptionalString(
        value,
        "image_url",
        path,
        block
            ? SlackLimits.IMAGE_IMAGE_URL_MAX_LENGTH
            : SlackLimits.IMAGE_ELEMENT_IMAGE_URL_MAX_LENGTH);
    checkOptionalString(
        value,
        "alt_text",
        path,
        block
            ? SlackLimits.IMAGE_ALT_TEXT_MAX_LENGTH
            : SlackLimits.IMAGE_ELEMENT_ALT_TEXT_MAX_LENGTH);
    checkOptionalText(value, "title", path, SlackLimits.IMAGE_TITLE_MAX_LENGTH);
  }

  private static void validateSlackFile(Map<String, Object> value, String path) {
    if (value.containsKey("id") == value.containsKey("url")) {
      fail(ErrorCategory.MUTUALLY_EXCLUSIVE, path, "expected exactly one of id or url");
    }
    if (value.containsKey("id")
        && !SLACK_FILE_ID.matcher(stringAt(value.get("id"), child(path, "id"))).matches()) {
      fail(
          ErrorCategory.TYPE_MISMATCH,
          child(path, "id"),
          "expected an ID matching " + SLACK_FILE_ID);
    }
  }

  private static void validateConversationFilter(Map<String, Object> value, String path) {
    if (!value.containsKey("include")
        && !value.containsKey("exclude_external_shared_channels")
        && !value.containsKey("exclude_bot_users")) {
      fail(ErrorCategory.MISSING_REQUIRED, path, "expected at least one filter field");
    }
    if (value.containsKey("include")) {
      List<?> include = listAt(value.get("include"), child(path, "include"));
      sliceLength(
          include, child(path, "include"), SlackLimits.CONVERSATION_FILTER_INCLUDE_MIN_ITEMS, 0);
      for (int index = 0; index < include.size(); index++) {
        String itemPath = child(path, "include") + "[" + index + "]";
        if (!CONVERSATION_FILTER_INCLUDES.contains(stringAt(include.get(index), itemPath))) {
          fail(ErrorCategory.TYPE_MISMATCH, itemPath, "expected im, mpim, private, or public");
        }
      }
    }
  }

  private static void validateTaskStatus(Map<String, Object> value, String path) {
    if (value.get("status") instanceof String status && !TASK_STATUSES.contains(status)) {
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "status"), "unknown task status");
    }
  }

  private static void validatePlan(Map<String, Object> value, String path) {
    List<?> tasks = listAt(value.get("tasks"), child(path, "tasks"));
    sliceLength(tasks, child(path, "tasks"), 0, SlackLimits.PLAN_TASKS_MAX_ITEMS);
    Set<String> seen = new java.util.HashSet<>();
    for (int index = 0; index < tasks.size(); index++) {
      String taskPath = child(path, "tasks") + "[" + index + "]";
      Map<String, Object> task = objectAt(tasks.get(index), taskPath);
      // Plan tasks carry no type on the wire, so the task card rules are applied here.
      for (String field : REQUIRED_FIELDS.getOrDefault("task_card", List.of())) {
        require(task, field, taskPath);
      }
      validateTaskStatus(task, taskPath);
      if (!seen.add(stringAt(task.get("task_id"), child(taskPath, "task_id")))) {
        fail(ErrorCategory.INVALID_USAGE, child(path, "tasks"), "expected unique task IDs");
      }
    }
  }

  private static void validateContext(Map<String, Object> value, String path) {
    List<?> elements = listAt(value.get("elements"), child(path, "elements"));
    sliceLength(elements, child(path, "elements"), 0, SlackLimits.CONTEXT_ELEMENTS_MAX_ITEMS);
    for (int index = 0; index < elements.size(); index++) {
      String elementPath = child(path, "elements") + "[" + index + "]";
      if (!CONTEXT_ELEMENT_TYPES.contains(objectType(objectAt(elements.get(index), elementPath)))) {
        fail(ErrorCategory.TYPE_MISMATCH, elementPath, "expected text or image element");
      }
    }
  }

  private static void validateCard(Map<String, Object> value, String path) {
    if (!value.containsKey("hero_image")
        && !value.containsKey("title")
        && !value.containsKey("actions")
        && !value.containsKey("body")) {
      fail(ErrorCategory.MISSING_REQUIRED, path, "expected hero_image, title, actions, or body");
    }
    if (value.containsKey("icon") && value.containsKey("slack_icon")) {
      fail(
          ErrorCategory.MUTUALLY_EXCLUSIVE,
          path,
          "icon and slack_icon cannot be provided together");
    }
    checkOptionalText(value, "title", path, SlackLimits.CARD_TITLE_MAX_LENGTH);
    checkOptionalText(value, "subtitle", path, SlackLimits.CARD_SUBTITLE_MAX_LENGTH);
    checkOptionalText(value, "body", path, SlackLimits.CARD_BODY_MAX_LENGTH);
    checkOptionalText(value, "subtext", path, SlackLimits.CARD_SUBTEXT_MAX_LENGTH);
    if (value.get("actions") instanceof List<?> actions) {
      sliceLength(actions, child(path, "actions"), 0, SlackLimits.CARD_ACTIONS_MAX_ITEMS);
    }
  }

  private static void validateCarousel(Map<String, Object> value, String path) {
    List<?> cards = listAt(value.get("elements"), child(path, "elements"));
    sliceLength(
        cards,
        child(path, "elements"),
        SlackLimits.CAROUSEL_ELEMENTS_MIN_ITEMS,
        SlackLimits.CAROUSEL_ELEMENTS_MAX_ITEMS);
    for (int index = 0; index < cards.size(); index++) {
      String cardPath = child(path, "elements") + "[" + index + "]";
      if (!"card".equals(objectType(objectAt(cards.get(index), cardPath)))) {
        fail(ErrorCategory.TYPE_MISMATCH, cardPath, "expected a card");
      }
    }
  }

  private static void validateContainer(Map<String, Object> value, String path) {
    if (!value.containsKey("title") && !value.containsKey("rich_text_title")) {
      fail(ErrorCategory.MISSING_REQUIRED, path, "expected title or rich_text_title");
    }
    checkOptionalText(value, "title", path, SlackLimits.CONTAINER_TITLE_MAX_LENGTH);
    checkOptionalText(value, "subtitle", path, SlackLimits.CONTAINER_SUBTITLE_MAX_LENGTH);
    List<?> blocks = listAt(value.get("child_blocks"), child(path, "child_blocks"));
    sliceLength(
        blocks,
        child(path, "child_blocks"),
        SlackLimits.CONTAINER_CHILD_BLOCKS_MIN_ITEMS,
        SlackLimits.CONTAINER_CHILD_BLOCKS_MAX_ITEMS);
    if (value.get("width") instanceof String width && !CONTAINER_WIDTHS.contains(width)) {
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "width"), "unknown container width");
    }
    if (Boolean.TRUE.equals(value.get("default_collapsed"))
        && !Boolean.TRUE.equals(value.get("is_collapsible"))) {
      fail(
          ErrorCategory.INVALID_USAGE, child(path, "default_collapsed"), "requires is_collapsible");
    }
    if (Boolean.TRUE.equals(value.get("has_header_divider"))
        && Boolean.TRUE.equals(value.get("is_collapsible"))) {
      fail(
          ErrorCategory.INVALID_USAGE,
          child(path, "has_header_divider"),
          "requires a non-collapsible container");
    }
  }

  private static void validatePie(Map<String, Object> value, String path) {
    List<?> segments = listAt(value.get("segments"), child(path, "segments"));
    sliceLength(
        segments,
        child(path, "segments"),
        SlackLimits.DATA_VISUALIZATION_SEGMENTS_MIN_ITEMS,
        SlackLimits.DATA_VISUALIZATION_SEGMENTS_MAX_ITEMS);
    for (int index = 0; index < segments.size(); index++) {
      String segmentPath = child(path, "segments") + "[" + index + "]";
      validateLabelValue(
          objectAt(segments.get(index), segmentPath),
          segmentPath,
          SlackLimits.DATA_VISUALIZATION_SEGMENT_LABEL_MAX_LENGTH,
          true);
    }
  }

  private static void validateInput(Map<String, Object> value, String path) {
    textLength(
        value.get("label"), child(path, "label.text"), 0, SlackLimits.INPUT_LABEL_MAX_LENGTH);
    if (value.containsKey("hint")) {
      textLength(value.get("hint"), child(path, "hint.text"), 0, SlackLimits.INPUT_HINT_MAX_LENGTH);
    }
    Map<String, Object> element = objectAt(value.get("element"), child(path, "element"));
    if (!INPUT_ELEMENT_TYPES.contains(objectType(element))) {
      fail(
          ErrorCategory.TYPE_MISMATCH,
          child(path, "element"),
          "expected an input-compatible element");
    }
  }

  private static void validateVideo(Map<String, Object> value, String path) {
    if (value.get("alt_text") instanceof String altText) {
      stringLength(altText, child(path, "alt_text"), 0, SlackLimits.VIDEO_ALT_TEXT_MAX_LENGTH);
    }
    textLength(
        value.get("title"), child(path, "title.text"), 0, SlackLimits.VIDEO_TITLE_MAX_LENGTH);
    checkOptionalString(value, "author_name", path, SlackLimits.VIDEO_AUTHOR_NAME_MAX_LENGTH);
    checkOptionalString(value, "provider_name", path, SlackLimits.VIDEO_PROVIDER_NAME_MAX_LENGTH);
    checkOptionalText(value, "description", path, SlackLimits.VIDEO_DESCRIPTION_MAX_LENGTH);
    checkOptionalString(value, "thumbnail_url", path, SlackLimits.VIDEO_THUMBNAIL_URL_MAX_LENGTH);
    checkOptionalString(value, "video_url", path, SlackLimits.VIDEO_VIDEO_URL_MAX_LENGTH);
    checkOptionalString(value, "title_url", path, SlackLimits.VIDEO_TITLE_URL_MAX_LENGTH);
    checkOptionalString(
        value, "provider_icon_url", path, SlackLimits.VIDEO_PROVIDER_ICON_URL_MAX_LENGTH);
  }

  private static void validateView(Map<String, Object> value, String path, String type) {
    List<?> blocks = listAt(value.get("blocks"), child(path, "blocks"));
    sliceLength(blocks, child(path, "blocks"), 0, SlackLimits.VIEW_BLOCKS_MAX_ITEMS);
    validateSurface(blocks, type, child(path, "blocks"));
    int[] totals = new int[4];
    addMessageTotals(blocks, totals);
    if ("home".equals(type) && totals[2] > SlackLimits.HOME_DATA_VISUALIZATIONS_MAX_ITEMS) {
      fail(
          ErrorCategory.LENGTH_EXCEEDED,
          path,
          "a Home tab may contain at most six data visualization blocks");
    }
    if (totals[0] > SlackLimits.MARKDOWN_TOTAL_TEXT_MAX_LENGTH) {
      fail(ErrorCategory.LENGTH_EXCEEDED, path, "view markdown total exceeded");
    }
    checkOptionalString(
        value, "private_metadata", path, SlackLimits.VIEW_PRIVATE_METADATA_MAX_LENGTH);
    checkOptionalString(value, "callback_id", path, SlackLimits.VIEW_CALLBACK_ID_MAX_LENGTH);
    checkOptionalString(value, "external_id", path, SlackLimits.VIEW_EXTERNAL_ID_MAX_LENGTH);
    if (type.equals("modal")) {
      if (!value.containsKey("submit")) {
        for (int index = 0; index < blocks.size(); index++) {
          String blockPath = child(path, "blocks") + "[" + index + "]";
          if (containsInput(objectAt(blocks.get(index), blockPath))) {
            fail(
                ErrorCategory.MISSING_REQUIRED,
                child(path, "submit"),
                "required when the modal contains an input block (" + blockPath + ")");
          }
        }
      }
      checkOptionalText(value, "title", path, SlackLimits.VIEW_TITLE_MAX_LENGTH);
      checkOptionalText(value, "close", path, SlackLimits.VIEW_CLOSE_MAX_LENGTH);
      checkOptionalText(value, "submit", path, SlackLimits.VIEW_SUBMIT_MAX_LENGTH);
    }
  }

  private static void validateOptionGroup(Map<String, Object> value, String path) {
    require(value, "label", path);
    textLength(
        value.get("label"),
        child(path, "label.text"),
        0,
        SlackLimits.OPTION_GROUP_LABEL_MAX_LENGTH);
    List<?> options = listAt(value.get("options"), child(path, "options"));
    sliceLength(
        options,
        child(path, "options"),
        SlackLimits.OPTION_GROUP_OPTIONS_MIN_ITEMS,
        SlackLimits.OPTION_GROUP_OPTIONS_MAX_ITEMS);
    validateOptions(options, child(path, "options"));
  }

  private static void validateFeedbackButton(Map<String, Object> value, String path) {
    require(value, "text", path);
    require(value, "value", path);
    textLength(
        value.get("text"),
        child(path, "text.text"),
        0,
        SlackLimits.FEEDBACK_BUTTON_TEXT_MAX_LENGTH);
    checkOptionalString(value, "value", path, SlackLimits.FEEDBACK_BUTTON_VALUE_MAX_LENGTH);
    checkOptionalString(
        value,
        "accessibility_label",
        path,
        SlackLimits.FEEDBACK_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH);
  }

  private static void validateDispatchActionConfiguration(Map<String, Object> value, String path) {
    require(value, "trigger_actions_on", path);
    sliceLength(
        listAt(value.get("trigger_actions_on"), child(path, "trigger_actions_on")),
        child(path, "trigger_actions_on"),
        SlackLimits.DISPATCH_ACTION_CONFIGURATION_TRIGGER_ACTIONS_ON_MIN_ITEMS,
        SlackLimits.DISPATCH_ACTION_CONFIGURATION_TRIGGER_ACTIONS_ON_MAX_ITEMS);
  }

  private static void validateDataSeries(Map<String, Object> value, String path) {
    String name = stringAt(value.get("name"), child(path, "name"));
    stringLength(
        name, child(path, "name"), 0, SlackLimits.DATA_VISUALIZATION_SERIES_NAME_MAX_LENGTH);
    List<?> data = listAt(value.get("data"), child(path, "data"));
    sliceLength(
        data,
        child(path, "data"),
        SlackLimits.DATA_VISUALIZATION_DATA_MIN_ITEMS,
        SlackLimits.DATA_VISUALIZATION_DATA_MAX_ITEMS);
  }

  private static void validateAxisConfig(Map<String, Object> value, String path) {
    List<?> categories = listAt(value.get("categories"), child(path, "categories"));
    sliceLength(
        categories,
        child(path, "categories"),
        SlackLimits.DATA_VISUALIZATION_CATEGORIES_MIN_ITEMS,
        SlackLimits.DATA_VISUALIZATION_CATEGORIES_MAX_ITEMS);
    Set<String> seen = new java.util.HashSet<>();
    for (int index = 0; index < categories.size(); index++) {
      String itemPath = child(path, "categories") + "[" + index + "]";
      String category = stringAt(categories.get(index), itemPath);
      stringLength(category, itemPath, 0, SlackLimits.DATA_VISUALIZATION_CATEGORY_LABEL_MAX_LENGTH);
      if (!seen.add(category)) {
        fail(ErrorCategory.INVALID_USAGE, child(path, "categories"), "expected unique labels");
      }
    }
    checkOptionalString(
        value, "x_label", path, SlackLimits.DATA_VISUALIZATION_AXIS_LABEL_MAX_LENGTH);
    checkOptionalString(
        value, "y_label", path, SlackLimits.DATA_VISUALIZATION_AXIS_LABEL_MAX_LENGTH);
  }

  private static void validateConfirmation(Map<String, Object> value, String path) {
    Map<String, Integer> limits =
        Map.of(
            "title",
            SlackLimits.CONFIRMATION_TITLE_MAX_LENGTH,
            "text",
            SlackLimits.CONFIRMATION_TEXT_MAX_LENGTH,
            "confirm",
            SlackLimits.CONFIRMATION_CONFIRM_MAX_LENGTH,
            "deny",
            SlackLimits.CONFIRMATION_DENY_MAX_LENGTH);
    for (Map.Entry<String, Integer> field : limits.entrySet()) {
      require(value, field.getKey(), path);
      textLength(
          value.get(field.getKey()), child(path, field.getKey() + ".text"), 0, field.getValue());
    }
  }

  private static void validateOption(Map<String, Object> value, String path) {
    require(value, "text", path);
    require(value, "value", path);
    textLength(value.get("text"), child(path, "text.text"), 0, SlackLimits.OPTION_TEXT_MAX_LENGTH);
    checkOptionalString(value, "value", path, SlackLimits.OPTION_VALUE_MAX_LENGTH);
    checkOptionalText(value, "description", path, SlackLimits.OPTION_DESCRIPTION_MAX_LENGTH);
    checkOptionalString(value, "url", path, SlackLimits.OPTION_URL_MAX_LENGTH);
  }

  private static void validateOptions(List<?> values, String path) {
    for (int index = 0; index < values.size(); index++) {
      String optionPath = path + "[" + index + "]";
      validateOption(objectAt(values.get(index), optionPath), optionPath);
    }
  }

  private static void validateTable(Map<String, Object> value, String path, boolean dataTable) {
    List<?> rows = listAt(value.get("rows"), child(path, "rows"));
    int minimumRows = dataTable ? SlackLimits.DATA_TABLE_ROWS_MIN_ITEMS : 1;
    int maximumRows =
        dataTable ? SlackLimits.DATA_TABLE_ROWS_MAX_ITEMS : SlackLimits.TABLE_ROWS_MAX_ITEMS;
    int minimumColumns = dataTable ? SlackLimits.DATA_TABLE_COLUMNS_MIN_ITEMS : 0;
    int maximumColumns =
        dataTable ? SlackLimits.DATA_TABLE_COLUMNS_MAX_ITEMS : SlackLimits.TABLE_COLUMNS_MAX_ITEMS;
    sliceLength(rows, child(path, "rows"), minimumRows, maximumRows);
    int columns = -1;
    int contentLength = 0;
    for (int rowIndex = 0; rowIndex < rows.size(); rowIndex++) {
      String rowPath = child(path, "rows") + "[" + rowIndex + "]";
      List<?> row = listAt(rows.get(rowIndex), rowPath);
      sliceLength(row, rowPath, minimumColumns, maximumColumns);
      if (columns < 0) {
        columns = row.size();
      } else if (dataTable && row.size() != columns) {
        fail(ErrorCategory.INVALID_USAGE, rowPath, "column count differs");
      }
      for (int cellIndex = 0; cellIndex < row.size(); cellIndex++) {
        String cellPath = rowPath + "[" + cellIndex + "]";
        Map<String, Object> cell = objectAt(row.get(cellIndex), cellPath);
        Set<String> allowed = dataTable ? DATA_TABLE_CELL_TYPES : TABLE_CELL_TYPES;
        if (!allowed.contains(objectType(cell))) {
          fail(ErrorCategory.TYPE_MISMATCH, cellPath, "unsupported table cell");
        }
        if (dataTable && rowIndex == 0 && "rich_text".equals(objectType(cell))) {
          fail(ErrorCategory.TYPE_MISMATCH, cellPath, "header cells cannot contain rich text");
        }
        contentLength += textCharacterCount(cell);
        if (dataTable && Set.of("raw_text", "raw_number").contains(objectType(cell))) {
          stringLength(
              stringAt(cell.get("text"), child(cellPath, "text")),
              child(cellPath, "text"),
              SlackLimits.DATA_TABLE_CELL_TEXT_MIN_LENGTH,
              0);
        }
      }
    }
    if (value.containsKey("column_settings")) {
      if (dataTable) {
        fail(
            ErrorCategory.INVALID_USAGE,
            child(path, "column_settings"),
            "data tables do not support column_settings");
      }
      sliceLength(
          listAt(value.get("column_settings"), child(path, "column_settings")),
          child(path, "column_settings"),
          0,
          SlackLimits.TABLE_COLUMN_SETTINGS_MAX_ITEMS);
      List<?> settings = listAt(value.get("column_settings"), child(path, "column_settings"));
      for (int index = 0; index < settings.size(); index++) {
        if (settings.get(index) == null) continue;
        String settingPath = child(path, "column_settings") + "[" + index + "]";
        Map<String, Object> setting = objectAt(settings.get(index), settingPath);
        if (setting.containsKey("align")
            && (!(setting.get("align") instanceof String alignment)
                || !Set.of("left", "center", "right").contains(alignment))) {
          fail(
              ErrorCategory.TYPE_MISMATCH,
              child(settingPath, "align"),
              "expected left, center or right");
        }
        if (setting.containsKey("is_wrapped") && !(setting.get("is_wrapped") instanceof Boolean)) {
          fail(ErrorCategory.TYPE_MISMATCH, child(settingPath, "is_wrapped"), "expected a boolean");
        }
      }
    }
    if (!dataTable && contentLength > SlackLimits.TABLE_CONTENT_MAX_LENGTH) {
      fail(
          ErrorCategory.LENGTH_EXCEEDED,
          child(path, "rows"),
          "table content exceeds maximum " + SlackLimits.TABLE_CONTENT_MAX_LENGTH);
    }
    if (dataTable) {
      Double pageSize = number(value.get("page_size"));
      if (pageSize != null
          && (pageSize < SlackLimits.DATA_TABLE_PAGE_SIZE_MIN
              || pageSize > SlackLimits.DATA_TABLE_PAGE_SIZE_MAX)) {
        fail(
            ErrorCategory.OUT_OF_RANGE,
            child(path, "page_size"),
            "expected a value between "
                + SlackLimits.DATA_TABLE_PAGE_SIZE_MIN
                + " and "
                + SlackLimits.DATA_TABLE_PAGE_SIZE_MAX);
      }
      checkRange(
          value,
          "row_header_column_index",
          path,
          SlackLimits.DATA_TABLE_ROW_HEADER_COLUMN_INDEX_MIN,
          Integer.MAX_VALUE);
      String caption = stringAt(value.get("caption"), child(path, "caption"));
      stringLength(caption, child(path, "caption"), 1, 0);
      if (contentLength > SlackLimits.DATA_TABLE_CONTENT_MAX_LENGTH) {
        fail(
            ErrorCategory.LENGTH_EXCEEDED,
            child(path, "rows"),
            "content exceeds maximum " + SlackLimits.DATA_TABLE_CONTENT_MAX_LENGTH);
      }
    }
  }

  private static void validateSeriesChart(Map<String, Object> value, String path) {
    List<?> series = listAt(value.get("series"), child(path, "series"));
    sliceLength(
        series,
        child(path, "series"),
        SlackLimits.DATA_VISUALIZATION_SERIES_MIN_ITEMS,
        SlackLimits.DATA_VISUALIZATION_SERIES_MAX_ITEMS);
    Map<String, Object> axis = objectAt(value.get("axis_config"), child(path, "axis_config"));
    validateAxisConfig(axis, child(path, "axis_config"));
    List<?> categories = listAt(axis.get("categories"), child(path, "axis_config.categories"));
    Set<String> categorySet = new java.util.HashSet<>();
    for (Object raw : categories) {
      categorySet.add(stringAt(raw, child(path, "axis_config.categories")));
    }
    Set<String> names = new java.util.HashSet<>();
    for (int index = 0; index < series.size(); index++) {
      String itemPath = child(path, "series") + "[" + index + "]";
      Map<String, Object> item = objectAt(series.get(index), itemPath);
      validateDataSeries(item, itemPath);
      String name = stringAt(item.get("name"), child(itemPath, "name"));
      if (!names.add(name)) {
        fail(ErrorCategory.INVALID_USAGE, child(path, "series"), "series names must be unique");
      }
      List<?> points = listAt(item.get("data"), child(itemPath, "data"));
      Set<String> seen = new java.util.HashSet<>();
      for (int pointIndex = 0; pointIndex < points.size(); pointIndex++) {
        String pointPath = child(itemPath, "data") + "[" + pointIndex + "]";
        Map<String, Object> point = objectAt(points.get(pointIndex), pointPath);
        validateLabelValue(
            point, pointPath, SlackLimits.DATA_VISUALIZATION_POINT_LABEL_MAX_LENGTH, false);
        seen.add(stringAt(point.get("label"), child(pointPath, "label")));
      }
      if (points.size() != categorySet.size() || !seen.equals(categorySet)) {
        fail(
            ErrorCategory.INVALID_USAGE,
            child(itemPath, "data"),
            "expected exactly one point for every axis category");
      }
    }
  }

  private static void validateLabelValue(
      Map<String, Object> value, String path, int labelMaximum, boolean positive) {
    require(value, "label", path);
    String label = stringAt(value.get("label"), child(path, "label"));
    stringLength(label, child(path, "label"), 0, labelMaximum);
    Double number = number(value.get("value"));
    if (number == null || !Double.isFinite(number)) {
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "value"), "expected a finite number");
      return;
    }
    if (positive && number <= SlackLimits.DATA_VISUALIZATION_SEGMENT_VALUE_EXCLUSIVE_MIN) {
      fail(
          ErrorCategory.OUT_OF_RANGE,
          child(path, "value"),
          "expected a value greater than "
              + SlackLimits.DATA_VISUALIZATION_SEGMENT_VALUE_EXCLUSIVE_MIN);
    }
  }

  private static void validateMessageCollections(Map<String, Object> value, String path) {
    if (value.containsKey("blocks")) {
      List<?> blocks = listAt(value.get("blocks"), child(path, "blocks"));
      sliceLength(blocks, child(path, "blocks"), 0, SlackLimits.MESSAGE_BLOCKS_MAX_ITEMS);
      validateSurface(blocks, "message", child(path, "blocks"));
    }
    if (value.containsKey("attachments")) {
      List<?> attachments = listAt(value.get("attachments"), child(path, "attachments"));
      sliceLength(
          attachments, child(path, "attachments"), 0, SlackLimits.MESSAGE_ATTACHMENTS_MAX_ITEMS);
      for (int index = 0; index < attachments.size(); index++) {
        String attachmentPath = child(path, "attachments") + "[" + index + "]";
        require(objectAt(attachments.get(index), attachmentPath), "blocks", attachmentPath);
      }
    }
    // Slack limits markdown block text and data table cell text across the whole message.
    int[] totals = new int[4];
    addMessageTotals(value.get("blocks"), totals);
    if (value.get("attachments") instanceof List<?> attachments) {
      for (Object attachment : attachments) {
        addMessageTotals(objectAt(attachment, path).get("blocks"), totals);
      }
    }
    if (totals[2] > SlackLimits.MESSAGE_DATA_VISUALIZATIONS_MAX_ITEMS) {
      fail(
          ErrorCategory.LENGTH_EXCEEDED,
          path,
          "a message may contain at most two data visualization blocks");
    }
    if (totals[0] > SlackLimits.MARKDOWN_TOTAL_TEXT_MAX_LENGTH) {
      fail(
          ErrorCategory.LENGTH_EXCEEDED,
          path,
          "markdown text totals "
              + totals[0]
              + ", exceeding maximum "
              + SlackLimits.MARKDOWN_TOTAL_TEXT_MAX_LENGTH);
    }
    if (totals[3] > SlackLimits.TABLE_TOTAL_CONTENT_MAX_LENGTH) {
      fail(
          ErrorCategory.LENGTH_EXCEEDED,
          path,
          "message table content exceeds maximum " + SlackLimits.TABLE_TOTAL_CONTENT_MAX_LENGTH);
    }
    if (totals[1] > SlackLimits.DATA_TABLE_TOTAL_CONTENT_MAX_LENGTH) {
      fail(
          ErrorCategory.LENGTH_EXCEEDED,
          path,
          "data table content totals "
              + totals[1]
              + ", exceeding maximum "
              + SlackLimits.DATA_TABLE_TOTAL_CONTENT_MAX_LENGTH);
    }
  }

  /** Adds markdown text, data table text, chart counts and plain table text to the totals. */
  private static void addMessageTotals(@Nullable Object value, int[] totals) {
    if (value instanceof Map<?, ?> map) {
      Object type = map.get("type");
      if ("markdown".equals(type) && map.get("text") instanceof String text) {
        totals[0] += text.codePointCount(0, text.length());
      } else if ("data_visualization".equals(type)) {
        totals[2]++;
      } else if ("table".equals(type)) {
        totals[3] += textCharacterCount(map.get("rows"));
      } else if ("data_table".equals(type)) {
        totals[1] += textCharacterCount(map.get("rows"));
      } else if ("container".equals(type) || "layout".equals(type)) {
        addMessageTotals(compositeChildren(objectAt(map, "blocks"), true), totals);
      }
    } else if (value instanceof List<?> list) {
      for (Object item : list) {
        addMessageTotals(item, totals);
      }
    }
  }

  private static void validateSurface(List<?> blocks, String surface, String path) {
    Set<String> allowed =
        Objects.requireNonNull(SlackVocabulary.SURFACE_BLOCK_TYPES.get(surface), surface);
    for (int index = 0; index < blocks.size(); index++) {
      String blockPath = path + "[" + index + "]";
      Map<String, Object> block = objectAt(blocks.get(index), blockPath);
      String type = objectType(block);
      validateSurface(compositeChildren(block, false), surface, child(blockPath, "children"));
      if ("layout".equals(type) && block.containsKey("fallback"))
        validateSurface(
            listAt(block.get("fallback"), child(blockPath, "fallback")),
            surface,
            child(blockPath, "fallback"));
      if (!allowed.contains(type)) {
        fail(
            ErrorCategory.TYPE_MISMATCH,
            blockPath + ".type",
            "block type " + type + " is not supported on " + surface + " surfaces");
      }
    }
  }

  private static void validateNested(
      @Nullable Object value, String path, boolean nullableItems, boolean inline) {
    if (value == null) {
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected a value, not null");
    } else if (value instanceof Map<?, ?>) {
      validateObject(objectAt(value, path), path, inline);
    } else if (value instanceof List<?> list) {
      for (int index = 0; index < list.size(); index++) {
        if (list.get(index) == null && nullableItems) continue;
        validateNested(list.get(index), path + "[" + index + "]", false, inline);
      }
    } else if (value instanceof Double number && !Double.isFinite(number)) {
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected a finite number");
    } else if (value instanceof Float number && !Float.isFinite(number)) {
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected a finite number");
    }
  }

  private static Map<String, Object> objectAt(@Nullable Object value, String path) {
    if (!(value instanceof Map<?, ?> map)) {
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected an object");
      throw new AssertionError("unreachable");
    }
    Map<String, Object> result = new LinkedHashMap<>();
    for (Map.Entry<?, ?> entry : map.entrySet()) {
      if (!(entry.getKey() instanceof String key)) {
        fail(ErrorCategory.TYPE_MISMATCH, path, "expected string object keys");
      } else {
        result.put(key, entry.getValue());
      }
    }
    return result;
  }

  private static List<?> listAt(@Nullable Object value, String path) {
    if (!(value instanceof List<?> list)) {
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected an array");
      throw new AssertionError("unreachable");
    }
    return list;
  }

  private static String stringAt(@Nullable Object value, String path) {
    if (!(value instanceof String text)) {
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected a string");
      throw new AssertionError("unreachable");
    }
    return text;
  }

  private static String objectType(Map<String, Object> value) {
    return value.get("type") instanceof String type ? type : "";
  }

  private static void textLength(@Nullable Object value, String path, int minimum, int maximum) {
    String text;
    if (value instanceof String direct) {
      text = direct;
    } else if (value instanceof Map<?, ?>) {
      text = stringAt(objectAt(value, path).get("text"), path);
    } else {
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected text");
      throw new AssertionError("unreachable");
    }
    stringLength(text, path, minimum, maximum);
  }

  private static void stringLength(String value, String path, int minimum, int maximum) {
    int size = value.codePointCount(0, value.length());
    if (minimum > 0 && size < minimum) {
      fail(ErrorCategory.LENGTH_EXCEEDED, path, size + " is less than minimum " + minimum);
    }
    if (maximum > 0 && size > maximum) {
      fail(ErrorCategory.LENGTH_EXCEEDED, path, size + " exceeds maximum " + maximum);
    }
  }

  private static void sliceLength(List<?> value, String path, int minimum, int maximum) {
    if (minimum > 0 && value.size() < minimum) {
      fail(ErrorCategory.LENGTH_EXCEEDED, path, value.size() + " is less than minimum " + minimum);
    }
    if (maximum > 0 && value.size() > maximum) {
      fail(ErrorCategory.LENGTH_EXCEEDED, path, value.size() + " exceeds maximum " + maximum);
    }
  }

  private static @Nullable Double number(@Nullable Object value) {
    return value instanceof Number number ? number.doubleValue() : null;
  }

  private static int textCharacterCount(@Nullable Object value) {
    if (value instanceof Map<?, ?>) {
      Map<String, Object> object = objectAt(value, "");
      return switch (objectType(object)) {
        case "raw_text", "raw_number", "text", "link", "file", "citation" ->
            object.get("text") instanceof String text ? text.codePointCount(0, text.length()) : 0;
        case "rich_text",
            "rich_text_section",
            "rich_text_list",
            "rich_text_quote",
            "rich_text_preformatted" ->
            textCharacterCount(object.get("elements"));
        default -> 0;
      };
    }
    if (value instanceof List<?> list) {
      int total = 0;
      for (Object item : list) {
        total += textCharacterCount(item);
      }
      return total;
    }
    return 0;
  }

  private static void checkOptionalString(
      Map<String, Object> value, String field, String path, int maximum) {
    if (value.get(field) instanceof String text) {
      stringLength(text, child(path, field), 0, maximum);
    }
  }

  private static void checkRange(
      Map<String, Object> value, String field, String path, int minimum, int maximum) {
    Double number = number(value.get(field));
    if (number != null && (number < minimum || number > maximum)) {
      fail(
          ErrorCategory.OUT_OF_RANGE,
          child(path, field),
          maximum == Integer.MAX_VALUE
              ? "expected a value of at least " + minimum
              : "expected a value between " + minimum + " and " + maximum);
    }
  }

  private static void checkOptionalText(
      Map<String, Object> value, String field, String path, int maximum) {
    if (value.containsKey(field)) {
      textLength(value.get(field), child(path, field + ".text"), 0, maximum);
    }
  }

  private static void require(Map<String, Object> value, String field, String path) {
    if (!value.containsKey(field)) {
      fail(ErrorCategory.MISSING_REQUIRED, path, "expected " + field);
    }
  }

  private static String child(String path, String field) {
    return path.isEmpty() ? field : path + "." + field;
  }

  private static void fail(ErrorCategory category, String path, String message) {
    throw new ValidationException(category, path, message);
  }

  private record DecimalParts(int sign, String digits, java.math.BigInteger rank) {}

  private static DecimalParts decimalParts(String text) {
    String[] parts = text.toLowerCase(java.util.Locale.ROOT).split("e", -1);
    java.math.BigInteger exponent =
        parts.length == 2 ? new java.math.BigInteger(parts[1]) : java.math.BigInteger.ZERO;
    String mantissa = parts[0].replaceFirst("^[+-]", "");
    int dot = mantissa.indexOf('.');
    int fraction = dot < 0 ? 0 : mantissa.length() - dot - 1;
    String digits = mantissa.replace(".", "").replaceFirst("^0+", "");
    int sign = digits.isEmpty() ? 0 : parts[0].startsWith("-") ? -1 : 1;
    return new DecimalParts(
        sign, digits, exponent.add(java.math.BigInteger.valueOf(digits.length() - fraction)));
  }

  private static int compareDecimal(String left, String right) {
    DecimalParts a = decimalParts(left), b = decimalParts(right);
    if (a.sign() != b.sign()) return Integer.compare(a.sign(), b.sign());
    if (a.sign() == 0) return 0;
    int rank = a.rank().compareTo(b.rank());
    if (rank != 0) return rank * a.sign();
    int width = Math.max(a.digits().length(), b.digits().length());
    return Integer.signum(
            (a.digits() + "0".repeat(width - a.digits().length()))
                .compareTo(b.digits() + "0".repeat(width - b.digits().length())))
        * a.sign();
  }

  private static @Nullable String decimalBound(@Nullable Object value, String path) {
    if (value == null) return null;
    if (!(value instanceof String))
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected a decimal string");
    String text = (String) value;
    if (!text.matches("[+-]?(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?"))
      fail(ErrorCategory.TYPE_MISMATCH, path, "expected a decimal string");
    return text;
  }

  private static final Set<String> LAYOUT_CHILDREN =
      Set.of(
          "actions",
          "alert",
          "card",
          "carousel",
          "container",
          "context",
          "data_table",
          "data_visualization",
          "divider",
          "file",
          "header",
          "image",
          "input",
          "rich_text",
          "section",
          "table",
          "video");
  private static final Set<String> LAYOUT_FALLBACK =
      Set.of("context", "divider", "header", "image", "rich_text", "section", "table", "video");

  private static void layoutKeys(Map<String, Object> value, String path, Set<String> keys) {
    for (String key : value.keySet())
      if (!keys.contains(key))
        fail(ErrorCategory.TYPE_MISMATCH, child(path, key), "unsupported property");
  }

  private static void layoutChoice(
      Map<String, Object> value, String field, String path, Set<String> values) {
    if (value.containsKey(field)
        && !values.contains(stringAt(value.get(field), child(path, field))))
      fail(ErrorCategory.TYPE_MISMATCH, child(path, field), "unsupported value");
  }

  private static void validateLayoutItem(Map<String, Object> value, String path) {
    layoutKeys(value, path, Set.of("block", "width", "horizontal_alignment"));
    require(value, "block", path);
    if (!LAYOUT_CHILDREN.contains(objectType(objectAt(value.get("block"), child(path, "block")))))
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "block"), "unsupported layout child");
    layoutChoice(value, "width", path, Set.of("narrow", "standard", "wide"));
    layoutChoice(value, "horizontal_alignment", path, Set.of("start", "center", "end"));
  }

  private static void validateLayoutRow(Map<String, Object> value, String path) {
    layoutKeys(value, path, Set.of("items"));
    require(value, "items", path);
    List<?> items = listAt(value.get("items"), child(path, "items"));
    sliceLength(
        items,
        child(path, "items"),
        SlackLimits.LAYOUT_ITEMS_MIN_ITEMS,
        SlackLimits.LAYOUT_ITEMS_MAX_ITEMS);
    int total = 0, chart = 0, wide = 0;
    for (int i = 0; i < items.size(); i++) {
      String itemPath = path + ".items[" + i + "]";
      Map<String, Object> item = objectAt(items.get(i), itemPath);
      validateLayoutItem(item, itemPath);
      int weight =
          "narrow".equals(item.get("width")) ? 1 : "wide".equals(item.get("width")) ? 3 : 2;
      total += weight;
      String type = objectType(objectAt(item.get("block"), child(itemPath, "block")));
      if (Set.of("carousel", "data_table", "data_visualization").contains(type)) wide++;
      if (type.equals("data_visualization")) chart = weight;
    }
    if (wide > 1)
      fail(
          ErrorCategory.INVALID_USAGE,
          path,
          "at most one carousel, data table, or data visualization per row");
    if (chart > 0 && chart * 2 <= total)
      fail(
          ErrorCategory.INVALID_USAGE,
          path,
          "a data visualization requires more than half the row weight");
  }

  private static void validateLayout(Map<String, Object> value, String path) {
    require(value, "label", path);
    require(value, "rows", path);
    stringLength(
        stringAt(value.get("label"), child(path, "label")),
        child(path, "label"),
        SlackLimits.LAYOUT_LABEL_MIN_LENGTH,
        SlackLimits.LAYOUT_LABEL_MAX_LENGTH);
    List<?> rows = listAt(value.get("rows"), child(path, "rows"));
    sliceLength(
        rows,
        child(path, "rows"),
        SlackLimits.LAYOUT_ROWS_MIN_ITEMS,
        SlackLimits.LAYOUT_ROWS_MAX_ITEMS);
    for (int i = 0; i < rows.size(); i++)
      validateLayoutRow(
          objectAt(rows.get(i), path + ".rows[" + i + "]"), path + ".rows[" + i + "]");
    if (value.containsKey("is_label_visible")
        && !(value.get("is_label_visible") instanceof Boolean))
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "is_label_visible"), "expected a boolean");
    layoutChoice(value, "grid_lines", path, Set.of("none", "rows", "outer"));
    if (value.containsKey("fallback")) {
      List<?> blocks = listAt(value.get("fallback"), child(path, "fallback"));
      for (int i = 0; i < blocks.size(); i++)
        if (!LAYOUT_FALLBACK.contains(
            objectType(objectAt(blocks.get(i), path + ".fallback[" + i + "]"))))
          fail(
              ErrorCategory.TYPE_MISMATCH,
              path + ".fallback[" + i + "]",
              "unsupported fallback block");
    }
    validateCompositeDepth(value, path, 0, false);
  }

  private static List<?> compositeChildren(Map<String, Object> value, boolean includeFallback) {
    String type = objectType(value);
    if (type.equals("container"))
      return Collections.unmodifiableList(listAt(value.get("child_blocks"), "child_blocks"));
    if (!type.equals("layout")) return List.of();
    List<Object> result = new java.util.ArrayList<>();
    for (Object row : listAt(value.get("rows"), "rows"))
      for (Object item : listAt(objectAt(row, "row").get("items"), "items"))
        result.add(objectAt(item, "item").get("block"));
    if (includeFallback && value.containsKey("fallback"))
      result.addAll(listAt(value.get("fallback"), "fallback"));
    return Collections.unmodifiableList(result);
  }

  private static void validateCompositeDepth(
      Map<String, Object> value, String path, int depth, boolean hasLayout) {
    String type = objectType(value);
    hasLayout = hasLayout || type.equals("layout");
    if (type.equals("layout") || type.equals("container")) depth++;
    if (hasLayout && depth > 2)
      fail(
          ErrorCategory.INVALID_USAGE,
          path,
          "layout/container nesting exceeds two composite levels");
    for (Object block : compositeChildren(value, false))
      validateCompositeDepth(objectAt(block, path), path, depth, hasLayout);
  }

  private static boolean containsInput(Map<String, Object> block) {
    if ("input".equals(objectType(block))) return true;
    for (Object child : compositeChildren(block, true))
      if (containsInput(objectAt(child, "block"))) return true;
    return false;
  }

  private static void validateAuthProvider(Map<String, Object> value, String path) {
    stringLength(
        stringAt(value.get("value"), child(path, "value")),
        child(path, "value"),
        SlackLimits.AUTH_PROVIDER_VALUE_MIN_LENGTH,
        SlackLimits.AUTH_PROVIDER_VALUE_MAX_LENGTH);
    if (!(value.get("is_connected") instanceof Boolean))
      fail(ErrorCategory.TYPE_MISMATCH, child(path, "is_connected"), "expected a boolean");
    Map<String, Integer> bounds =
        Map.of(
            "name",
            SlackLimits.AUTH_PROVIDER_NAME_MAX_LENGTH,
            "description",
            SlackLimits.AUTH_PROVIDER_DESCRIPTION_MAX_LENGTH,
            "connected_identity",
            SlackLimits.AUTH_PROVIDER_CONNECTED_IDENTITY_MAX_LENGTH,
            "connected_context",
            SlackLimits.AUTH_PROVIDER_CONNECTED_CONTEXT_MAX_LENGTH);
    for (var entry : bounds.entrySet()) {
      String key = entry.getKey();
      if (!value.containsKey(key)) continue;
      var text = objectAt(value.get(key), child(path, key));
      if (!"plain_text".equals(text.get("type")))
        fail(ErrorCategory.TYPE_MISMATCH, child(path, key), "expected plain text");
      textLength(text, child(path, key), 1, entry.getValue());
    }
    for (String key : List.of("icon_url", "auth_url", "disconnect_url")) {
      if (!value.containsKey(key)) continue;
      String url = stringAt(value.get(key), child(path, key));
      stringLength(
          url,
          child(path, key),
          SlackLimits.AUTH_PROVIDER_URL_MIN_LENGTH,
          SlackLimits.AUTH_PROVIDER_URL_MAX_LENGTH);
      if (!(key.equals("icon_url") ? AUTH_PROVIDER_ICON_URL : AUTH_PROVIDER_URL)
          .matcher(url)
          .matches())
        fail(
            ErrorCategory.INVALID_USAGE,
            child(path, key),
            "expected HTTPS or permitted development loopback URL");
    }
    if (value.containsKey("accessory")) {
      var accessory = objectAt(value.get("accessory"), child(path, "accessory"));
      if (!"overflow".equals(accessory.get("type")))
        fail(ErrorCategory.TYPE_MISMATCH, child(path, "accessory"), "expected overflow");
      if ("auth_provider_connect".equals(accessory.get("action_id"))
          || "auth_provider_disconnect".equals(accessory.get("action_id")))
        fail(ErrorCategory.INVALID_USAGE, child(path, "accessory.action_id"), "reserved action ID");
    }
    if (value.containsKey("fallback")) {
      var blocks = listAt(value.get("fallback"), child(path, "fallback"));
      sliceLength(blocks, child(path, "fallback"), SlackLimits.AUTH_PROVIDER_FALLBACK_MIN_ITEMS, 0);
      for (int i = 0; i < blocks.size(); i++) {
        String p = child(path, "fallback") + "[" + i + "]";
        if (!Set.of("context", "divider", "header", "image", "section", "table", "video")
            .contains(objectType(objectAt(blocks.get(i), p))))
          fail(ErrorCategory.TYPE_MISMATCH, p, "unsupported auth-provider fallback block");
      }
    }
  }

  private static final Pattern AUTH_PROVIDER_URL =
      Pattern.compile(
          "\\A(https://[^/?#@\\x00-\\x20\\x7f]+|http://(?:localhost|127\\.0\\.0\\.1)(?::[0-9]+)?)(?:[/?#][^\\x00-\\x20\\x7f]*)?\\z");
  private static final Pattern AUTH_PROVIDER_ICON_URL =
      Pattern.compile("\\Ahttps://[^/?#@\\x00-\\x20\\x7f]+(?:[/?#][^\\x00-\\x20\\x7f]*)?\\z");

  private static void validateInlineStyle(
      Map<String, Object> value, String path, Set<String> allowed) {
    if (!value.containsKey("style")) return;
    String stylePath = child(path, "style");
    for (Map.Entry<String, Object> flag : objectAt(value.get("style"), stylePath).entrySet()) {
      if (!allowed.contains(flag.getKey()) || !(flag.getValue() instanceof Boolean))
        fail(
            ErrorCategory.TYPE_MISMATCH,
            child(stylePath, flag.getKey()),
            "unsupported or non-boolean style flag");
    }
  }
}
