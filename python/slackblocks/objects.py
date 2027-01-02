"""
Composition objects are the lowest-level primitives used inside of Block objects.

See: <https://api.slack.com/reference/block-kit/composition-objects>.
"""

from __future__ import annotations

import math
import re
from abc import ABC, abstractmethod
from enum import Enum
from json import dumps
from typing import Any, Literal, TypeAlias, cast, get_args, overload

from slackblocks._core import RenderableMixin, omit_none, resolve
from slackblocks._limits import (
    CONFIRMATION_CONFIRM_MAX_LENGTH,
    CONFIRMATION_DENY_MAX_LENGTH,
    CONFIRMATION_TEXT_MAX_LENGTH,
    CONFIRMATION_TITLE_MAX_LENGTH,
    CONVERSATION_FILTER_INCLUDE_MIN_ITEMS,
    DATA_VISUALIZATION_AXIS_LABEL_MAX_LENGTH,
    DATA_VISUALIZATION_CATEGORIES_MAX_ITEMS,
    DATA_VISUALIZATION_CATEGORIES_MIN_ITEMS,
    DATA_VISUALIZATION_CATEGORY_LABEL_MAX_LENGTH,
    DATA_VISUALIZATION_DATA_MAX_ITEMS,
    DATA_VISUALIZATION_DATA_MIN_ITEMS,
    DATA_VISUALIZATION_POINT_LABEL_MAX_LENGTH,
    DATA_VISUALIZATION_SEGMENT_LABEL_MAX_LENGTH,
    DATA_VISUALIZATION_SEGMENT_VALUE_EXCLUSIVE_MIN,
    DATA_VISUALIZATION_SEGMENTS_MAX_ITEMS,
    DATA_VISUALIZATION_SEGMENTS_MIN_ITEMS,
    DATA_VISUALIZATION_SERIES_MAX_ITEMS,
    DATA_VISUALIZATION_SERIES_MIN_ITEMS,
    DATA_VISUALIZATION_SERIES_NAME_MAX_LENGTH,
    DISPATCH_ACTION_CONFIGURATION_TRIGGER_ACTIONS_ON_MAX_ITEMS,
    DISPATCH_ACTION_CONFIGURATION_TRIGGER_ACTIONS_ON_MIN_ITEMS,
    OPTION_DESCRIPTION_MAX_LENGTH,
    OPTION_GROUP_LABEL_MAX_LENGTH,
    OPTION_GROUP_OPTIONS_MAX_ITEMS,
    OPTION_GROUP_OPTIONS_MIN_ITEMS,
    OPTION_TEXT_MAX_LENGTH,
    OPTION_URL_MAX_LENGTH,
    OPTION_VALUE_MAX_LENGTH,
    TEXT_MAX_LENGTH,
    TEXT_MIN_LENGTH,
)
from slackblocks.errors import (
    InvalidUsageError,
    LengthError,
    MissingRequiredError,
    MutualExclusivityError,
    RangeError,
    TypeMismatchError,
)
from slackblocks.utils import (
    coerce_to_list,
    coerce_to_list_nonnull,
    validate_string,
    validate_string_nonnull,
    validate_type,
)


class CompositionObjectType(Enum):
    """
    Convenience class for referencing the types of various message elements Slack
    provides.
    """

    CONFIRM = "confirm"
    DISPATCH = "dispatch"
    FILTER = "conversations_select"
    INPUT_PARAMETER = "input_parameter"
    OPTION = "option"
    OPTION_GROUP = "option_groups"
    SLACK_FILE = "file"
    TEXT = "text"
    TRIGGER = "trigger"
    WORKFLOW = "workflow"


class CompositionObject(RenderableMixin, ABC):
    """
    Basis element containing attributes and behaviour common to all
    composition objects.
    N.B: CompositionObject is an abstract class and should not be
    instantiated directly.
    """

    def __init__(self, type_: CompositionObjectType) -> None:
        super().__init__()
        self.type = type_

    def _attributes(self) -> dict[str, Any]:
        return {"type": self.type.value}

    @abstractmethod
    def _resolve(self) -> dict[str, Any]:
        pass


class TextType(Enum):
    """
    Allowable types for Slack Text objects.

    MARKDOWN: traditional markdown formatting, see
        <https://api.slack.com/reference/surfaces/formatting#basic-formatting>
    PLAINTEXT: simple Unicode text with no formatting (e.g. bold) features.

    N.B: some usages of Text objects only allow the `PLAINTEXT` variety.
    """

    MARKDOWN = "mrkdwn"
    PLAINTEXT = "plain_text"


