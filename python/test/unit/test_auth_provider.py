import json

import pytest

from slackblocks import (
    AuthProviderBlock,
    Block,
    DividerBlock,
    MarkdownBlock,
    MissingRequiredError,
    TypeMismatchError,
)


def test_auth_provider_round_trip_preserves_false_and_fallback():
    value = AuthProviderBlock(
        "github", "GitHub", False, fallback=[DividerBlock(block_id="fallback")], block_id="provider"
    )
    wire = json.loads(str(value))
    assert wire["is_connected"] is False
    assert "connected_identity" not in wire
    assert json.loads(str(Block.from_dict(wire))) == wire


@pytest.mark.parametrize("state", [None, "false", 0, [], {}])
def test_connection_state_requires_boolean(state):
    with pytest.raises((MissingRequiredError, TypeMismatchError)):
        AuthProviderBlock("github", "GitHub", state)


@pytest.mark.parametrize("field", ["value", "name", "is_connected"])
def test_parser_requires_all_three_fields(field):
    wire = {
        "type": "auth_provider",
        "value": "github",
        "name": {"type": "plain_text", "text": "GitHub"},
        "is_connected": False,
    }
    del wire[field]
    with pytest.raises(MissingRequiredError):
        AuthProviderBlock.from_dict(wire)


def test_auth_fallback_rejects_unsupported_block_types():
    with pytest.raises(TypeMismatchError):
        AuthProviderBlock("github", "GitHub", False, fallback=[MarkdownBlock("No")])
