import json
from typing import Any

import pytest

from slackblocks import Option, PlainText, StaticSelectMenu
from slackblocks.errors import TypeMismatchError


@pytest.mark.parametrize("search", [None, True, False])
@pytest.mark.parametrize(
    "disabled,why", [(None, None), (False, None), (True, None), (True, "Hold")]
)
def test_search(search: bool | None, disabled: bool | None, why: str | None) -> None:
    choice = Option(PlainText("A"), "a")
    menu = StaticSelectMenu(
        options=[choice],
        initial_option=choice,
        disabled=disabled,
        disabled_reason=why,
        show_search_input=search,
    )
    wire = json.loads(str(menu))
    assert ("show_search_input" in wire) == (search is not None)
    assert wire.get("show_search_input") is search
    assert wire.get("disabled") is disabled
    menu.show_search_input = None
    assert "show_search_input" not in json.loads(str(menu))
    invalid: Any = 1
    menu.show_search_input = invalid
    with pytest.raises(TypeMismatchError):
        str(menu)