class Text(CompositionObject):
    """
    An object containing some text, formatted either as `plain_text` or using
    Slack's `mrkdwn`.

    Args:
        text: the text to be rendered in a message (max 3000 characters).
        type_: either `TextType.MARKDOWN` or `TextType.PLAINTEXT`.
        emoji: only usable with `TextType.PLAINTEXT`, if True: emoji will be
            escaped into text format (e.g. `:smile:`).
        verbatim: only usable with `TextType.MARKDOWN`, if True: links, channel
            names, user names will not automatically be rendered as links.

    Throws:
        InvalidUsageError: if the provided `text` fails validation.
    """

    def __init__(
        self,
        text: str,
        type_: TextType = TextType.MARKDOWN,
        emoji: bool = False,
        verbatim: bool = False,
    ) -> None:
        super().__init__(type_=CompositionObjectType.TEXT)
        self.text_type = type_
        self.text = validate_string_nonnull(
            text, field_name="text", min_length=TEXT_MIN_LENGTH, max_length=TEXT_MAX_LENGTH
        )
        if self.text_type == TextType.MARKDOWN:
            self.verbatim = verbatim
            self.emoji = False
        elif self.text_type == TextType.PLAINTEXT:
            self.verbatim = False
            self.emoji = emoji

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                "type": self.text_type.value,
                "text": self.text,
                "verbatim": self.verbatim
                if self.text_type == TextType.MARKDOWN and self.verbatim
                else None,
                "emoji": self.emoji
                if self.text_type == TextType.PLAINTEXT and self.emoji
                else None,
            }
        )

    @overload
    @staticmethod
    def to_text(
        text: str | Text | None,
        force_plaintext: bool = False,
        max_length: int | None = None,
        *,
        allow_none: Literal[False] = False,
    ) -> Text: ...

    @overload
    @staticmethod
    def to_text(
        text: str | Text | None,
        force_plaintext: bool = False,
        max_length: int | None = None,
        *,
        allow_none: Literal[True],
    ) -> Text | None: ...

    @overload
    @staticmethod
    def to_text(
        text: str | Text | None,
        force_plaintext: bool = False,
        max_length: int | None = None,
        *,
        allow_none: bool,
    ) -> Text | None: ...

    @staticmethod
    def to_text(
        text: str | Text | None,
        force_plaintext: bool = False,
        max_length: int | None = None,
        allow_none: bool = False,
    ) -> Text | None:
        """
        Coerces `str` or `Text` objects into `Text` objects.

        Args:
            text: the `str` or `Text` object to ensure is in `Text` format.
            force_plaintext: if `True`, forces the `str` or `Text` object
                into a `Text` object with the type `TextType.PLAINTEXT`.
            max_length: `text` will be checked against this length in addition
                to the standard `Text` limit of 3000 characters.
            allow_none: whether to accept `None` as a valid value for `text`.
                The return type narrows based on this value:

                - ``allow_none=False`` (the default) -> always returns ``Text``.
                - ``allow_none=True`` -> returns ``Text | None``.
        """
        if text is None:
            if allow_none:
                return None
            raise MissingRequiredError("This field cannot have the value None or ''")
        return Text.to_text_nonnull(
            text,
            force_plaintext,
            max_length,
        )

    @staticmethod
    def to_text_nonnull(
        text: str | Text,
        force_plaintext: bool = False,
        max_length: int | None = None,
    ) -> Text:
        """
        Coerces `str` or `Text` objects into `Text` objects, but does not allow `None` values.

        Args:
            text: the `str` or `Text` object to ensure is in `Text` format.
            force_plaintext: if `True`, forces the `str` or `Text` object
                into a `Text` object with the type `TextType.PLAINTEXT`.
            max_length: `text` will be checked against this length in addition
                to the standard `Text` limit of 3000 characters.

        Returns:
            A `Text` object created from the input.

        Throws:
            InvalidUsageError: if the text length exceeds the specified max_length.
        """
        original_type = text.text_type if isinstance(text, Text) else None
        type_ = TextType.PLAINTEXT if force_plaintext else original_type or TextType.MARKDOWN
        if text and max_length and len(text) > max_length:
            raise LengthError(f"`text` length ({len(text)}) exceeds `max_length` ({max_length})")
        if isinstance(text, str):
            return Text(text=text, type_=type_)
        elif isinstance(text, Text):
            return Text(text=text.text, type_=type_, emoji=text.emoji, verbatim=text.verbatim)
        else:
            raise TypeMismatchError("This field must be a string or Text object")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Text:
        """Parse a Slack-shaped ``text`` composition object back into a ``Text``.

        Unknown fields are ignored so that future Slack additions do not
        break round-tripping.

        Args:
            data: a dict matching the Slack ``text`` composition-object shape,
                e.g. ``{"type": "mrkdwn", "text": "hi", "verbatim": True}``.

        Returns:
            A ``Text`` instance.

        Throws:
            MissingRequiredError: if ``data["text"]`` is absent.
            TypeMismatchError: if ``data["type"]`` is not one of the
                allowable ``TextType`` values.
        """
        if "text" not in data:
            raise MissingRequiredError("Text payload is missing required `text` field.")
        type_str = data.get("type", TextType.MARKDOWN.value)
        try:
            text_type = TextType(type_str)
        except ValueError as exc:
            raise TypeMismatchError(
                f"Text `type` must be one of {[t.value for t in TextType]}, got {type_str!r}."
            ) from exc
        return cls(
            text=data["text"],
            type_=text_type,
            emoji=bool(data.get("emoji", False)),
            verbatim=bool(data.get("verbatim", False)),
        )

    def __str__(self) -> str:
        return dumps(self._resolve())

    def __len__(self) -> int:
        return len(self.text)

    def __eq__(self, other) -> bool:
        return (
            self.text_type == other.text_type
            and self.text == other.text
            and self.emoji == other.emoji
            and self.verbatim == other.verbatim
        )


