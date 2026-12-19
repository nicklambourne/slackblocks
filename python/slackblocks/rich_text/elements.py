"""
Rich text elements are the primitive elements used to populate the rich
    text object "containers", which are then fed into the
    [`RichTextBlock`](/slackblocks/latest/reference/blocks/#blocks.RichTextBlock).
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any

from slackblocks._core import RenderableMixin, omit_none
from slackblocks._limits import RICH_TEXT_CHANNEL_TAB_ID_MIN_LENGTH
from slackblocks.errors import TypeMismatchError
from slackblocks.utils import validate_string, validate_type


class RichTextElementType(Enum):
    """
    Used for identification of the lowest level rich text primitives.
    """

    CHANNEL = "channel"
    EMOJI = "emoji"
    DATE = "date"
    CITATION = "citation"
    COLOR = "color"
    FILE = "file"
    CANVAS_MESSAGE_UNFURL = "canvas_message_unfurl"
    LINK = "link"
    TEXT = "text"
    USER = "user"
    USER_GROUP = "usergroup"


def _style_dict(**flags: bool | None) -> dict[str, bool] | None:
    """Build a rich text "style" sub-object from named boolean flags.

    Any flag that is explicitly ``None`` is dropped. If every flag is dropped
    (i.e. nothing was set), returns ``None`` so the caller can decide whether
    to emit the ``style`` key at all.
    """
    style = omit_none(flags)
    return style if style else None


class RichTextElement(RenderableMixin, ABC):
    """
    Abstract base class for all rich text element classes.

    These are the primitives that form the basis of rich text objects and
    the [`RichTextBlock`](/slackblocks/latest/reference/blocks/#blocks.RichTextBlock).
    """

    def __init__(self, type_: RichTextElementType) -> None:
        super().__init__()
        self.type_ = type_

    @abstractmethod
    def _resolve(self) -> dict[str, Any]:
        return {"type": self.type_.value}


class RichText(RichTextElement):
    """
    The core unit of the rich text API. Allows for the formatting of text
        with visual styles like bolding, italics and strikethroughs.
        Combined with higher-level containers like `RichTextSection`,
        `RichText` can be used to create complicated and deeply nested
        rich text within Slack messages.

    Args:
        text: the text content to render.
        bold: whether to render the given text in bold font.
        italic: whether to render the given text in italics.
        strike: whether to render the given text with a "strikethrough".
        code: whether to render the given text as an inline code snippet
            (monospaced).
        underline: underline the content.
        highlight: highlight the content.
        client_highlight: request Slack client highlighting.
        unlink: display without an active link.
    """

    def __init__(
        self,
        text: str,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        code: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        underline: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(type_=RichTextElementType.TEXT)
        self.text = text
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.code = code
        self.unlink = validate_type(unlink, bool, "unlink", allow_none=True)
        self.underline = validate_type(underline, bool, "underline", allow_none=True)
        self.client_highlight = validate_type(
            client_highlight, bool, "client_highlight", allow_none=True
        )
        self.highlight = validate_type(highlight, bool, "highlight", allow_none=True)

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                **super()._resolve(),
                "text": self.text,
                "style": _style_dict(
                    bold=self.bold,
                    italic=self.italic,
                    strike=self.strike,
                    code=self.code,
                    unlink=validate_type(self.unlink, bool, "unlink", allow_none=True),
                    underline=validate_type(self.underline, bool, "underline", allow_none=True),
                    client_highlight=validate_type(
                        self.client_highlight, bool, "client_highlight", allow_none=True
                    ),
                    highlight=validate_type(self.highlight, bool, "highlight", allow_none=True),
                ),
            }
        )


class RichTextChannel(RichTextElement):
    """
    Rich text rendering of a Slack channel (e.g. #general).

    See: <https://api.slack.com/reference/block-kit/blocks#channel-element-type>

    Args:
        channel_id: the ID of the channel to render. You can get this from
            the channel settings or the URL (if using Slack in the browser).
        bold: whether to render the given channel in bold font.
        italic: whether to render the given channel in italics.
        strike: whether to render the given channel with a "strikethrough".
        highlight: whether to give the channel a distinct highlight when rendered.
        client_highlight: a Slack-internal rendering hint accompanying
            mention-style elements. Rarely needed by app developers; pass
            ``None`` (the default) unless you have a specific reason to set
            it.
        tab_id: optional channel view_id returned by Slack, or ``code`` for its
            built-in Code tab. Slack checks availability and access.
        unlink: whether to remove the link to the channel from the channel when
            rendered.
    """

    def __init__(
        self,
        channel_id: str,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        unlink: bool | None = None,
        *,
        tab_id: str | None = None,
    ) -> None:
        super().__init__(RichTextElementType.CHANNEL)
        self.channel_id = channel_id
        self.tab_id = self._validate_tab_id(tab_id)
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.unlink = unlink

    @staticmethod
    def _validate_tab_id(tab_id: str | None) -> str | None:
        return validate_string(
            validate_type(tab_id, str, field_name="tab_id", allow_none=True),
            field_name="tab_id",
            min_length=RICH_TEXT_CHANNEL_TAB_ID_MIN_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                **super()._resolve(),
                "channel_id": self.channel_id,
                "tab_id": self._validate_tab_id(self.tab_id),
                "style": _style_dict(
                    bold=self.bold,
                    italic=self.italic,
                    strike=self.strike,
                    highlight=self.highlight,
                    client_highlight=self.client_highlight,
                    unlink=self.unlink,
                ),
            }
        )


class RichTextEmoji(RichTextElement):
    """
    A rich text element for displaying an emoji.

    The emoji can either be one built in to Slack or a custom workspace emoji.

    See: <https://api.slack.com/reference/block-kit/blocks#emoji-element-type>

    Args:
        name: the unique name of the emoji to represent e.g. "wave".
        skin_tone: optional Slack skin-tone index (1-6), omitted by default.
        bold: optional bold styling.
        italic: optional italic styling.
        strike: optional strikethrough.
        highlight: optional highlight.
        client_highlight: optional client highlight hint.
        underline: optional underline.
        unlink: optional suppression of linking. Explicit False flags are preserved.

    Throws:
        InvalidUsageError: if the emoji `name` provided is empty.
    """

    def __init__(
        self,
        name: str,
        skin_tone: int | None = None,
        *,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        underline: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.EMOJI)
        self.name = validate_string(name, field_name="name", min_length=1)
        self.skin_tone = skin_tone
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.underline = underline
        self.unlink = unlink
        self._style()

    def _style(self) -> dict[str, bool] | None:
        return _style_dict(
            bold=validate_type(self.bold, bool, "bold", allow_none=True),
            italic=validate_type(self.italic, bool, "italic", allow_none=True),
            strike=validate_type(self.strike, bool, "strike", allow_none=True),
            highlight=validate_type(self.highlight, bool, "highlight", allow_none=True),
            client_highlight=validate_type(
                self.client_highlight, bool, "client_highlight", allow_none=True
            ),
            underline=validate_type(self.underline, bool, "underline", allow_none=True),
            unlink=validate_type(self.unlink, bool, "unlink", allow_none=True),
        )

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                **super()._resolve(),
                "name": self.name,
                "skin_tone": self.skin_tone,
                "style": self._style(),
            }
        )


class RichTextLink(RichTextElement):
    """
    A rich text primitive to display links in text.

    See: <https://api.slack.com/reference/block-kit/blocks#link-element-type>

    Args:
        url: the url which the link will point to.
        text: the text to render with the link. If not provided, the raw URL
            will be used.
        unsafe: whether the link is "safe".
        bold: whether to render the given text in bold font.
        italic: whether to render the given text in italics.
        strike: whether to render the given text with a "strikethrough".
        code: whether to render the given text as an inline code snippet
            (monospaced).
        underline: underline the content.
        highlight: highlight the content.
        client_highlight: request Slack client highlighting.
        unlink: display without an active link.
    """

    def __init__(
        self,
        url: str,
        text: str | None = None,
        unsafe: bool | None = None,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        code: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        underline: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(type_=RichTextElementType.LINK)
        self.url = url
        self.text = text
        self.unsafe = unsafe
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.code = code
        self.unlink = validate_type(unlink, bool, "unlink", allow_none=True)
        self.underline = validate_type(underline, bool, "underline", allow_none=True)
        self.client_highlight = validate_type(
            client_highlight, bool, "client_highlight", allow_none=True
        )
        self.highlight = validate_type(highlight, bool, "highlight", allow_none=True)

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                **super()._resolve(),
                "url": self.url,
                "text": self.text,
                "unsafe": self.unsafe,
                "style": _style_dict(
                    bold=self.bold,
                    italic=self.italic,
                    strike=self.strike,
                    code=self.code,
                    unlink=validate_type(self.unlink, bool, "unlink", allow_none=True),
                    underline=validate_type(self.underline, bool, "underline", allow_none=True),
                    client_highlight=validate_type(
                        self.client_highlight, bool, "client_highlight", allow_none=True
                    ),
                    highlight=validate_type(self.highlight, bool, "highlight", allow_none=True),
                ),
            }
        )


class RichTextUser(RichTextElement):
    """
    Rich text element for representing users in
        [`RichTextBlocks`](/slackblocks/latest/reference/blocks/#blocks.RichTextBlock).

    See: <https://api.slack.com/reference/block-kit/blocks#user-element-type>.

    Args:
        user_id: the Slack ID of the user in question, you can get these
            from users' profiles or Slack client requests.
        bold: whether to render the given user in bold font.
        italic: whether to render the given user in italics.
        strike: whether to render the given user with a "strikethrough".
        highlight: whether to give the user a distinct highlight when rendered.
        client_highlight: a Slack-internal rendering hint accompanying
            mention-style elements. Rarely needed by app developers; pass
            ``None`` (the default) unless you have a specific reason to set
            it.
        unlink: whether to remove the link to the user from the channel when
            rendered.
    """

    def __init__(
        self,
        user_id: str,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.USER)
        self.user_id = user_id
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.unlink = unlink

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                **super()._resolve(),
                "user_id": self.user_id,
                "style": _style_dict(
                    bold=self.bold,
                    italic=self.italic,
                    strike=self.strike,
                    highlight=self.highlight,
                    client_highlight=self.client_highlight,
                    unlink=self.unlink,
                ),
            }
        )


class RichTextUserGroup(RichTextElement):
    """
    Rich text element for representing groups of users in
        [`RichTextBlocks`](/slackblocks/latest/reference/blocks/#blocks.RichTextBlock)`.

    See: <https://api.slack.com/reference/block-kit/blocks#user-element-type>.

    Args:
        user_group_id: the Slack ID of the user group being represented.
        bold: whether to render the given user in bold font.
        italic: whether to render the given user in italics.
        strike: whether to render the given user with a "strikethrough".
        highlight: whether to give the user a distinct highlight when rendered.
        client_highlight: a Slack-internal rendering hint accompanying
            mention-style elements. Rarely needed by app developers; pass
            ``None`` (the default) unless you have a specific reason to set
            it.
        unlink: whether to remove the link to the user from the channel when
            rendered.
    """

    def __init__(
        self,
        user_group_id: str,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.USER_GROUP)
        self.user_group_id = user_group_id
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.unlink = unlink

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                **super()._resolve(),
                "usergroup_id": self.user_group_id,
                "style": _style_dict(
                    bold=self.bold,
                    italic=self.italic,
                    strike=self.strike,
                    highlight=self.highlight,
                    client_highlight=self.client_highlight,
                    unlink=self.unlink,
                ),
            }
        )


class RichTextDate(RichTextElement):
    """A Slack-rendered date with an unchanged token template.

    Args:
        timestamp: Unix timestamp in whole seconds. Zero and negative values are valid.
        format: Nonempty Slack date-token template, preserved verbatim.
        timezone: Optional nonempty timezone, passed to Slack without local conversion.
        url: Optional nonempty link for the rendered date.
        fallback: Optional nonempty fallback text.
        bold: Optional bold styling.
        italic: Optional italic styling.
        strike: Optional strikethrough.
        code: Optional inline code styling.
        highlight: Optional highlight.
        client_highlight: Optional Slack client highlight hint.
        underline: Optional underline.
        unlink: Optional suppression of linking. False flags remain present.
    """

    def __init__(
        self,
        timestamp: int,
        format: str,
        *,
        timezone: str | None = None,
        url: str | None = None,
        fallback: str | None = None,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        code: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        underline: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.DATE)
        self.timestamp = timestamp
        self.format = format
        self.timezone = timezone
        self.url = url
        self.fallback = fallback
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.code = code
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.underline = underline
        self.unlink = unlink
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        timestamp = validate_type(self.timestamp, int, "timestamp")
        if isinstance(timestamp, bool):
            raise TypeMismatchError("timestamp must be whole Unix seconds, not a boolean")
        values = {
            name: validate_string(
                validate_type(getattr(self, name), str, name, allow_none=name != "format"),
                field_name=name,
                min_length=1,
                allow_none=name != "format",
            )
            for name in ("format", "timezone", "url", "fallback")
        }
        flags = {
            name: validate_type(getattr(self, name), bool, name, allow_none=True)
            for name in (
                "bold",
                "italic",
                "strike",
                "code",
                "highlight",
                "client_highlight",
                "underline",
                "unlink",
            )
        }
        return omit_none(
            {**super()._resolve(), "timestamp": timestamp, **values, "style": _style_dict(**flags)}
        )


class RichTextColor(RichTextElement):
    """A color swatch inside a rich-text section, quote or list item. Supply a hexadecimal color string; the original spelling is preserved.

    Args:
        value: Sets the nonempty color value unchanged. Slack documents hexadecimal values without specifying a required length or prefix.
        bold: Optional boolean style; explicit false is preserved.
        italic: Optional boolean style; explicit false is preserved.
        strike: Optional boolean style; explicit false is preserved.
        highlight: Optional boolean style; explicit false is preserved.
        client_highlight: Optional boolean style; explicit false is preserved.
        underline: Optional boolean style; explicit false is preserved.
        unlink: Optional boolean style; explicit false is preserved.
    """

    def __init__(
        self,
        value: str,
        *,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        underline: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.COLOR)
        self.value = value
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.underline = underline
        self.unlink = unlink
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        values: dict[str, Any] = {}
        values["value"] = validate_string(
            validate_type(self.value, str, "value", allow_none=False),
            field_name="value",
            min_length=1,
            allow_none=False,
        )
        flags = {
            name: validate_type(getattr(self, name), bool, name, allow_none=True)
            for name in (
                "bold",
                "italic",
                "strike",
                "highlight",
                "client_highlight",
                "underline",
                "unlink",
            )
        }
        return omit_none({**super()._resolve(), **values, "style": _style_dict(**flags)})


class RichTextFile(RichTextElement):
    """An inline Slack file reference inside a rich-text section, quote or list item. This is distinct from the existing remote file block.

    Args:
        file_id: Sets the nonempty Slack file identifier without changing its spelling.
        text: Sets optional nonempty display text.
        url: Sets an optional nonempty file URL.
        is_skill_invocation: Sets the optional skill invocation flag, preserving explicit false.
        bold: Optional boolean style; explicit false is preserved.
        italic: Optional boolean style; explicit false is preserved.
        strike: Optional boolean style; explicit false is preserved.
        highlight: Optional boolean style; explicit false is preserved.
        client_highlight: Optional boolean style; explicit false is preserved.
        underline: Optional boolean style; explicit false is preserved.
        unlink: Optional boolean style; explicit false is preserved.
    """

    def __init__(
        self,
        file_id: str,
        *,
        text: str | None = None,
        url: str | None = None,
        is_skill_invocation: bool | None = None,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        underline: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.FILE)
        self.file_id = file_id
        self.text = text
        self.url = url
        self.is_skill_invocation = is_skill_invocation
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.underline = underline
        self.unlink = unlink
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        values: dict[str, Any] = {}
        values["file_id"] = validate_string(
            validate_type(self.file_id, str, "file_id", allow_none=False),
            field_name="file_id",
            min_length=1,
            allow_none=False,
        )
        values["text"] = validate_string(
            validate_type(self.text, str, "text", allow_none=True),
            field_name="text",
            min_length=1,
            allow_none=True,
        )
        values["url"] = validate_string(
            validate_type(self.url, str, "url", allow_none=True),
            field_name="url",
            min_length=1,
            allow_none=True,
        )
        values["is_skill_invocation"] = validate_type(
            self.is_skill_invocation, bool, "is_skill_invocation", allow_none=True
        )
        flags = {
            name: validate_type(getattr(self, name), bool, name, allow_none=True)
            for name in (
                "bold",
                "italic",
                "strike",
                "highlight",
                "client_highlight",
                "underline",
                "unlink",
            )
        }
        return omit_none({**super()._resolve(), **values, "style": _style_dict(**flags)})


class RichTextCanvasMessageUnfurl(RichTextElement):
    """A canvas message reference inside a rich-text section, quote or list item. The timestamp remains a string, preserving every fractional digit.

    Args:
        root_message_ts: Sets the nonempty root message timestamp verbatim as a string, never as a floating-point number.
        root_message_channel: Sets the nonempty root message channel identifier.
        bold: Optional boolean style; explicit false is preserved.
        italic: Optional boolean style; explicit false is preserved.
        strike: Optional boolean style; explicit false is preserved.
        highlight: Optional boolean style; explicit false is preserved.
        client_highlight: Optional boolean style; explicit false is preserved.
        underline: Optional boolean style; explicit false is preserved.
        unlink: Optional boolean style; explicit false is preserved.
    """

    def __init__(
        self,
        root_message_ts: str,
        root_message_channel: str,
        *,
        bold: bool | None = None,
        italic: bool | None = None,
        strike: bool | None = None,
        highlight: bool | None = None,
        client_highlight: bool | None = None,
        underline: bool | None = None,
        unlink: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.CANVAS_MESSAGE_UNFURL)
        self.root_message_ts = root_message_ts
        self.root_message_channel = root_message_channel
        self.bold = bold
        self.italic = italic
        self.strike = strike
        self.highlight = highlight
        self.client_highlight = client_highlight
        self.underline = underline
        self.unlink = unlink
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        values: dict[str, Any] = {}
        values["root_message_ts"] = validate_string(
            validate_type(self.root_message_ts, str, "root_message_ts", allow_none=False),
            field_name="root_message_ts",
            min_length=1,
            allow_none=False,
        )
        values["root_message_channel"] = validate_string(
            validate_type(self.root_message_channel, str, "root_message_channel", allow_none=False),
            field_name="root_message_channel",
            min_length=1,
            allow_none=False,
        )
        flags = {
            name: validate_type(getattr(self, name), bool, name, allow_none=True)
            for name in (
                "bold",
                "italic",
                "strike",
                "highlight",
                "client_highlight",
                "underline",
                "unlink",
            )
        }
        return omit_none({**super()._resolve(), **values, "style": _style_dict(**flags)})


def _citation_string(value: str, field: str) -> str:
    validate_string(
        validate_type(value, str, field, allow_none=False),
        field_name=field,
        min_length=1,
        allow_none=False,
    )
    return value


@dataclass(frozen=True)
class FileCitationDetails(RenderableMixin):
    """Source metadata for a file citation."""

    file_id: str
    descriptor: str | None = None

    def __post_init__(self) -> None:
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                "citation_type": "file",
                "file_id": _citation_string(self.file_id, "file_id"),
                "descriptor": _citation_string(self.descriptor, "descriptor")
                if self.descriptor is not None
                else None,
            }
        )


@dataclass(frozen=True)
class ExternalCitationDetails(RenderableMixin):
    """Source metadata for a external citation."""

    app_name: str
    app_icon_url: str

    def __post_init__(self) -> None:
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                "citation_type": "external",
                "app_name": _citation_string(self.app_name, "app_name"),
                "app_icon_url": _citation_string(self.app_icon_url, "app_icon_url"),
            }
        )


@dataclass(frozen=True)
class WebCitationDetails(RenderableMixin):
    """Source metadata for a web citation."""

    display_name: str
    title: str | None = None
    snippet: str | None = None

    def __post_init__(self) -> None:
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                "citation_type": "web",
                "display_name": _citation_string(self.display_name, "display_name"),
                "title": _citation_string(self.title, "title") if self.title is not None else None,
                "snippet": _citation_string(self.snippet, "snippet")
                if self.snippet is not None
                else None,
            }
        )


@dataclass(frozen=True)
class MessageCitationDetails(RenderableMixin):
    """Source metadata for a message citation."""

    channel: str
    message_ts: str

    def __post_init__(self) -> None:
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                "citation_type": "message",
                "channel": _citation_string(self.channel, "channel"),
                "message_ts": _citation_string(self.message_ts, "message_ts"),
            }
        )


@dataclass(frozen=True)
class MemoryCitationDetails(RenderableMixin):
    """Source metadata for a memory citation."""

    memory_id: str

    def __post_init__(self) -> None:
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                "citation_type": "memory",
                "memory_id": _citation_string(self.memory_id, "memory_id"),
            }
        )


CitationDetails = (
    FileCitationDetails
    | ExternalCitationDetails
    | WebCitationDetails
    | MessageCitationDetails
    | MemoryCitationDetails
)


class RichTextCitation(RichTextElement):
    """A citation inside a rich-text section or quote.

    Supply the source URL, visible text and typed source details. Leave index
    unset to omit numbering. Optional Boolean flags preserve explicit false.
    """

    def __init__(
        self,
        url: str,
        text: str,
        details: CitationDetails,
        index: int | float | None = None,
        from_llm: bool | None = None,
        is_slack_url: bool | None = None,
    ) -> None:
        super().__init__(RichTextElementType.CITATION)
        self.url = url
        self.text = text
        self.details = details
        self.index = index
        self.from_llm = from_llm
        self.is_slack_url = is_slack_url
        self._resolve()

    def _resolve(self) -> dict[str, Any]:
        if not isinstance(self.details, CitationDetails):
            raise TypeMismatchError("details must identify a citation source")
        if self.index is not None and (
            isinstance(self.index, bool)
            or not isinstance(self.index, (int, float))
            or (isinstance(self.index, float) and not math.isfinite(self.index))
        ):
            raise TypeMismatchError("index must be a finite number")
        return omit_none(
            {
                **super()._resolve(),
                "url": _citation_string(self.url, "url"),
                "text": _citation_string(self.text, "text"),
                "details": self.details._resolve(),
                "index": self.index,
                "from_llm": validate_type(self.from_llm, bool, "from_llm", allow_none=True),
                "is_slack_url": validate_type(
                    self.is_slack_url, bool, "is_slack_url", allow_none=True
                ),
            }
        )
