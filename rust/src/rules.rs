//! Handwritten contextual rules. Typed values remain the public representation;
//! aggregate traversal borrows modeled children and keeps arbitrary JSON opaque.
use crate::generated::{HOME_BLOCKS, ICONS, LIMITS, MESSAGE_BLOCKS, MODAL_BLOCKS};
use crate::{
    Attachment, Block, DataTableBlock, DataTableCell, ErrorCategory as C, LayoutBlock, LayoutChild,
    RichTextBlockElement, RichTextSectionElement, RichTextStyle, TaskCardBlock, TaskStatus, Text,
    ValidationError,
};
use serde::ser::SerializeSeq;
use serde::{Serialize, Serializer};
use serde_json::Value;

fn fail(category: C, path: &str, message: &str) -> ValidationError {
    ValidationError::new(category, path, message)
}
fn limit(key: &str) -> i64 {
    LIMITS
        .iter()
        .find(|(k, _)| *k == key)
        .expect("generated limit key exists")
        .1
}
fn chars(v: &Value) -> usize {
    v.as_str().map_or(0, |s| s.chars().count())
}
fn array(v: &Value) -> &[Value] {
    v.as_array().map_or(&[], Vec::as_slice)
}
fn wire_length(v: &Value, key: &str, path: &str) -> Result<(), ValidationError> {
    if chars(v) > limit(key) as usize {
        return Err(fail(
            C::LengthExceeded,
            path,
            "text exceeds the field limit",
        ));
    }
    Ok(())
}
pub(crate) fn length(
    len: usize,
    min: Option<usize>,
    max: Option<usize>,
    path: &str,
) -> Result<(), ValidationError> {
    if min.is_some_and(|min| len < min) || max.is_some_and(|max| len > max) {
        return Err(fail(C::LengthExceeded, path, "length outside field bounds"));
    }
    Ok(())
}
pub(crate) fn text_len(text: &Text) -> usize {
    match text {
        Text::Plain(v) => v.text().chars().count(),
        Text::Markdown(v) => v.text().chars().count(),
    }
}
pub(crate) fn style(
    value: &RichTextStyle,
    allowed: &[&str],
    path: &str,
) -> Result<(), ValidationError> {
    for (key, value) in [
        ("bold", value.is_bold()),
        ("italic", value.is_italic()),
        ("strike", value.is_strike()),
        ("code", value.is_code()),
        ("highlight", value.is_highlight()),
        ("client_highlight", value.is_client_highlight()),
        ("unlink", value.is_unlink()),
        ("underline", value.is_underline()),
    ] {
        if value.is_some() && !allowed.contains(&key) {
            return Err(fail(
                C::TypeMismatch,
                &format!("{path}.{key}"),
                "style is not allowed on this element",
            ));
        }
    }
    Ok(())
}
pub(crate) fn coerce_text(value: Option<&mut Value>, kind: &str) {
    if let Some(v) = value {
        if let Some(text) = v.as_str() {
            *v = serde_json::json!({"type":kind,"text":text});
        }
    }
}
pub(crate) fn restore_tasks(value: Option<&mut Value>) {
    if let Some(Value::Array(tasks)) = value {
        for task in tasks {
            if let Value::Object(task) = task {
                task.entry("type")
                    .or_insert_with(|| Value::String("task_card".into()));
            }
        }
    }
}
struct PlanTask<'a>(&'a TaskCardBlock);
impl Serialize for PlanTask<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        self.0.serialize_value(serializer, false)
    }
}
pub(crate) struct PlanTasks<'a>(pub(crate) &'a [TaskCardBlock]);
impl Serialize for PlanTasks<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let mut seq = serializer.serialize_seq(Some(self.0.len()))?;
        for task in self.0 {
            seq.serialize_element(&PlanTask(task))?;
        }
        seq.end()
    }
}

pub(crate) fn control_state(
    disabled: Option<bool>,
    has_reason: bool,
    path: &str,
) -> Result<(), ValidationError> {
    match (has_reason, disabled) {
        (true, None) => Err(fail(
            C::MissingRequired,
            path,
            "required with disabled_reason",
        )),
        (true, Some(false)) => Err(fail(
            C::InvalidUsage,
            path,
            "disabled_reason requires disabled to be true",
        )),
        _ => Ok(()),
    }
}

