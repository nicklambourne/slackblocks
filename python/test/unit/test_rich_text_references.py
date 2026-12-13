import json

import pytest

from slackblocks import (
    DataTableBlock,
    FileBlock,
    LengthError,
    RawText,
    RichTextBlock,
    RichTextCanvasMessageUnfurl,
    RichTextColor,
    RichTextFile,
    RichTextSection,
    TableBlock,
)
from slackblocks.errors import TypeMismatchError


def test_file_labels_count_toward_table_limits_but_file_metadata_does_not():
    def cell(count):
        file = RichTextFile("F12345678", text="😀" * count, url="https://example.com")
        return RichTextSection(file)

    TableBlock(rows=[[cell(10_000)]])
    with pytest.raises(LengthError):
        TableBlock(rows=[[cell(10_001)]])
    DataTableBlock(rows=[[RawText("H")], [RichTextBlock(cell(19_999))]], caption="Files")
    with pytest.raises(LengthError):
        DataTableBlock(rows=[[RawText("H")], [RichTextBlock(cell(20_000))]], caption="Files")


@pytest.mark.parametrize(
    ("factory", "args"),
    [
        (RichTextColor, {"value": "#abc"}),
        (RichTextFile, {"file_id": "F12345678"}),
        (
            RichTextCanvasMessageUnfurl,
            {"root_message_ts": "1.00000000000000000001", "root_message_channel": "C12345678"},
        ),
    ],
)
def test_native_references_reject_wrong_scalars_and_unsupported_style(factory, args):
    for field in args:
        with pytest.raises(TypeMismatchError):
            factory(**(args | {field: 123}))
    with pytest.raises(TypeError):
        factory(**args, code=False)
    with pytest.raises(TypeMismatchError):
        factory(**args, underline="false")
    value = factory(**args)
    field = next(iter(args))
    setattr(value, field, 123)
    with pytest.raises(TypeMismatchError):
        str(value)


def test_file_context_and_false_invocation():
    file = RichTextFile("F12345678", is_skill_invocation=False)
    assert json.loads(str(file))["is_skill_invocation"] is False
    with pytest.raises(TypeMismatchError):
        RichTextFile("F12345678", is_skill_invocation="false")
    assert json.loads(str(FileBlock("legacy")))["external_id"] == "legacy"
    with pytest.raises(TypeMismatchError):
        RichTextSection([FileBlock("legacy")])
