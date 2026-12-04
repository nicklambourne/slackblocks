use slackblocks::*;
fn main() { AuthProviderBlock::builder().fallback(vec![RichTextBlock::builder().build().unwrap()]); }
