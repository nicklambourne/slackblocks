import json

import pytest

from slackblocks import ColumnSettings, LengthError, RawText, TableBlock


def test_sparse_columns_use_default_objects_without_mutating_inputs() -> None:
    right = ColumnSettings(align="right", is_wrapped=False)
    settings = [None, right, None, ColumnSettings(), None]
    table = TableBlock(rows=[[RawText("A")]], column_settings=settings)
    assert json.loads(repr(table))["column_settings"] == [
        {},
        {"align": "right", "is_wrapped": False},
        {},
        {},
        {},
    ]
    assert table.column_settings == settings
    assert settings[0] is None and settings[2] is None and settings[4] is None
    table.column_settings.append(None)
    assert json.loads(repr(table))["column_settings"][-1] == {}


def test_default_slots_keep_the_twenty_entry_limit_and_omission() -> None:
    rows = [[RawText("A")]]
    assert (
        json.loads(repr(TableBlock(rows=rows, column_settings=[None] * 20)))["column_settings"]
        == [{}] * 20
    )
    with pytest.raises(LengthError):
        TableBlock(rows=rows, column_settings=[None] * 21)
    assert "column_settings" not in json.loads(repr(TableBlock(rows=rows)))
