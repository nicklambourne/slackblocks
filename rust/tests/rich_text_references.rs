use serde_json::json;
use slackblocks::{
    FileBlock, RichTextCanvasMessageUnfurl, RichTextColor, RichTextFile, RichTextSection,
    RichTextStyle,
};
#[test]
fn tables_count_displayed_file_text_only() {
    let table = |count| {
        let file = json!({"type":"file","file_id":"F12345678","text":"😀".repeat(count),"url":"https://example.com"});
        let cell =
            json!({"type":"rich_text","elements":[{"type":"rich_text_section","elements":[file]}]});
        serde_json::from_value::<slackblocks::TableBlock>(json!({"type":"table","rows":[[cell]]}))
    };
    assert!(table(10_000).is_ok());
    assert!(table(10_001).is_err());
}

#[test]
fn file_roles_and_unsupported_styles() {
    assert_eq!(
        serde_json::to_value(FileBlock::builder().external_id("legacy").build().unwrap()).unwrap()
            ["external_id"],
        "legacy"
    );
    assert!(RichTextSection::try_from(json!({"type":"rich_text_section","elements":[{"type":"file","external_id":"legacy","source":"remote"}]})).is_err());
    assert!(FileBlock::try_from(json!({"type":"file","file_id":"F12345678"})).is_err());
    assert!(
        RichTextColor::builder()
            .value("#abc")
            .style(RichTextStyle::new().code(false))
            .build()
            .is_err()
    );
    assert!(
        RichTextFile::builder()
            .file_id("F12345678")
            .style(RichTextStyle::new().code(false))
            .build()
            .is_err()
    );
    assert!(
        RichTextCanvasMessageUnfurl::builder()
            .root_message_ts("1.000000000000000001")
            .root_message_channel("C12345678")
            .style(RichTextStyle::new().code(false))
            .build()
            .is_err()
    );
}
