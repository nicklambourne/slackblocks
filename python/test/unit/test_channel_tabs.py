import json

import pytest

from slackblocks import LengthError, RichTextChannel, TypeMismatchError


def test_existing_positional_style_arguments_are_unchanged():
    channel = RichTextChannel("C0261C65XNY", True, False, False, False, False, False)
    assert "tab_id" not in channel._resolve()
    assert channel._resolve()["style"]["bold"] is True
    assert RichTextChannel("C0261C65XNY", tab_id="code")._resolve()["tab_id"] == "code"


@pytest.mark.parametrize("value", [False, 7, [], {}])
def test_tab_id_is_a_string(value):
    with pytest.raises(TypeMismatchError):
        RichTextChannel("C0261C65XNY", tab_id=value)


@pytest.mark.parametrize("value, error", [("", LengthError), (False, TypeMismatchError)])
def test_mutated_tab_id_is_checked_at_serialization(value, error):
    channel = RichTextChannel("C_TEST", tab_id="code")
    channel.tab_id = value
    with pytest.raises(error):
        json.loads(str(channel))
    channel.tab_id = "opaque-id"
    assert json.loads(str(channel))["tab_id"] == "opaque-id"
    channel.tab_id = None
    assert "tab_id" not in json.loads(str(channel))
