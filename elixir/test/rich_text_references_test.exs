defmodule Slackblocks.RichTextReferencesTest do
  use ExUnit.Case, async: true
  alias Slackblocks.Blocks.File, as: FileBlock
  alias Slackblocks.RichText.{CanvasMessageUnfurl, Color, File, Section, Style}

  test "file roles and unsupported false style flags" do
    assert FileBlock.new!(external_id: "legacy").external_id == "legacy"
    style = Style.new!(code: false)

    for {module, attrs} <- [
          {Color, [value: "#abc"]},
          {File, [file_id: "F12345678"]},
          {CanvasMessageUnfurl,
           [root_message_ts: "1.000000000000000001", root_message_channel: "C12345678"]}
        ] do
      assert {:error, _} = module.new(attrs ++ [style: style])
    end

    assert {:error, _} = Section.new(elements: [FileBlock.new!(external_id: "legacy")])

    assert {:error, _} =
             Slackblocks.from_map(Section, %{
               "type" => "rich_text_section",
               "elements" => [
                 %{"type" => "file", "external_id" => "legacy", "source" => "remote"}
               ]
             })
  end
end
