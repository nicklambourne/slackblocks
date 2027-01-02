import json

import pytest

from slackblocks import (
    AuthProviderBlock,
    Block,
    DividerBlock,
    InvalidUsageError,
    LengthError,
    MarkdownBlock,
    MissingRequiredError,
    Option,
    OverflowMenu,
    Text,
    TextType,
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


@pytest.mark.parametrize(
    "field, value, error",
    [
        ("is_connected", None, MissingRequiredError),
        ("is_connected", "false", TypeMismatchError),
        ("value", "", LengthError),
        ("auth_url", "http://example.com/connect", InvalidUsageError),
        ("fallback", [], LengthError),
        ("fallback", [MarkdownBlock("No")], TypeMismatchError),
    ],
)
def test_mutations_are_revalidated_on_serialization(field, value, error):
    provider = AuthProviderBlock("github", "GitHub", False)
    setattr(provider, field, value)
    with pytest.raises(error):
        json.loads(str(provider))


def test_nested_mutations_and_valid_connection_updates():
    name = Text("GitHub", type_=TextType.PLAINTEXT)
    menu = OverflowMenu("provider-menu", [Option("Account", "account")])
    provider = AuthProviderBlock("github", name, False, accessory=menu)
    provider.name.text = "x" * 76
    with pytest.raises(LengthError):
        json.loads(str(provider))
    provider.name.text = "GitHub"
    menu.action_id = "auth_provider_disconnect"
    with pytest.raises(InvalidUsageError):
        json.loads(str(provider))
    menu.action_id = "provider-menu"
    provider.is_connected = True
    provider.connected_identity = Text("octocat", type_=TextType.PLAINTEXT)
    wire = json.loads(str(provider))
    assert wire["is_connected"] is True
    assert wire["connected_identity"]["text"] == "octocat"
    assert json.loads(str(AuthProviderBlock.from_dict(wire))) == wire


@pytest.mark.parametrize("kind", [None, [], {}, "unknown", "auth_provider", "rich_text"])
def test_parser_rejects_invalid_fallback_discriminators(kind):
    wire = json.loads(str(AuthProviderBlock("github", "GitHub", False)))
    wire["fallback"] = [{"type": kind}]
    with pytest.raises(TypeMismatchError):
        AuthProviderBlock.from_dict(wire)


@pytest.mark.parametrize(("flag", "reason"), [(False, None), (True, "Pending")])
def test_overflow_preserves_control_state(flag, reason):
    menu = OverflowMenu(
        "account", [Option("Switch", "switch")], disabled=flag, disabled_reason=reason
    )
    wire = json.loads(str(AuthProviderBlock("github", "GitHub", False, accessory=menu)))
    assert json.loads(str(AuthProviderBlock.from_dict(wire))) == wire
    wire["accessory"]["disabled_reason"] = "invalid"
    with pytest.raises(TypeMismatchError):
        AuthProviderBlock.from_dict(wire)
