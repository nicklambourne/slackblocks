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

#[test]
fn unknown_detail_source_reports_the_wire_field() {
    let error = RichTextCitation::try_from(json!({
        "type":"citation","url":"https://example.com","text":"Guide",
        "details":{"citation_type":"unknown"}
    }))
    .unwrap_err();
    assert_eq!(error.path(), "RichTextCitation.details.citation_type");
}

#[test]
fn source_edits_preserve_discriminators_and_extensions() -> Result<(), ValidationError> {
    macro_rules! source {
        ($ty:ident, $tag:literal, $($key:ident : $value:literal),+) => {{
            let wire = json!({"citation_type":$tag, $(stringify!($key):$value,)+ "future":true});
            let original: $ty = serde_json::from_value(wire.clone()).unwrap();
            $(assert_eq!(original.$key(), $value);)+
            assert_eq!(original.extensions()["future"], true);
            let edited = original.into_builder().extension("revision", 2).build()?;
            let mut expected = wire;
            expected["revision"] = json!(2);
            assert_eq!(json!(edited), expected);
            let details: CitationDetails = serde_json::from_value(expected).unwrap();
            assert_eq!(details, CitationDetails::from(edited.clone()));
            assert!($ty::builder().build().is_err());
            assert!(edited.clone().into_builder().extension("citation_type", "web").build().is_err());
            edited
        }};
    }
    let file = source!(FileCitationDetails, "file", file_id:"F123");
    let file = file.into_builder().descriptor("Brief").build()?;
    assert_eq!(file.descriptor(), Some("Brief"));
    let file = file.into_builder().clear_descriptor().build()?;
    assert_eq!(file.descriptor(), None);
    assert!(json!(file).get("descriptor").is_none());
    let web = source!(WebCitationDetails, "web", display_name:"Docs");
    let web = web
        .into_builder()
        .title("Title")
        .snippet("Snippet")
        .build()?;
    assert_eq!(web.title(), Some("Title"));
    assert_eq!(web.snippet(), Some("Snippet"));
    let web = web.into_builder().clear_title().clear_snippet().build()?;
    assert_eq!(web.title(), None);
    assert_eq!(web.snippet(), None);
    assert!(json!(web).get("snippet").is_none());
    assert!(json!(web).get("title").is_none());
    source!(MessageCitationDetails, "message", channel:"C123", message_ts:"1720000000.010000");
    source!(ExternalCitationDetails, "external", app_name:"App", app_icon_url:"https://example.com/app.png");
    source!(MemoryCitationDetails, "memory", memory_id:"M123");
    Ok(())
}

#[test]
fn editing_a_citation_preserves_false_and_zero_until_cleared() -> Result<(), ValidationError> {
    let details = MemoryCitationDetails::builder().memory_id("M123").build()?;
    let initial = RichTextCitation::builder()
        .url("https://example.com")
        .text("Original")
        .details(details.clone())
        .index(0)
        .from_llm(false)
        .is_slack_url(false)
        .extension("future", true)
        .build()?;
    let parsed: RichTextCitation = serde_json::from_value(json!(initial)).unwrap();
    let edited = parsed.into_builder().text("Updated").build()?;
    assert_eq!(edited.url(), initial.url());
    assert_eq!(edited.text(), "Updated");
    assert_eq!(edited.details(), &CitationDetails::from(details));
    assert_eq!(edited.index(), Some(&JsonNumber::from(0)));
    assert_eq!(edited.from_llm(), Some(false));
    assert_eq!(edited.is_slack_url(), Some(false));
    assert_eq!(edited.extensions()["future"], true);
    let cleared = edited
        .into_builder()
        .clear_index()
        .clear_from_llm()
        .clear_is_slack_url()
        .build()?;
    assert_eq!(
        json!(cleared),
        json!({
            "type":"citation","url":"https://example.com","text":"Updated",
            "details":{"citation_type":"memory","memory_id":"M123"},"future":true
        })
    );
    Ok(())
}
