import pytest

from slackblocks import RichTextChannel, TypeMismatchError


def test_existing_positional_style_arguments_are_unchanged():
    channel = RichTextChannel("C0261C65XNY", True, False, False, False, False, False)
    assert "tab_id" not in channel._resolve()
    assert channel._resolve()["style"]["bold"] is True
    assert RichTextChannel("C0261C65XNY", tab_id="code")._resolve()["tab_id"] == "code"


@pytest.mark.parametrize("value", [False, 7, [], {}])
def test_tab_id_is_a_string(value):
    with pytest.raises(TypeMismatchError):
        RichTextChannel("C0261C65XNY", tab_id=value)