# Used for accepting strings and `Text`` where coercion to `Text` is desirable.
TextLike: TypeAlias = str | Text


class PlainText(Text):
    """Convenience wrapper for `Text` with `type_=TextType.PLAINTEXT`.

    `PlainText("Hi", emoji=True)` is equivalent to
    `Text("Hi", type_=TextType.PLAINTEXT, emoji=True)`. Anywhere a `Text` or
    `TextLike` is accepted, a `PlainText` works because `PlainText` is a
    subclass of `Text`. The rendered JSON is identical to the equivalent
    `Text` call.

    Args:
        text: the text to render (1-3000 characters).
        emoji: if `True`, emoji (e.g. `:smile:`) are escaped into Unicode.

    Throws:
        LengthError: if the provided `text` is empty or too long.
    """

    def __init__(self, text: str, emoji: bool = False) -> None:
        super().__init__(text=text, type_=TextType.PLAINTEXT, emoji=emoji)


class Markdown(Text):
    """Convenience wrapper for `Text` with `type_=TextType.MARKDOWN`.

    `Markdown("_italic_", verbatim=True)` is equivalent to
    `Text("_italic_", type_=TextType.MARKDOWN, verbatim=True)`. Anywhere a
    `Text` or `TextLike` is accepted, a `Markdown` works because `Markdown`
    is a subclass of `Text`. The rendered JSON is identical to the
    equivalent `Text` call.

    Args:
        text: the markdown-formatted text to render (1-3000 characters).
        verbatim: if `True`, links, channel names, and user names are
            rendered verbatim rather than as Slack-style references.

    Throws:
        LengthError: if the provided `text` is empty or too long.
    """

    def __init__(self, text: str, verbatim: bool = False) -> None:
        super().__init__(text=text, type_=TextType.MARKDOWN, verbatim=verbatim)


class ConfirmationDialogue(CompositionObject):
    """
    An object that defines a dialog that provides a confirmation step
    to any interactive element. This dialog will ask the user to confirm
    their action by offering confirm and deny buttons.

    Args:
        title: the text heading presented at the top of the dialogue box (max 100 chars).
        text: the text explaining the decision being made by the user through
            the dialogue box (max 300 chars).
        confirm: the text inside the confirmation button of the dialogue box (max 30 chars).
        deny: the text inside the deny button of the dialogue box (max 30 chars).
        style: optional `primary` or `danger` emphasis for the confirm button.

    Throws:
        InvalidUsageError: if any of the arguments fail to pass validation checks.
    """

    def __init__(
        self,
        title: TextLike,
        text: TextLike,
        confirm: TextLike,
        deny: TextLike,
        style: Literal["primary", "danger"] | None = None,
    ) -> None:
        super().__init__(type_=CompositionObjectType.CONFIRM)
        self.title = Text.to_text_nonnull(
            title, max_length=CONFIRMATION_TITLE_MAX_LENGTH, force_plaintext=True
        )
        self.text = Text.to_text_nonnull(text, max_length=CONFIRMATION_TEXT_MAX_LENGTH)
        self.confirm = Text.to_text_nonnull(
            confirm, max_length=CONFIRMATION_CONFIRM_MAX_LENGTH, force_plaintext=True
        )
        self.deny = Text.to_text_nonnull(
            deny, max_length=CONFIRMATION_DENY_MAX_LENGTH, force_plaintext=True
        )
        if style is not None and style not in ("primary", "danger"):
            raise TypeMismatchError("Confirmation style must be `primary` or `danger`.")
        self.style = style

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                "title": self.title,
                "text": self.text,
                "confirm": self.confirm,
                "deny": self.deny,
                "style": self.style,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ConfirmationDialogue:
        """Parse a Slack ``confirm`` composition object back into an instance.

        Throws:
            MissingRequiredError: if any of ``title``, ``text``, ``confirm``,
                ``deny`` is absent.
        """
        for field in ("title", "text", "confirm", "deny"):
            if field not in data:
                raise MissingRequiredError(
                    f"Confirmation dialogue payload is missing required `{field}` field."
                )
        return cls(
            title=Text.from_dict(data["title"]),
            text=Text.from_dict(data["text"]),
            confirm=Text.from_dict(data["confirm"]),
            deny=Text.from_dict(data["deny"]),
            style=data.get("style"),
        )