pub(crate) fn validate(kind: &str, v: &Value, path: &str) -> Result<(), ValidationError> {
    let has = |key| v.get(key).is_some();
    let at = |key| format!("{path}.{key}");
    if kind == "ExternalMultiSelectElement" && has("focus_on_load") {
        return Err(fail(
            C::InvalidUsage,
            &at("focus_on_load"),
            "unsupported for external multi-select menus; omit this field",
        ));
    }
    match kind {
        "RichTextCodeBlock" => {
            for (index, element) in array(&v["elements"]).iter().enumerate() {
                let styled_emoji = element["type"] == "emoji" && element.get("style").is_some();
                if matches!(
                    element["type"].as_str(),
                    Some("date" | "color" | "file" | "citation" | "canvas_message_unfurl")
                ) || styled_emoji
                {
                    return Err(fail(
                        C::TypeMismatch,
                        &format!("{path}.elements[{index}]"),
                        "this inline element is not allowed in preformatted text",
                    ));
                }
            }
        }
        "AuthProviderBlock" => {
            for key in ["icon_url", "auth_url", "disconnect_url"] {
                if let Some(url) = v[key].as_str() {
                    if !auth_provider_url(url, key != "icon_url") {
                        return Err(fail(
                            C::InvalidUsage,
                            &at(key),
                            "expected HTTPS or permitted development loopback URL",
                        ));
                    }
                }
            }
            if matches!(
                v["accessory"]["action_id"].as_str(),
                Some("auth_provider_connect" | "auth_provider_disconnect")
            ) {
                return Err(fail(
                    C::InvalidUsage,
                    &at("accessory.action_id"),
                    "reserved action ID",
                ));
            }
        }
        "ButtonElement" => {
            if has("agent_prompt_display") && !has("agent_prompt") {
                return Err(fail(
                    C::MissingRequired,
                    &at("agent_prompt"),
                    "required when agent_prompt_display is supplied",
                ));
            }
        }
        "SlackIcon" => {
            if !ICONS.contains(&v["name"].as_str().unwrap_or("")) {
                return Err(fail(C::TypeMismatch, &at("name"), "unknown Slack icon"));
            }
        }
        "SectionBlock" => {
            if !has("text") && array(&v["fields"]).is_empty() {
                return Err(fail(C::MissingRequired, path, "expected text or fields"));
            }
            if has("fields") && array(&v["fields"]).is_empty() {
                return Err(fail(
                    C::MissingRequired,
                    &at("fields"),
                    "fields cannot be empty",
                ));
            }
        }
        "StaticSelectElement" | "StaticMultiSelectElement" => {
            if has("options") && has("option_groups") {
                return Err(fail(
                    C::MutuallyExclusive,
                    path,
                    "options and option_groups cannot coexist",
                ));
            }
        }
        "CardBlock" => {
            if !["hero_image", "title", "actions", "body"]
                .iter()
                .any(|k| has(k))
            {
                return Err(fail(C::MissingRequired, path, "card needs content"));
            }
            if has("icon") && has("slack_icon") {
                return Err(fail(
                    C::MutuallyExclusive,
                    path,
                    "image and Slack icons cannot coexist",
                ));
            }
        }
        "LayoutBlock" => composite_depth(v, path, 0, false)?,
        "LayoutItem" => layout_keys(v, &["block", "width", "horizontal_alignment"], path)?,
        "LayoutRow" => {
            layout_keys(v, &["items"], path)?;
            let items = array(&v["items"]);
            let wide = items
                .iter()
                .filter(|i| {
                    ["carousel", "data_table", "data_visualization"]
                        .contains(&i["block"]["type"].as_str().unwrap_or_default())
                })
                .count();
            if wide > 1 {
                return Err(fail(
                    C::InvalidUsage,
                    path,
                    "at most one wide-content block per row",
                ));
            }
            let total: usize = items.iter().map(layout_weight).sum();
            if items.iter().any(|i| {
                i["block"]["type"] == "data_visualization" && layout_weight(i) * 2 <= total
            }) {
                return Err(fail(
                    C::InvalidUsage,
                    path,
                    "a data visualization requires more than half the row weight",
                ));
            }
        }
        "ContainerBlock" => {
            composite_depth(v, path, 0, false)?;
            if !has("title") && !has("rich_text_title") {
                return Err(fail(C::MissingRequired, path, "expected a title"));
            }
            if v["default_collapsed"] == true && v["is_collapsible"] != true {
                return Err(fail(
                    C::InvalidUsage,
                    &at("default_collapsed"),
                    "requires is_collapsible",
                ));
            }
            if v["has_header_divider"] == true && v["is_collapsible"] == true {
                return Err(fail(
                    C::InvalidUsage,
                    &at("has_header_divider"),
                    "requires a non-collapsible container",
                ));
            }
        }
        "ImageBlock" | "ImageElement" => {
            if !has("image_url") && !has("slack_file") {
                return Err(fail(C::MissingRequired, path, "expected an image source"));
            }
            if has("image_url") && has("slack_file") {
                return Err(fail(
                    C::MutuallyExclusive,
                    path,
                    "expected one image source",
                ));
            }
        }
        "SlackFile" => {
            if has("id") == has("url") {
                return Err(fail(
                    C::MutuallyExclusive,
                    path,
                    "expected exactly one of id or url",
                ));
            }
            if let Some(id) = v["id"].as_str() {
                if id.len() < 9
                    || !id.starts_with('F')
                    || !id
                        .bytes()
                        .skip(1)
                        .all(|c| c.is_ascii_uppercase() || c.is_ascii_digit())
                {
                    return Err(fail(C::TypeMismatch, &at("id"), "invalid Slack file ID"));
                }
            }
        }
        "ConversationFilter" => {
            if ![
                "include",
                "exclude_external_shared_channels",
                "exclude_bot_users",
            ]
            .iter()
            .any(|k| has(k))
            {
                return Err(fail(C::MissingRequired, path, "expected a filter field"));
            }
            for (i, kind) in array(&v["include"]).iter().enumerate() {
                if !["im", "mpim", "private", "public"].contains(&kind.as_str().unwrap_or("")) {
                    return Err(fail(
                        C::TypeMismatch,
                        &format!("{path}.include[{i}]"),
                        "unknown conversation kind",
                    ));
                }
            }
        }
        "DispatchActionConfiguration" => {
            if !has("trigger_actions_on") {
                return Err(fail(
                    C::MissingRequired,
                    &at("trigger_actions_on"),
                    "required field is missing",
                ));
            }
        }
        "DatePickerElement" => {
            if let Some(value) = v.get("initial_date").and_then(Value::as_str) {
                let bytes = value.as_bytes();
                if bytes.len() != 10
                    || bytes[4] != b'-'
                    || bytes[7] != b'-'
                    || !bytes
                        .iter()
                        .enumerate()
                        .all(|(i, b)| i == 4 || i == 7 || b.is_ascii_digit())
                {
                    return Err(fail(
                        C::TypeMismatch,
                        &at("initial_date"),
                        "expected YYYY-MM-DD",
                    ));
                }
            }
        }
        "TimePickerElement" => {
            if let Some(value) = v.get("initial_time").and_then(Value::as_str) {
                let b = value.as_bytes();
                if b.len() != 5
                    || b[2] != b':'
                    || ![b[0], b[1], b[3], b[4]].iter().all(u8::is_ascii_digit)
                    || b[0] > b'2'
                    || (b[0] == b'2' && b[1] > b'3')
                    || b[3] > b'5'
                {
                    return Err(fail(
                        C::TypeMismatch,
                        &at("initial_time"),
                        "expected HH:mm in 24-hour time",
                    ));
                }
            }
        }
        "PlainTextInputElement" => {
            if let (Some(min), Some(max)) = (v["min_length"].as_i64(), v["max_length"].as_i64()) {
                if min > max {
                    return Err(fail(
                        C::OutOfRange,
                        &at("min_length"),
                        "cannot exceed max_length",
                    ));
                }
            }
        }
        "NumberInputElement" => {
            let bound = |field: &'static str| -> Result<Option<&str>, ValidationError> {
                if v[field].is_null() {
                    return Ok(None);
                }
                let text = v[field].as_str().ok_or_else(|| {
                    fail(C::TypeMismatch, &at(field), "expected a numeric string")
                })?;
                if !crate::decimal_bound::valid(text) {
                    return Err(fail(
                        C::TypeMismatch,
                        &at(field),
                        "expected a decimal string",
                    ));
                }
                Ok(Some(text))
            };
            if let (Some(_), Some(_)) = (bound("min_value")?, bound("max_value")?) {
                if crate::decimal_bound::compare(
                    v["min_value"].as_str().unwrap(),
                    v["max_value"].as_str().unwrap(),
                )
                .is_gt()
                {
                    return Err(fail(C::OutOfRange, path, "minimum exceeds maximum"));
                }
            }
        }
        "AxisConfig" => {
            let categories = array(&v["categories"]);
            for (i, cat) in categories.iter().enumerate() {
                wire_length(
                    cat,
                    "data_visualization.category_label.max_length",
                    &format!("{path}.categories[{i}]"),
                )?;
                if categories[..i].contains(cat) {
                    return Err(fail(
                        C::InvalidUsage,
                        &at("categories"),
                        "duplicate category",
                    ));
                }
            }
        }
        "ChartSegment" => {
            if v["value"].as_f64().is_some_and(|n| {
                n <= limit("data_visualization.segment.value.exclusive_min") as f64
            }) {
                return Err(fail(
                    C::OutOfRange,
                    &at("value"),
                    "expected a positive segment value",
                ));
            }
        }
        "LineChart" | "BarChart" | "AreaChart" => chart(v, path)?,
        "PlanBlock" => {
            let tasks = array(&v["tasks"]);
            for (i, task) in tasks.iter().enumerate() {
                if tasks[..i].iter().any(|t| t["task_id"] == task["task_id"]) {
                    return Err(fail(C::InvalidUsage, &at("tasks"), "duplicate task ID"));
                }
            }
        }
        _ => {}
    }
    Ok(())
}
pub(crate) fn attachment(value: &Attachment, path: &str) -> Result<(), ValidationError> {
    if let Some(color) = value.color() {
        let hex = color
            .strip_prefix('#')
            .is_some_and(|s| s.len() == 6 && s.bytes().all(|c| c.is_ascii_hexdigit()));
        if !hex && !["good", "warning", "danger"].contains(&color) {
            return Err(fail(
                C::TypeMismatch,
                &format!("{path}.color"),
                "expected a semantic color or six-digit hex color",
            ));
        }
    }
    surface(value.blocks(), "message", &format!("{path}.blocks"))
}

