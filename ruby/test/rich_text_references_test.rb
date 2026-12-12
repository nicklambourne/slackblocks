require_relative "test_helper"
class RichTextReferencesTest < Minitest::Test
  def test_legacy_file_and_unsupported_code
    assert_equal "legacy", Slackblocks::FileBlock.new(external_id: "legacy").external_id
    style = Slackblocks::RichTextStyle.new(code: false)
    [[Slackblocks::RichTextColor, {value: "#abc"}], [Slackblocks::RichTextFile, {file_id: "F12345678"}], [Slackblocks::RichTextCanvasMessageUnfurl, {root_message_ts: "1.000000000000000001", root_message_channel: "C12345678"}]].each do |klass, args|
      assert_raises(Slackblocks::ValidationError) { klass.new(**args, style: style) }
    end
    assert_raises(Slackblocks::ValidationError) { Slackblocks::RichTextSection.new(elements: [Slackblocks::FileBlock.new(external_id: "legacy")]) }
  end
end