class Confirm(ConfirmationDialogue):
    """
    Alias for `ConfirmationDialogue` to retain backwards compatibility.

    See:
        [`ConfirmationDialogue`](/slackblocks/latest/reference/objects/#objects.ConfirmationDialogue).
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class Option(CompositionObject):
    """
    An object that represents a single selectable item in a select menu, multi-select
    menu, checkbox group, radio button group, or overflow menu.

    See <https://api.slack.com/reference/block-kit/composition-objects#option>.

    Args:
        text: the text identifying the option (that the user will see).
        value: the underlying value of that option (not seen by the user).
        description: a more detailed explanation of what the option means (user-facing).
        url: a URL to load in the user's browser when the option is clicked.
            Only available in `OverflowMenus`.

    Throws:
        InvalidUsageError: when any of the provided arguments fail validation.
    """

    def __init__(
        self,
        text: TextLike,
        value: str,
        description: TextLike | None = None,
        url: str | None = None,
    ) -> None:
        super().__init__(type_=CompositionObjectType.OPTION)
        self.text = Text.to_text_nonnull(text, max_length=OPTION_TEXT_MAX_LENGTH)
        self.value = validate_string_nonnull(
            value, field_name="value", max_length=OPTION_VALUE_MAX_LENGTH
        )
        self.description = Text.to_text(
            description,
            max_length=OPTION_DESCRIPTION_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )
        if url and len(url) > OPTION_URL_MAX_LENGTH:
            raise LengthError("Option URLs must be less than 3000 characters")
        self.url = url

    def _resolve(self) -> dict[str, Any]:
        # Option does not include "type" in its rendered JSON.
        return resolve(
            {
                "text": self.text,
                "value": self.value,
                "description": self.description,
                "url": self.url,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Option:
        """Parse a Slack ``option`` composition object back into an ``Option``.

        Throws:
            MissingRequiredError: if ``text`` or ``value`` is absent.
        """
        for field in ("text", "value"):
            if field not in data:
                raise MissingRequiredError(f"Option payload is missing required `{field}` field.")
        description = data.get("description")
        return cls(
            text=Text.from_dict(data["text"]),
            value=data["value"],
            description=Text.from_dict(description) if description is not None else None,
            url=data.get("url"),
        )

    def __eq__(self, other) -> bool:
        return (
            self.type == other.type
            and self.text == other.text
            and self.value == other.value
            and self.description == other.description
            and self.url == other.url
        )


class OptionGroup(CompositionObject):
    """
    Provides a way to group options in a select menu or multi-select menu.

    See <https://api.slack.com/reference/block-kit/composition-objects#option_group>.

    Args:
        label: a label shown above the group of options.
        options: a list of `Option` objects that will form the contents of the group (max 100).

    Throws:
        InvalidUsageError: if no options are provided or the label is not valid.
    """

    def __init__(self, label: TextLike, options: list[Option]) -> None:
        super().__init__(type_=CompositionObjectType.OPTION_GROUP)
        self.label = Text.to_text(
            label, max_length=OPTION_GROUP_LABEL_MAX_LENGTH, force_plaintext=True
        )
        self.options: list[Option] = coerce_to_list_nonnull(
            options,
            class_=Option,
            min_size=OPTION_GROUP_OPTIONS_MIN_ITEMS,
            max_size=OPTION_GROUP_OPTIONS_MAX_ITEMS,
        )

    def _resolve(self) -> dict[str, Any]:
        # OptionGroup does not include "type" in its rendered JSON.
        return resolve({"label": self.label, "options": self.options})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> OptionGroup:
        """Parse a Slack ``option_group`` composition object.

        Throws:
            MissingRequiredError: if ``label`` or ``options`` is absent.
        """
        for field in ("label", "options"):
            if field not in data:
                raise MissingRequiredError(
                    f"OptionGroup payload is missing required `{field}` field."
                )
        return cls(
            label=Text.from_dict(data["label"]),
            options=[Option.from_dict(item) for item in data["options"]],
        )


ALLOWABLE_TRIGGERS = ["on_enter_pressed", "on_character_entered"]


class DispatchActionConfiguration(CompositionObject):
    """
    Determines when a plain-text input element will return a `block_action`s interaction payload.

    Args:
        trigger_actions_on: a list of strings representing interaction types that should return
            a `block_actions` payload. One or both of `on_enter_pressed`, `on_character_entered`.

    Throws:
        MissingRequiredError: if `trigger_actions_on` is not provided.
        InvalidUsageError: if an invalid value is provided amongst the options for
            `trigger_actions_on`.
    """

    def __init__(self, trigger_actions_on: str | list[str] | None = None) -> None:
        super().__init__(type_=CompositionObjectType.DISPATCH)
        if trigger_actions_on is None:
            raise MissingRequiredError("`trigger_actions_on` is required")
        trigger_actions_on = trigger_actions_on or []
        self.trigger_actions_on = list(
            set(
                coerce_to_list_nonnull(
                    trigger_actions_on,
                    str,
                    min_size=DISPATCH_ACTION_CONFIGURATION_TRIGGER_ACTIONS_ON_MIN_ITEMS,
                    max_size=DISPATCH_ACTION_CONFIGURATION_TRIGGER_ACTIONS_ON_MAX_ITEMS,
                )
            )
        )
        for trigger in self.trigger_actions_on:
            if trigger not in ALLOWABLE_TRIGGERS:
                raise TypeMismatchError(
                    f"Trigger {trigger} not in allowable values ({ALLOWABLE_TRIGGERS})"
                )

    def _resolve(self) -> dict[str, Any]:
        # DispatchActionConfiguration does not include "type" in its rendered JSON.
        return {"trigger_actions_on": self.trigger_actions_on}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DispatchActionConfiguration:
        """Parse a Slack ``dispatch_action_config`` composition object."""
        return cls(trigger_actions_on=data.get("trigger_actions_on"))


ConversationType: TypeAlias = Literal["im", "mpim", "private", "public"]
"""The four kinds of Slack conversation that ``ConversationFilter.include`` may
contain. See <https://api.slack.com/reference/block-kit/composition-objects#filter_conversations>."""


