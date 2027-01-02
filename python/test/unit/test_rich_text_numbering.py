import json

import pytest

from slackblocks import RichText, RichTextCodeBlock, RichTextList, RichTextQuote, RichTextSection
from slackblocks.errors import RangeError, TypeMismatchError


@pytest.mark.parametrize(
    "kind, field, args",
    [
        (RichTextList, "indent", ("ordered", RichTextSection(RichText("item")))),
        (RichTextList, "offset", ("ordered", RichTextSection(RichText("item")))),
        (RichTextList, "border", ("ordered", RichTextSection(RichText("item")))),
        (RichTextQuote, "border", (RichText("item"),)),
        (RichTextCodeBlock, "border", (RichText("item"),)),
    ],
)
def test_rich_text_integers(kind, field, args):
    for value in (0, 1):
        item = kind(*args, **{field: value})
        assert json.loads(str(item))[field] == value
    for bad in (0.5, True, "1"):
        with pytest.raises(TypeMismatchError):
            kind(*args, **{field: bad})
        setattr(item, field, bad)
        with pytest.raises(TypeMismatchError):
            str(item)
    setattr(item, field, -1)
    with pytest.raises(RangeError):
        str(item)


def test_list_style_validation_survives_mutation():
    section = RichTextSection(RichText("item"))
    with pytest.raises(TypeMismatchError):
        RichTextList(True, section)  # type: ignore[arg-type]
    items = RichTextList("bullet", section)
    items.style = "numbered"
    with pytest.raises(TypeMismatchError):
        str(items)
