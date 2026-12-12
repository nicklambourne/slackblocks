use serde_json::json;
use slackblocks::{RichTextEmoji, RichTextStyle};
#[test]
fn typed_emoji_style_roundtrip_and_rejection() {
    let style = RichTextStyle::new().underline(true).unlink(false);
    assert_eq!(style.is_underline(), Some(true));
    let value = RichTextEmoji::builder()
        .name("wave")
        .skin_tone(2)
        .style(style)
        .build()
        .unwrap();
    let wire = serde_json::to_value(&value).unwrap();
    assert_eq!(wire["style"], json!({"underline":true,"unlink":false}));
    assert_eq!(RichTextEmoji::try_from(wire).unwrap(), value);
    assert!(
        RichTextEmoji::builder()
            .name("wave")
            .style(RichTextStyle::new().code(false))
            .build()
            .is_err()
    );
    assert!(RichTextStyle::try_from(json!({"unknown":false})).is_err());
}

#[test]
fn new_style_flag_does_not_expand_legacy_receivers() {
    assert!(
        slackblocks::RichTextLink::builder()
            .url("https://example.com")
            .style(RichTextStyle::new().underline(false))
            .build()
            .is_err()
    );
}