class ConversationFilter(CompositionObject):
    """
    Provides a way to filter the list of options in a conversations select menu or
    conversations multi-select menu.

    See: <https://api.slack.com/reference/block-kit/composition-objects#filter_conversations>.

    At least one of the available arguments _must_ be provided.

    Args:
        include: Which types of conversations to include in the list.
            One or more of `im`, `mpim`, `private`, `public` (cannot be empty).
        exclude_external_shared_channels: whether to remove shared public channels
            from the list. See <https://api.slack.com/enterprise/shared-channels>.
        exclude_bot_users: whether to remove bot users from the list of conversations.

    Throws:
        InvalidUsageError: in the event that the user provides none of `include`,
            `exclude_external_shared_channels`, or `exclude_bot_users` arguments.
    """

    def __init__(
        self,
        include: ConversationType | list[ConversationType] | None = None,
        exclude_external_shared_channels: bool | None = None,
        exclude_bot_users: bool | None = None,
    ) -> None:
        super().__init__(type_=CompositionObjectType.FILTER)
        if (
            include is None
            and exclude_external_shared_channels is None
            and exclude_bot_users is None
        ):
            raise MissingRequiredError(
                "One of `include`, `exclude_external_shared_channels`, or "
                "`exclude_bot_users` is required."
            )
        self.include = coerce_to_list(
            cast("str | list[str] | None", include),
            str,
            allow_none=True,
            min_size=CONVERSATION_FILTER_INCLUDE_MIN_ITEMS,
        )
        for conversation_type in self.include or []:
            if conversation_type not in get_args(ConversationType):
                raise TypeMismatchError(
                    f"Unknown conversation type {conversation_type!r} in `include`; "
                    f"expected one of {list(get_args(ConversationType))}."
                )
        self.exclude_external_shared_channels = exclude_external_shared_channels
        self.exclude_bot_users = exclude_bot_users

    def _resolve(self) -> dict[str, Any]:
        # ConversationFilter does not include "type" in its rendered JSON.
        # Note that ``include`` is omitted when empty (falsy list) to match the
        # historical behaviour; ``exclude_*`` fields are kept when explicitly
        # set to False.
        return omit_none(
            {
                "include": self.include if self.include else None,
                "exclude_external_shared_channels": self.exclude_external_shared_channels,
                "exclude_bot_users": self.exclude_bot_users,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ConversationFilter:
        """Parse a Slack ``filter`` composition object.

        At least one of ``include``, ``exclude_external_shared_channels``,
        or ``exclude_bot_users`` must be present; otherwise the underlying
        constructor raises ``MissingRequiredError``.
        """
        return cls(
            include=data.get("include"),
            exclude_external_shared_channels=data.get("exclude_external_shared_channels"),
            exclude_bot_users=data.get("exclude_bot_users"),
        )


class InputParameter(CompositionObject):
    """
    Contains information about an input parameter.

    See <https://api.slack.com/automation/workflows#defining-input-parameters>.

    Args:
        name: the name of the input parameter.
        value: the value associated with the input parameter.
    """

    def __init__(self, name: str, value: str) -> None:
        super().__init__(type_=CompositionObjectType.INPUT_PARAMETER)
        self.name = name
        self.value = value

    def _resolve(self) -> dict[str, Any]:
        # InputParameter does not include "type" in its rendered JSON.
        return {"name": self.name, "value": self.value}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> InputParameter:
        """Parse a Slack ``input_parameter`` composition object."""
        for field in ("name", "value"):
            if field not in data:
                raise MissingRequiredError(
                    f"InputParameter payload is missing required `{field}` field."
                )
        return cls(name=data["name"], value=data["value"])


_SLACK_FILE_ID = re.compile(r"F[A-Z0-9]{8,}")


class SlackFile(CompositionObject):
    """
    Defines an object containing Slack file information to be used in an image
        block or image element.

    This file must be an image and you must provide either the URL or ID (not both).

    See: <https://api.slack.com/reference/block-kit/composition-objects#slack_file>.

    Args:
        url: the URL can be the `url_private` or the `permalink` of the Slack file
            (only one of `url` or `id` can be provided).
        id: the Slack ID of the file, matching `^F[A-Z0-9]{8,}$`
            (only one of `url` or `id` can be provided).

    Throws:
        InvalidUsageError: if both `url` and `id` are provided, or `id` is malformed.
    """

    def __init__(
        self,
        url: str | None,
        id: str | None,
    ) -> None:
        super().__init__(CompositionObjectType.SLACK_FILE)
        if url and id:
            raise MutualExclusivityError("Cannot provide both `url` and `id`.")
        if id is not None and not _SLACK_FILE_ID.fullmatch(id):
            raise TypeMismatchError(f"Slack file `id` {id!r} must match ^F[A-Z0-9]{{8,}}$.")
        self.url = url
        self.id = id

    def _resolve(self) -> dict[str, Any]:
        # SlackFile does not include "type" in its rendered JSON.
        return omit_none({"url": self.url, "id": self.id})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SlackFile:
        """Parse a Slack ``slack_file`` composition object."""
        return cls(url=data.get("url"), id=data.get("id"))


class Trigger(CompositionObject):
    """
    Contains information about a trigger.

    See: <https://api.slack.com/automation/triggers>.

    Args:
        url: a link trigger URL, see
            <https://api.slack.com/automation/triggers/link>
        customizable_input_parameters: a list of `InputParameter` objects
            which map to those parameters defined on the Workflow in
            which they are provided.

    Throws:
        InvalidUsageError: when any of the items in
            `customizable_input_parameters` is not a valid `InputParameter`.
    """

    def __init__(
        self,
        url: str,
        customizable_input_parameters: InputParameter | list[InputParameter] | None,
    ) -> None:
        super().__init__(type_=CompositionObjectType.TRIGGER)
        self.url = url
        self.customizable_input_parameters = coerce_to_list(
            customizable_input_parameters, InputParameter, allow_none=True
        )

    def _resolve(self) -> dict[str, Any]:
        # Trigger does not include "type" in its rendered JSON.
        return resolve(
            {
                "url": self.url,
                "customizable_input_parameters": self.customizable_input_parameters
                if self.customizable_input_parameters
                else None,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Trigger:
        """Parse a Slack ``trigger`` composition object."""
        if "url" not in data:
            raise MissingRequiredError("Trigger payload is missing required `url` field.")
        raw_params = data.get("customizable_input_parameters")
        params: list[InputParameter] | None
        if raw_params is None:
            params = None
        else:
            params = [InputParameter.from_dict(p) for p in raw_params]
        return cls(url=data["url"], customizable_input_parameters=params)


class Workflow(CompositionObject):
    """
    Contains information about a workflow.

    See <https://api.slack.com/automation/workflows>.

    Args:
        trigger: a `Trigger` object that will initiate the workflow.
    """

    def __init__(self, trigger: Trigger) -> None:
        super().__init__(type_=CompositionObjectType.WORKFLOW)
        self.trigger = trigger

    def _resolve(self) -> dict[str, Any]:
        # Workflow does not include "type" in its rendered JSON.
        return resolve({"trigger": self.trigger})

    @classmethod
    def from_url(cls, url: str, **input_parameters: str) -> Workflow:
        """Build a `Workflow` from a trigger URL and input parameters in one call.

        ``Workflow.from_url(url, a='1', b='2')`` is equivalent to::

            Workflow(
                trigger=Trigger(
                    url=url,
                    customizable_input_parameters=[
                        InputParameter(name='a', value='1'),
                        InputParameter(name='b', value='2'),
                    ],
                ),
            )

        When no input parameters are supplied, the resulting trigger has
        ``customizable_input_parameters=None`` (the key is omitted from JSON).

        Args:
            url: the link trigger URL.
            **input_parameters: zero or more ``name=value`` pairs that become
                ``InputParameter`` entries on the trigger.

        Returns:
            A new ``Workflow`` instance.
        """
        params: list[InputParameter] | None
        if input_parameters:
            params = [
                InputParameter(name=name, value=value) for name, value in input_parameters.items()
            ]
        else:
            params = None
        return cls(trigger=Trigger(url=url, customizable_input_parameters=params))

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Workflow:
        """Parse a Slack ``workflow`` composition object."""
        if "trigger" not in data:
            raise MissingRequiredError("Workflow payload is missing required `trigger` field.")
        return cls(trigger=Trigger.from_dict(data["trigger"]))


class RawText:
    """
    An object containing some text, formatted as `raw_text` for use in
    `Table` blocks.

    Args:
        text: the text to be rendered in a message.
        emoji: only usable with `TextType.PLAINTEXT`, if True: emoji will be
            escaped into text format (e.g. `:smile:`).

    Throws:
        InvalidUsageError: if the provided `text` fails validation.
    """

    def __init__(
        self,
        text: str,
        emoji: bool = False,
    ) -> None:
        self.type = "raw_text"
        self.text = text
        self.emoji = emoji

    def _resolve(self) -> dict[str, Any]:
        return omit_none(
            {
                "type": self.type,
                "text": self.text,
                "emoji": self.emoji if self.emoji else None,
            }
        )


class RawNumber(RenderableMixin):
    """
    A numeric cell for a table or
    [`DataTableBlock`](/slackblocks/latest/reference/blocks/#blocks.DataTableBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-table-block>.

    Args:
        value: the numeric value Slack uses for sorting and display.
        text: the non-empty text Slack displays.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, value: int | float, text: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise TypeMismatchError("`value` must be a number.")
        if isinstance(value, float) and not math.isfinite(value):
            raise InvalidUsageError("`value` must be finite.")
        self.type = "raw_number"
        self.value = value
        self.text = validate_string_nonnull(text, field_name="text", min_length=1)

    def _resolve(self) -> dict[str, Any]:
        return {"type": self.type, "value": self.value, "text": self.text}


SlackIconName: TypeAlias = Literal[
    "archive",
    "book",
    "bookmark",
    "bot",
    "bug",
    "calendar",
    "call",
    "caret-left",
    "caret-right",
    "check",
    "clipboard",
    "code",
    "comment",
    "compass",
    "copy",
    "cube",
    "download",
    "edit",
    "email",
    "eye-closed",
    "eye-open",
    "file",
    "flag",
    "folder",
    "gear",
    "globe",
    "heart",
    "help",
    "image",
    "info",
    "key",
    "lightbulb",
    "link",
    "map",
    "mobile",
    "new-window",
    "pin",
    "plus",
    "refine",
    "refresh",
    "rocket",
    "save",
    "screen",
    "share",
    "sparkle",
    "star",
    "star-filled",
    "tag",
    "thumbs-down",
    "thumbs-up",
    "trash",
    "upload",
    "user",
    "warning",
]

_SLACK_ICON_NAMES = {
    "archive",
    "book",
    "bookmark",
    "bot",
    "bug",
    "calendar",
    "call",
    "caret-left",
    "caret-right",
    "check",
    "clipboard",
    "code",
    "comment",
    "compass",
    "copy",
    "cube",
    "download",
    "edit",
    "email",
    "eye-closed",
    "eye-open",
    "file",
    "flag",
    "folder",
    "gear",
    "globe",
    "heart",
    "help",
    "image",
    "info",
    "key",
    "lightbulb",
    "link",
    "map",
    "mobile",
    "new-window",
    "pin",
    "plus",
    "refine",
    "refresh",
    "rocket",
    "save",
    "screen",
    "share",
    "sparkle",
    "star",
    "star-filled",
    "tag",
    "thumbs-down",
    "thumbs-up",
    "trash",
    "upload",
    "user",
    "warning",
}


class SlackIcon(RenderableMixin):
    """
    A named Slack-provided icon for a task or a
    [`CardBlock`](/slackblocks/latest/reference/blocks/#blocks.CardBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/card-block>.

    Args:
        name: the name of a Slack-provided icon, e.g. `bot` or `rocket`
            (see `SlackIconName` for the full list of valid names).

    Throws:
        MissingRequiredError: if `name` is `None`.
        TypeMismatchError: if `name` is not a recognised Slack icon name.
    """

    def __init__(self, name: SlackIconName) -> None:
        self.type = "icon"
        self.name = name
        self._validate()

    def _validate(self) -> None:
        if self.name is None:
            raise MissingRequiredError("SlackIcon requires a `name`.")
        if (
            self.type != "icon"
            or not isinstance(self.name, str)
            or self.name not in _SLACK_ICON_NAMES
        ):
            raise TypeMismatchError(f"Invalid Slack icon: {self.name!r}.")

    def _resolve(self) -> dict[str, Any]:
        self._validate()
        return {"type": self.type, "name": self.name}


class ChartSegment(RenderableMixin):
    """
    A labelled, positive-valued slice in a
    [`PieChart`](/slackblocks/latest/reference/objects/#objects.PieChart).

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        label: the label for the segment (max 20 chars).
        value: the numeric value of the segment; must be greater than 0.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, label: str, value: int | float) -> None:
        self.label = validate_string_nonnull(
            label, "label", min_length=1, max_length=DATA_VISUALIZATION_SEGMENT_LABEL_MAX_LENGTH
        )
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise TypeMismatchError("`value` must be a number.")
        if value <= DATA_VISUALIZATION_SEGMENT_VALUE_EXCLUSIVE_MIN:
            raise RangeError("`value` must be greater than 0.")
        self.value = value

    def _resolve(self) -> dict[str, Any]:
        return {"label": self.label, "value": self.value}


class DataPoint(RenderableMixin):
    """
    One labelled numeric point in an axis-based chart (a
    [`BarChart`](/slackblocks/latest/reference/objects/#objects.BarChart),
    [`AreaChart`](/slackblocks/latest/reference/objects/#objects.AreaChart), or
    [`LineChart`](/slackblocks/latest/reference/objects/#objects.LineChart)).

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        label: the label for the data point (max 20 chars); must match one
            of the categories in the chart's `AxisConfig`.
        value: the numeric value of the data point.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, label: str, value: int | float) -> None:
        self.label = validate_string_nonnull(
            label, "label", min_length=1, max_length=DATA_VISUALIZATION_POINT_LABEL_MAX_LENGTH
        )
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise TypeMismatchError("`value` must be a number.")
        self.value = value

    def _resolve(self) -> dict[str, Any]:
        return {"label": self.label, "value": self.value}


class DataSeries(RenderableMixin):
    """
    A named series containing between 1 and 20 chart data points.

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        name: the name of the series (max 20 chars).
        data: a list of between 1 and 20 `DataPoint` objects; there must
            be exactly one point for every category in the chart's
            `AxisConfig`.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, name: str, data: list[DataPoint]) -> None:
        self.name = validate_string_nonnull(
            name, "name", min_length=1, max_length=DATA_VISUALIZATION_SERIES_NAME_MAX_LENGTH
        )
        self.data: list[DataPoint] = coerce_to_list_nonnull(
            data,
            DataPoint,
            min_size=DATA_VISUALIZATION_DATA_MIN_ITEMS,
            max_size=DATA_VISUALIZATION_DATA_MAX_ITEMS,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve({"name": self.name, "data": self.data})


class AxisConfig(RenderableMixin):
    """
    Category labels and optional axis titles for a bar, area, or line chart.

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        categories: a list of between 1 and 20 unique category labels
            (max 20 chars each).
        x_label: an optional title for the x-axis (max 50 chars).
        y_label: an optional title for the y-axis (max 50 chars).

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        categories: list[str],
        x_label: str | None = None,
        y_label: str | None = None,
    ) -> None:
        self.categories: list[str] = coerce_to_list_nonnull(
            categories,
            str,
            min_size=DATA_VISUALIZATION_CATEGORIES_MIN_ITEMS,
            max_size=DATA_VISUALIZATION_CATEGORIES_MAX_ITEMS,
        )
        self.categories = [
            validate_string_nonnull(
                category,
                "category",
                min_length=1,
                max_length=DATA_VISUALIZATION_CATEGORY_LABEL_MAX_LENGTH,
            )
            for category in self.categories
        ]
        if len(set(self.categories)) != len(self.categories):
            raise InvalidUsageError("`categories` must contain unique labels.")
        self.x_label = validate_string(
            x_label, "x_label", max_length=DATA_VISUALIZATION_AXIS_LABEL_MAX_LENGTH, allow_none=True
        )
        self.y_label = validate_string(
            y_label, "y_label", max_length=DATA_VISUALIZATION_AXIS_LABEL_MAX_LENGTH, allow_none=True
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                "categories": self.categories,
                "x_label": self.x_label,
                "y_label": self.y_label,
            }
        )


class PieChart(RenderableMixin):
    """
    A pie chart containing between 1 and 12 segments, for use in a
    [`DataVisualizationBlock`](/slackblocks/latest/reference/blocks/#blocks.DataVisualizationBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        segments: a list of between 1 and 12 `ChartSegment` objects.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, segments: list[ChartSegment]) -> None:
        self.type = "pie"
        self.segments: list[ChartSegment] = coerce_to_list_nonnull(
            segments,
            ChartSegment,
            min_size=DATA_VISUALIZATION_SEGMENTS_MIN_ITEMS,
            max_size=DATA_VISUALIZATION_SEGMENTS_MAX_ITEMS,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve({"type": self.type, "segments": self.segments})


class _AxisChart(RenderableMixin):
    def __init__(self, type_: str, series: list[DataSeries], axis_config: AxisConfig) -> None:
        self.type = type_
        self.series: list[DataSeries] = coerce_to_list_nonnull(
            series,
            DataSeries,
            min_size=DATA_VISUALIZATION_SERIES_MIN_ITEMS,
            max_size=DATA_VISUALIZATION_SERIES_MAX_ITEMS,
        )
        self.axis_config = validate_type(axis_config, AxisConfig, "axis_config")
        if len({item.name for item in self.series}) != len(self.series):
            raise InvalidUsageError("Chart series names must be unique.")
        categories = self.axis_config.categories
        for item in self.series:
            labels = [point.label for point in item.data]
            if len(labels) != len(categories) or set(labels) != set(categories):
                raise InvalidUsageError(
                    "Every series must contain exactly one point for every axis category."
                )

    def _resolve(self) -> dict[str, Any]:
        return resolve({"type": self.type, "series": self.series, "axis_config": self.axis_config})


class BarChart(_AxisChart):
    """
    A grouped bar chart, for use in a
    [`DataVisualizationBlock`](/slackblocks/latest/reference/blocks/#blocks.DataVisualizationBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        series: a list of between 1 and 12 uniquely named `DataSeries`
            objects.
        axis_config: an `AxisConfig` defining the chart's category labels
            and optional axis titles.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, series: list[DataSeries], axis_config: AxisConfig) -> None:
        super().__init__("bar", series, axis_config)


class AreaChart(_AxisChart):
    """
    A layered area chart, for use in a
    [`DataVisualizationBlock`](/slackblocks/latest/reference/blocks/#blocks.DataVisualizationBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        series: a list of between 1 and 12 uniquely named `DataSeries`
            objects.
        axis_config: an `AxisConfig` defining the chart's category labels
            and optional axis titles.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, series: list[DataSeries], axis_config: AxisConfig) -> None:
        super().__init__("area", series, axis_config)


class LineChart(_AxisChart):
    """
    A line chart, for use in a
    [`DataVisualizationBlock`](/slackblocks/latest/reference/blocks/#blocks.DataVisualizationBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        series: a list of between 1 and 12 uniquely named `DataSeries`
            objects.
        axis_config: an `AxisConfig` defining the chart's category labels
            and optional axis titles.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, series: list[DataSeries], axis_config: AxisConfig) -> None:
        super().__init__("line", series, axis_config)


Chart: TypeAlias = PieChart | BarChart | AreaChart | LineChart


ColumnAlignment: TypeAlias = Literal["left", "center", "right"]
"""Allowable values for ``ColumnSettings.align``."""


class ColumnSettings:
    """
    An object that defines the settings for a column in a `Table` block.

    Args:
        align: the alignment of the column, one of `left`, `center`, or `right`.
        is_wrapped: whether the text in the column should be wrapped.
    """

    def __init__(
        self,
        align: ColumnAlignment | None = None,
        is_wrapped: bool | None = None,
    ) -> None:
        if align and align not in ["left", "center", "right"]:
            raise TypeMismatchError("`align` must be one of `left`, `center`, or `right`")
        self.align = align
        self.is_wrapped = is_wrapped

    def _resolve(self) -> dict[str, Any]:
        return omit_none({"align": self.align, "is_wrapped": self.is_wrapped})
