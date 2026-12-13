use slackblocks::{RichTextDate, RichTextStyle};
#[test]
fn dates_preserve_integer_seconds_and_checked_style() {
    for timestamp in [0, -1, i64::MAX, i64::MIN] {
        let date = RichTextDate::builder()
            .timestamp(timestamp)
            .format("literal {date_short}")
            .timezone("Future/Zone")
            .style(RichTextStyle::new().code(false).underline(false))
            .build()
            .unwrap();
        let wire = serde_json::to_value(&date).unwrap();
        assert_eq!(wire["timestamp"].as_i64(), Some(timestamp));
        assert_eq!(RichTextDate::try_from(wire).unwrap(), date);
    }
    for timestamp in [
        serde_json::json!(true),
        serde_json::json!(1.5),
        serde_json::json!("0"),
    ] {
        assert!(
            RichTextDate::try_from(
                serde_json::json!({"type":"date","timestamp":timestamp,"format":"x"})
            )
            .is_err()
        );
    }
    assert!(
        RichTextDate::try_from(
            serde_json::json!({"type":"date","timestamp":0,"format":"x","style":{"unknown":false}})
        )
        .is_err()
    );
}
