defmodule Slackblocks.RichTextStylesTest do
  use ExUnit.Case, async: true
  alias Slackblocks.RichText.{Emoji, Style}

  test "native emoji style preserves false and rejects unsupported flags" do
    style = Style.new!(underline: true, unlink: false)
    emoji = Emoji.new!(name: "wave", skin_tone: 2, style: style)
    assert emoji.style == style

    assert Jason.decode!(Jason.encode!(emoji))["style"] == %{
             "underline" => true,
             "unlink" => false
           }

    assert Emoji.new!(name: "wave").style == nil
    assert {:error, _} = Emoji.new(name: "wave", style: Style.new!(code: false))
  end
end
