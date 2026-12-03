defmodule Slackblocks.SparseColumnsTest do
  use ExUnit.Case, async: true
  alias Slackblocks.Blocks.Table
  alias Slackblocks.Objects.{ColumnSettings, RawText}

  test "native and decoded nil slots keep their positions as default objects" do
    settings = [
      nil,
      ColumnSettings.new!(align: :right, is_wrapped: false),
      nil,
      ColumnSettings.new!(),
      nil
    ]

    table = Table.new!(rows: [[RawText.new!(text: "A")]], column_settings: settings)
    expected = [%{}, %{"align" => "right", "is_wrapped" => false}, %{}, %{}, %{}]
    wire = Slackblocks.to_map!(table)
    assert wire["column_settings"] == expected
    assert table.column_settings == settings

    legacy =
      Map.put(wire, "column_settings", [
        nil,
        %{"align" => "right", "is_wrapped" => false},
        nil,
        %{},
        nil
      ])

    parsed = Slackblocks.decode!(Table, Jason.encode!(legacy))
    assert hd(parsed.column_settings) == nil
    assert Slackblocks.to_map!(parsed) == wire
    assert Slackblocks.to_map!(Slackblocks.decode!(Table, Jason.encode!(wire))) == wire
  end
end
