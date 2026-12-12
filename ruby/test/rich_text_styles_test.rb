require_relative "test_helper"
class RichTextStylesTest < Minitest::Test
  def test_preformatted_rejects_styled_emoji_only
    plain = Slackblocks::RichTextEmoji.new(name: "wave")
    Slackblocks::RichTextCodeBlock.new(elements: [plain])
    styled = Slackblocks::RichTextEmoji.new(name: "wave", style: Slackblocks::RichTextStyle.new(underline: false))
    assert_raises(Slackblocks::ValidationError) { Slackblocks::RichTextCodeBlock.new(elements: [styled]) }
  end

  def test_native_style_and_false_flags
    style = Slackblocks::RichTextStyle.new(underline: true, unlink: false)
    emoji = Slackblocks::RichTextEmoji.new(name: "wave", skin_tone: 2, style: style)
    assert_equal style, emoji.style
    assert_equal({"underline" => true, "unlink" => false}, emoji.as_json["style"])
    assert_nil Slackblocks::RichTextEmoji.new(name: "wave").style
    assert_raises(Slackblocks::ValidationError) { Slackblocks::RichTextEmoji.new(name: "wave", style: Slackblocks::RichTextStyle.new(code: false)) }
  end
end