fn charts(block: &Block) -> usize {
    match block {
        Block::DataVisualization(_) => 1,
        Block::Container(container) => container.child_blocks().iter().map(charts).sum(),
        Block::Layout(layout) => layout
            .rows()
            .iter()
            .flat_map(|r| r.items())
            .map(|i| match i.block() {
                LayoutChild::DataVisualizationBlock(_) => 1,
                LayoutChild::ContainerBlock(c) => c.child_blocks().iter().map(charts).sum(),
                _ => 0,
            })
            .sum(),
        _ => 0,
    }
}

pub(crate) fn message(
    blocks: &[Block],
    attachments: &[Attachment],
    path: &str,
) -> Result<(), ValidationError> {
    surface(blocks, "message", &format!("{path}.blocks"))?;
    if blocks
        .iter()
        .chain(attachments.iter().flat_map(Attachment::blocks))
        .map(charts)
        .sum::<usize>()
        > limit("message.data_visualizations.max_items") as usize
    {
        return Err(fail(
            C::LengthExceeded,
            path,
            "a message may contain at most two data visualization blocks",
        ));
    }
    let (markdown, data_table, plain_table) = blocks
        .iter()
        .chain(attachments.iter().flat_map(Attachment::blocks))
        .map(totals)
        .fold((0, 0, 0), |(a, b, c), (d, e, f)| (a + d, b + e, c + f));
    if markdown > limit("markdown.total_text.max_length") as usize {
        return Err(fail(
            C::LengthExceeded,
            path,
            "message markdown total exceeded",
        ));
    }
    if plain_table > limit("table.total_content.max_length") as usize {
        return Err(fail(
            C::LengthExceeded,
            path,
            "message plain table total exceeded",
        ));
    }
    if data_table > limit("data_table.total_content.max_length") as usize {
        return Err(fail(
            C::LengthExceeded,
            path,
            "message table total exceeded",
        ));
    }
    Ok(())
}

