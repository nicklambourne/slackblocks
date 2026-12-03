require_relative "test_helper"

class SparseColumnsTest < Minitest::Test
  def test_sparse_settings_preserve_positions_and_native_readers
    right = Slackblocks::ColumnSettings.new(align: :right, is_wrapped: false)
    settings = [nil, right, nil, Slackblocks::ColumnSettings.new, nil]
    table = Slackblocks::TableBlock.new(rows: [[Slackblocks::RawText.new(text: "A")]], column_settings: settings)
    expected = [{}, {"align" => "right", "is_wrapped" => false}, {}, {}, {}]
    assert_equal expected, table.as_json["column_settings"]
    assert_equal settings, table.column_settings
    assert_nil settings[0]
    message = Slackblocks::MessagePayload.new(channel: "C1", blocks: [table], metadata: {"event_type" => "test", "event_payload" => {"type" => "table", "column_settings" => [nil]}})
    assert_equal expected, message.as_json["blocks"][0]["column_settings"]
    assert_equal [nil], message.as_json["metadata"]["event_payload"]["column_settings"]
  end
end
