import json

import pytest

from slackblocks import RichTextDate
from slackblocks.errors import TypeMismatchError


@pytest.mark.parametrize("timestamp", [True, False, 1.5, "0", [], {}])
def test_timestamp_requires_integer_seconds(timestamp):
    with pytest.raises(TypeMismatchError):
        RichTextDate(timestamp, "{date_short}")


@pytest.mark.parametrize("field", ["format", "timezone", "url", "fallback"])
def test_date_string_fields_reject_other_types(field):
    args = {"timestamp": 0, "format": "{date_short}", field: 123}
    with pytest.raises(TypeMismatchError):
        RichTextDate(**args)


@pytest.mark.parametrize(
    "flag",
    ["bold", "italic", "strike", "code", "highlight", "client_highlight", "underline", "unlink"],
)
def test_style_flags_are_checked_again_on_serialization(flag):
    date = RichTextDate(-1, "unchanged {date_long}", **{flag: False})
    assert json.loads(str(date))["style"][flag] is False
    setattr(date, flag, "false")
    with pytest.raises(TypeMismatchError):
        str(date)