pub(crate) fn view(
    blocks: &[Block],
    name: &str,
    has_submit: bool,
    path: &str,
) -> Result<(), ValidationError> {
    surface(blocks, name, &format!("{path}.blocks"))?;
    if name == "home"
        && blocks.iter().map(charts).sum::<usize>()
            > limit("home.data_visualizations.max_items") as usize
    {
        return Err(fail(
            C::LengthExceeded,
            path,
            "a Home tab may contain at most six data visualization blocks",
        ));
    }
    let markdown: usize = blocks.iter().map(|block| totals(block).0).sum();
    if markdown > limit("markdown.total_text.max_length") as usize {
        return Err(fail(
            C::LengthExceeded,
            path,
            "view markdown total exceeded",
        ));
    }
    if name == "modal" && !has_submit && blocks.iter().any(contains_input) {
        return Err(fail(
            C::MissingRequired,
            &format!("{path}.submit"),
            "modal inputs require a submit label",
        ));
    }
    Ok(())
}

fn surface(blocks: &[Block], name: &str, path: &str) -> Result<(), ValidationError> {
    let allowed = match name {
        "modal" => MODAL_BLOCKS,
        "home" => HOME_BLOCKS,
        _ => MESSAGE_BLOCKS,
    };
    for (i, block) in blocks.iter().enumerate() {
        let path = format!("{path}[{i}]");
        if !allowed.contains(&block.wire_type()) {
            return Err(fail(
                C::TypeMismatch,
                &format!("{path}.type"),
                "unsupported block on this surface",
            ));
        }
        standalone_task(block, &path)?;
        match block {
            Block::Container(c) => surface(c.child_blocks(), name, &path)?,
            Block::Layout(l) => layout_surface(l, name, &path, allowed)?,
            _ => {}
        }
    }
    Ok(())
}

