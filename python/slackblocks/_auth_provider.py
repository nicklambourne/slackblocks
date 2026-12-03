"""Authentication-provider field validation; Slack verifies deployment eligibility."""

from __future__ import annotations

import re
from typing import Literal, overload

from slackblocks import _limits as limits
from slackblocks.errors import InvalidUsageError, TypeMismatchError
from slackblocks.objects import Text, TextLike, TextType
from slackblocks.utils import validate_string, validate_type


@overload
def plain(
    value: TextLike | None, field: str, maximum: int, optional: Literal[False] = False
) -> Text: ...


@overload
def plain(
    value: TextLike | None, field: str, maximum: int, optional: Literal[True]
) -> Text | None: ...


def plain(value: TextLike | None, field: str, maximum: int, optional: bool = False) -> Text | None:
    if value is None and optional:
        return None
    if isinstance(value, Text) and value.text_type != TextType.PLAINTEXT:
        raise TypeMismatchError(f"{field} requires plain_text.")
    result = Text.to_text(value, force_plaintext=True, max_length=maximum)
    validate_string(result.text, field, min_length=1, max_length=maximum)
    return result


def url(value: str | None, field: str, localhost: bool) -> str | None:
    if value is None:
        return None
    value = validate_type(value, str, field)
    validate_string(
        value,
        field,
        min_length=limits.AUTH_PROVIDER_URL_MIN_LENGTH,
        max_length=limits.AUTH_PROVIDER_URL_MAX_LENGTH,
    )
    secure = value.startswith("https://")
    remainder = value[8:] if secure else value[7:] if value.startswith("http://") else ""
    authority = re.split(r"[/?#]", remainder, maxsplit=1)[0]
    local = re.fullmatch(r"(?:localhost|127\.0\.0\.1)(?::[0-9]+)?", authority) is not None
    if (
        not authority
        or "@" in authority
        or any(ord(c) <= 32 or ord(c) == 127 for c in value)
        or not (secure or localhost and value.startswith("http://") and local)
    ):
        raise InvalidUsageError(f"{field} requires HTTPS, or a permitted localhost auth URL.")
    return value
