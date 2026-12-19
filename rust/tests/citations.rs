use serde_json::json;
use slackblocks::*;

#[test]
fn details_are_tagged_and_cannot_be_retyped() -> Result<(), ValidationError> {
    let valid = json!({"type":"citation", "url":"https://example.com", "text":"Docs",
        "details":{"citation_type":"message", "channel":"C123", "message_ts":"1720000000.010000"}});
    let citation = RichTextCitation::try_from(valid.clone())?;
    assert_eq!(serde_json::to_value(citation).unwrap(), valid);
    for key in ["type", "citation_type"] {
        assert!(
            WebCitationDetails::builder()
                .display_name("Docs")
                .extension(key, json!("file"))
                .build()
                .is_err()
        );
    }
    for tag in [json!("web"), json!("unknown"), json!(null)] {
        let mut bad = valid.clone();
        bad["details"]["citation_type"] = tag;
        assert!(RichTextCitation::try_from(bad).is_err());
    }
    Ok(())
}