fn standalone_task(block: &Block, path: &str) -> Result<(), ValidationError> {
    match block {
        Block::TaskCard(task) if task.status() == TaskStatus::Pending => {
            return Err(fail(
                C::TypeMismatch,
                &format!("{path}.status"),
                "pending tasks are plan-only",
            ));
        }
        Block::Container(container) => {
            for (i, child) in container.child_blocks().iter().enumerate() {
                standalone_task(child, &format!("{path}.child_blocks[{i}]"))?;
            }
        }
        // Plan entries may be pending. Other block types cannot contain task cards.
        _ => {}
    }
    Ok(())
}

fn totals(block: &Block) -> (usize, usize, usize) {
    match block {
        Block::Markdown(value) => (value.text().chars().count(), 0, 0),
        Block::DataTable(value) => (0, table_characters(value.rows()), 0),
        Block::Table(value) => (0, 0, plain_table_characters(value.rows())),
        Block::Layout(layout) => layout
            .rows()
            .iter()
            .flat_map(|r| r.items())
            .map(|i| match i.block() {
                LayoutChild::DataTableBlock(t) => (0, table_characters(t.rows()), 0),
                LayoutChild::TableBlock(t) => (0, 0, plain_table_characters(t.rows())),
                LayoutChild::ContainerBlock(c) => c
                    .child_blocks()
                    .iter()
                    .map(totals)
                    .fold((0, 0, 0), |(a, b, c), (d, e, f)| (a + d, b + e, c + f)),
                _ => (0, 0, 0),
            })
            .chain(
                layout
                    .fallback()
                    .unwrap_or_default()
                    .iter()
                    .map(|block| match block {
                        crate::LayoutFallback::TableBlock(table) => {
                            (0, 0, plain_table_characters(table.rows()))
                        }
                        _ => (0, 0, 0),
                    }),
            )
            .fold((0, 0, 0), |(a, b, c), (d, e, f)| (a + d, b + e, c + f)),
        Block::Container(value) => value
            .child_blocks()
            .iter()
            .map(totals)
            .fold((0, 0, 0), |(a, b, c), (d, e, f)| (a + d, b + e, c + f)),
        _ => (0, 0, 0),
    }
}

fn table_characters(rows: &[Vec<DataTableCell>]) -> usize {
    rows.iter()
        .flatten()
        .map(|cell| match cell {
            DataTableCell::RawText(v) => v.text().chars().count(),
            DataTableCell::RawNumber(v) => v.text().chars().count(),
            DataTableCell::RichText(v) => v
                .elements()
                .iter()
                .map(|element| match element {
                    RichTextBlockElement::Section(v) => inline_characters(v.elements()),
                    RichTextBlockElement::Quote(v) => inline_characters(v.elements()),
                    RichTextBlockElement::CodeBlock(v) => inline_characters(v.elements()),
                    RichTextBlockElement::List(v) => v
                        .elements()
                        .iter()
                        .map(|v| inline_characters(v.elements()))
                        .sum(),
                })
                .sum(),
        })
        .sum()
}

