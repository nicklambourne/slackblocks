import json
from typing import Any

import pytest

from slackblocks import Option, OptionGroup, PlainText, StaticSelectMenu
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


@pytest.mark.parametrize("search", [None, True, False])
def test_grouped_search_selects_an_option_not_the_group(search: bool | None) -> None:
    choice = Option(PlainText("A"), "a")
    group = OptionGroup("First", [choice])
    menu = StaticSelectMenu(option_groups=[group], initial_option=choice, show_search_input=search)
    wire = json.loads(str(menu))
    assert wire["initial_option"] == wire["option_groups"][0]["options"][0]
    assert wire.get("show_search_input") is search
    invalid: Any = group
    with pytest.raises(TypeMismatchError, match="initial_option"):
        StaticSelectMenu(option_groups=[group], initial_option=invalid)
    menu.initial_option = invalid
    with pytest.raises(TypeMismatchError, match="initial_option"):
        str(menu)
