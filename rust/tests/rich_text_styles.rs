use serde_json::json;
use slackblocks::{RichTextEmoji, RichTextStyle};
#[test]
fn preformatted_rejects_styled_emoji_only() {
    let mut wire =
        json!({"type":"rich_text_preformatted","elements":[{"type":"emoji","name":"wave"}]});
    assert!(serde_json::from_value::<slackblocks::RichTextCodeBlock>(wire.clone()).is_ok());
    wire["elements"][0]["style"] = json!({"underline":false});
    assert!(serde_json::from_value::<slackblocks::RichTextCodeBlock>(wire).is_err());
}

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
fn link_preserves_false_underline() {
    let link = slackblocks::RichTextLink::builder()
        .url("https://example.com")
        .style(RichTextStyle::new().underline(false))
        .build()
        .unwrap();
    assert_eq!(
        serde_json::to_value(link).unwrap()["style"],
        json!({"underline":false})
    );
}