fn plain_table_characters(rows: &[Vec<crate::TableCell>]) -> usize {
    rows.iter()
        .flatten()
        .map(|cell| match cell {
            crate::TableCell::RawText(v) => v.text().chars().count(),
            crate::TableCell::RawNumber(v) => v.text().chars().count(),
            crate::TableCell::RichText(v) => v
                .elements()
                .iter()
                .map(|element| match element {
                    RichTextBlockElement::Section(v) => inline_characters(v.elements()),
                    RichTextBlockElement::Quote(v) => inline_characters(v.elements()),
                    RichTextBlockElement::CodeBlock(v) => inline_characters(v.elements()),
                    RichTextBlockElement::List(v) => v
                        .elements()
                        .iter()
                        .map(|v| inline_characters(v.elements()))
                        .sum(),
                })
                .sum(),
        })
        .sum()
}

fn inline_characters(elements: &[RichTextSectionElement]) -> usize {
    elements
        .iter()
        .map(|element| match element {
            RichTextSectionElement::Text(v) => v.text().chars().count(),
            RichTextSectionElement::Link(v) => v.text().unwrap_or_default().chars().count(),
            RichTextSectionElement::Citation(v) => v.text().chars().count(),
            RichTextSectionElement::File(v) => v.text().unwrap_or_default().chars().count(),
            _ => 0,
        })
        .sum()
}

pub(crate) fn data_table(value: &DataTableBlock, path: &str) -> Result<(), ValidationError> {
    let rows = value.rows();
    for (i, cells) in rows.iter().enumerate() {
        let p = format!("{path}.rows[{i}]");
        if cells.is_empty() || cells.len() > limit("data_table.columns.max_items") as usize {
            return Err(fail(C::LengthExceeded, &p, "invalid column count"));
        }
        if cells.len() != rows[0].len() {
            return Err(fail(
                C::InvalidUsage,
                &p,
                "data table rows must be rectangular",
            ));
        }
        for (j, cell) in cells.iter().enumerate() {
            let p = format!("{p}[{j}]");
            match cell {
                DataTableCell::RichText(_) if i == 0 => {
                    return Err(fail(C::TypeMismatch, &p, "header cells must be raw"));
                }
                DataTableCell::RawText(v) if v.text().is_empty() => {
                    return Err(fail(
                        C::LengthExceeded,
                        &format!("{p}.text"),
                        "empty data table cell",
                    ));
                }
                DataTableCell::RawNumber(v) if v.text().is_empty() => {
                    return Err(fail(
                        C::LengthExceeded,
                        &format!("{p}.text"),
                        "empty data table cell",
                    ));
                }
                _ => {}
            }
        }
    }
    if value.extensions().contains_key("column_settings") {
        return Err(fail(
            C::InvalidUsage,
            &format!("{path}.column_settings"),
            "unsupported data table field",
        ));
    }
    if table_characters(rows) > limit("data_table.content.max_length") as usize {
        return Err(fail(
            C::LengthExceeded,
            &format!("{path}.rows"),
            "table text total exceeded",
        ));
    }
    Ok(())
}

pub(crate) fn plain_table(value: &crate::TableBlock, path: &str) -> Result<(), ValidationError> {
    if plain_table_characters(value.rows()) > limit("table.content.max_length") as usize {
        return Err(fail(
            C::LengthExceeded,
            &format!("{path}.rows"),
            "table text total exceeded",
        ));
    }
    for (i, row) in value.rows().iter().enumerate() {
        if row.len() > limit("table.columns.max_items") as usize {
            return Err(fail(
                C::LengthExceeded,
                &format!("{path}.rows[{i}]"),
                "invalid column count",
            ));
        }
    }
    Ok(())
}
fn chart(v: &Value, path: &str) -> Result<(), ValidationError> {
    let axis = array(&v["axis_config"]["categories"]);
    let series = array(&v["series"]);
    for (i, series_item) in series.iter().enumerate() {
        let points = array(&series_item["data"]);
        if points.len() != axis.len()
            || axis
                .iter()
                .any(|label| points.iter().filter(|p| &p["label"] == label).count() != 1)
        {
            return Err(fail(
                C::InvalidUsage,
                &format!("{path}.series[{i}].data"),
                "points must cover each category exactly once",
            ));
        }
        if series[..i].iter().any(|s| s["name"] == series_item["name"]) {
            return Err(fail(
                C::InvalidUsage,
                &format!("{path}.series"),
                "duplicate series name",
            ));
        }
    }
    Ok(())
}

