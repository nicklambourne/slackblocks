import json

import pytest

from slackblocks import RichText, RichTextCodeBlock, RichTextEmoji, RichTextLink
from slackblocks.errors import TypeMismatchError


def test_preformatted_rejects_styled_emoji_even_after_mutation():
    emoji = RichTextEmoji("wave")
    block = RichTextCodeBlock(emoji)
    assert json.loads(str(block))["elements"] == [{"type": "emoji", "name": "wave"}]
    emoji.underline = False
    with pytest.raises(TypeMismatchError):
        RichTextCodeBlock(emoji)
    with pytest.raises(TypeMismatchError):
        str(block)
    emoji.underline = "false"  # type: ignore[assignment]
    with pytest.raises(TypeMismatchError):
        str(emoji)


def test_emoji_styles_preserve_old_positions_and_explicit_false():
    assert json.loads(str(RichTextEmoji("wave", 2))) == {
        "type": "emoji",
        "name": "wave",
        "skin_tone": 2,
    }
    emoji = RichTextEmoji("wave", 2, bold=False, underline=True, unlink=False)
    assert json.loads(str(emoji))["style"] == {"bold": False, "underline": True, "unlink": False}
    assert emoji.underline is True
    assert json.loads(str(RichTextLink("https://example.com", code=False)))["style"] == {
        "code": False
    }


@pytest.mark.parametrize(
    "flag", ["bold", "italic", "strike", "highlight", "client_highlight", "underline", "unlink"]
)
@pytest.mark.parametrize("bad", ["false", 0, [], {}])
def test_emoji_flags_require_booleans(flag, bad):
    with pytest.raises(TypeMismatchError):
        RichTextEmoji("wave", **{flag: bad})


@pytest.mark.parametrize("element", [RichText, RichTextLink])
@pytest.mark.parametrize(
    "flag",
    ["bold", "italic", "strike", "code", "highlight", "client_highlight", "underline", "unlink"],
)
def test_text_and_link_styles_validate_at_construction_and_rendering(element, flag):
    with pytest.raises(TypeMismatchError):
        element("https://example.com", **{flag: 1})
    item = element("https://example.com", **{flag: False})
    assert json.loads(str(item))["style"] == {flag: False}
    setattr(item, flag, "false")
    with pytest.raises(TypeMismatchError):
        str(item)
