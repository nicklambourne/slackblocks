import json

import pytest

from slackblocks import RichTextEmoji, RichTextLink
from slackblocks.errors import TypeMismatchError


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