fn layout_weight(item: &Value) -> usize {
    match item["width"].as_str() {
        Some("narrow") => 1,
        Some("wide") => 3,
        _ => 2,
    }
}
fn layout_keys(value: &Value, keys: &[&str], path: &str) -> Result<(), ValidationError> {
    if value
        .as_object()
        .is_some_and(|m| m.keys().any(|k| !keys.contains(&k.as_str())))
    {
        return Err(fail(C::TypeMismatch, path, "unsupported layout property"));
    }
    Ok(())
}
fn composite_depth(
    value: &Value,
    path: &str,
    depth: usize,
    seen: bool,
) -> Result<(), ValidationError> {
    let kind = value["type"].as_str().unwrap_or_default();
    let seen = seen || kind == "layout";
    let depth = depth + usize::from(matches!(kind, "layout" | "container"));
    if seen && depth > 2 {
        return Err(fail(
            C::InvalidUsage,
            path,
            "layout/container nesting exceeds two composite levels",
        ));
    }
    match kind {
        "container" => {
            for b in array(&value["child_blocks"]) {
                composite_depth(b, path, depth, seen)?;
            }
        }
        "layout" => {
            for r in array(&value["rows"]) {
                for i in array(&r["items"]) {
                    composite_depth(&i["block"], path, depth, seen)?;
                }
            }
        }
        _ => {}
    }
    Ok(())
}
fn layout_surface(
    layout: &LayoutBlock,
    name: &str,
    path: &str,
    allowed: &[&str],
) -> Result<(), ValidationError> {
    for (r, row) in layout.rows().iter().enumerate() {
        for (i, item) in row.items().iter().enumerate() {
            let p = format!("{path}.rows[{r}].items[{i}].block");
            if !allowed.contains(&item.block().wire_type()) {
                return Err(fail(
                    C::TypeMismatch,
                    &p,
                    "unsupported block on this surface",
                ));
            }
            if let LayoutChild::ContainerBlock(c) = item.block() {
                surface(c.child_blocks(), name, &p)?;
            }
        }
    }
    for (i, b) in layout.fallback().unwrap_or_default().iter().enumerate() {
        if !allowed.contains(&b.wire_type()) {
            return Err(fail(
                C::TypeMismatch,
                &format!("{path}.fallback[{i}]"),
                "unsupported fallback on this surface",
            ));
        }
    }
    Ok(())
}
fn contains_input(block: &Block) -> bool {
    match block {
        Block::Input(_) => true,
        Block::Container(c) => c.child_blocks().iter().any(contains_input),
        Block::Layout(l) => l
            .rows()
            .iter()
            .flat_map(|r| r.items())
            .any(|i| match i.block() {
                LayoutChild::InputBlock(_) => true,
                LayoutChild::ContainerBlock(c) => c.child_blocks().iter().any(contains_input),
                _ => false,
            }),
        _ => false,
    }
}

fn auth_provider_url(url: &str, localhost: bool) -> bool {
    if url.chars().any(|c| c <= '\u{20}' || c == '\u{7f}') {
        return false;
    }
    let secure = url.starts_with("https://");
    let Some(rest) = url
        .strip_prefix("https://")
        .or_else(|| url.strip_prefix("http://"))
    else {
        return false;
    };
    let authority = rest.split(['/', '?', '#']).next().unwrap_or("");
    if authority.is_empty() || authority.contains('@') {
        return false;
    }
    if secure {
        return true;
    }
    let (host, port) = authority
        .split_once(':')
        .map_or((authority, None), |(h, p)| (h, Some(p)));
    localhost
        && matches!(host, "localhost" | "127.0.0.1")
        && port.is_none_or(|p| !p.is_empty() && p.bytes().all(|c| c.is_ascii_digit()))
}
