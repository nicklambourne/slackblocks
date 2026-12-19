use serde_json::json;
use slackblocks::ButtonElement;

#[test]
fn reason_shortcut_is_native_only() {
    let button = ButtonElement::builder()
        .text("Approve")
        .disabled(true)
        .disabled_reason("Pending")
        .build()
        .unwrap();
    assert_eq!(button.disabled(), Some(true));
    assert_eq!(button.disabled_reason().unwrap().text(), "Pending");
    let mut wire = serde_json::to_value(&button).unwrap();
    assert_eq!(ButtonElement::try_from(wire.clone()).unwrap(), button);
    for invalid in [json!("Pending"), json!({"type":"mrkdwn","text":"Pending"})] {
        wire["disabled_reason"] = invalid;
        assert!(ButtonElement::try_from(wire.clone()).is_err());
    }
    let enabled = ButtonElement::builder()
        .text("Approve")
        .disabled(true)
        .disabled_reason("Pending")
        .clear_disabled_reason()
        .disabled(false)
        .build()
        .unwrap();
    assert_eq!(enabled.disabled(), Some(false));
    assert_eq!(enabled.disabled_reason(), None);
}

#[test]
fn every_supported_control_preserves_state_through_edits_and_decoding() {
    use slackblocks::{
        FeedbackButton, IconButtonIcon, PlainText, SelectOption, Text, Trigger, Workflow,
    };

    // Start each case from the same minimal, valid native control. Reading the
    // typed values catches missing getters even if extension fields round-trip.
    macro_rules! check {
        ($element:ident $(.$field:ident($value:expr))*) => {{
            let make = || slackblocks::$element::builder()$(.$field($value))*;
            let original = make().build().unwrap();
            assert_eq!(original.disabled(), None);
            assert_eq!(original.disabled_reason(), None);
            let enabled = make().disabled(false).build().unwrap();
            assert_eq!(enabled.disabled(), Some(false));
            assert_eq!(serde_json::to_value(&enabled).unwrap()["disabled"], false);
            let locked = make().disabled(true).build().unwrap();
            assert_eq!(locked.disabled(), Some(true));
            assert_eq!(locked.disabled_reason(), None);
            let explained = make().disabled_reason("Pending").disabled(true).build().unwrap();
            let wire = serde_json::to_value(&explained).unwrap();
            assert_eq!(wire["disabled_reason"]["text"], "Pending");
            let decoded = slackblocks::$element::try_from(wire).unwrap();
            assert_eq!(decoded.disabled(), Some(true));
            assert_eq!(decoded.disabled_reason().unwrap().text(), "Pending");
            assert_eq!(decoded, explained);
            let cleared = decoded.into_builder()
                .clear_disabled_reason().clear_disabled().build().unwrap();
            assert_eq!(cleared, original);
            assert!(make().disabled_reason("Pending").disabled(false).build().is_err());
            assert!(make().disabled_reason("Pending").build().is_err());
            let mut invalid = serde_json::to_value(&explained).unwrap();
            invalid["disabled"] = json!(false);
            assert!(slackblocks::$element::try_from(invalid).is_err());
        }};
    }

    let options = || {
        ["A", "B"]
            .into_iter()
            .map(|value| {
                SelectOption::builder()
                    .text(Text::from(
                        PlainText::builder().text(value).build().unwrap(),
                    ))
                    .value(value)
                    .build()
                    .unwrap()
            })
            .collect::<Vec<_>>()
    };
    let choice = |label: &str| {
        FeedbackButton::builder()
            .text(label)
            .value(label)
            .build()
            .unwrap()
    };
    let workflow = Workflow::builder()
        .trigger(
            Trigger::builder()
                .url("https://slack.com/shortcuts/Ft012KXZK1MZ/8831723c452aac3e87c6d3219bebd44c")
                .build()
                .unwrap(),
        )
        .build()
        .unwrap();

    check!(ButtonElement.text("Approve"));
    check!(ChannelMultiSelectElement);
    check!(ChannelSelectElement);
    check!(CheckboxesElement.options(options()));
    check!(ConversationMultiSelectElement);
    check!(ConversationSelectElement);
    check!(DatePickerElement);
    check!(DateTimePickerElement);
    check!(EmailInputElement);
    check!(ExternalMultiSelectElement);
    check!(ExternalSelectElement);
    check!(
        FeedbackButtonsElement
            .positive_button(choice("Good"))
            .negative_button(choice("Bad"))
    );
    check!(FileInputElement);
    check!(IconButtonElement.text("Delete").icon(IconButtonIcon::Trash));
    check!(NumberInputElement.is_decimal_allowed(false));
    check!(OverflowElement.options(options()));
    check!(PlainTextInputElement);
    check!(RadioButtonsElement.options(options()));
    check!(RichTextInputElement.action_id("edit"));
    check!(StaticMultiSelectElement.options(options()));
    check!(StaticSelectElement.options(options()));
    check!(TimePickerElement);
    check!(UrlInputElement);
    check!(UserMultiSelectElement);
    check!(UserSelectElement);
    check!(
        WorkflowButtonElement
            .text("Run")
            .action_id("start")
            .workflow(workflow.clone())
    );
}
