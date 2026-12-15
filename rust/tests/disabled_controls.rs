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
