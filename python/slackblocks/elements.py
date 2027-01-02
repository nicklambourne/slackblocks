"""
Block elements can be used inside of section, context, input, and actions layout blocks.

See: <https://api.slack.com/reference/block-kit/block-elements>
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from itertools import chain
from typing import TYPE_CHECKING, Any, Literal, TypeAlias

from ._core import RenderableMixin, resolve
from ._limits import (
    BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
    BUTTON_AGENT_PROMPT_MAX_LENGTH,
    BUTTON_TEXT_MAX_LENGTH,
    BUTTON_URL_MAX_LENGTH,
    BUTTON_VALUE_MAX_LENGTH,
    CHECKBOXES_OPTIONS_MAX_ITEMS,
    CHECKBOXES_OPTIONS_MIN_ITEMS,
    DATE_PICKER_PLACEHOLDER_MAX_LENGTH,
    ELEMENT_DISABLED_REASON_MAX_LENGTH,
    EMAIL_INPUT_PLACEHOLDER_MAX_LENGTH,
    FEEDBACK_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
    FEEDBACK_BUTTON_TEXT_MAX_LENGTH,
    FEEDBACK_BUTTON_VALUE_MAX_LENGTH,
    FILE_INPUT_MAX_FILES_MAX,
    FILE_INPUT_MAX_FILES_MIN,
    ICON_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
    ICON_BUTTON_VALUE_MAX_LENGTH,
    ICON_BUTTON_VISIBLE_TO_USER_IDS_MAX_ITEMS,
    IMAGE_ELEMENT_ALT_TEXT_MAX_LENGTH,
    IMAGE_ELEMENT_IMAGE_URL_MAX_LENGTH,
    MULTI_SELECT_MAX_SELECTED_ITEMS_MIN,
    NUMBER_INPUT_PLACEHOLDER_MAX_LENGTH,
    OVERFLOW_OPTIONS_MAX_ITEMS,
    OVERFLOW_OPTIONS_MIN_ITEMS,
    PLAIN_TEXT_INPUT_MAX_LENGTH_MAX,
    PLAIN_TEXT_INPUT_MAX_LENGTH_MIN,
    PLAIN_TEXT_INPUT_MIN_LENGTH_MAX,
    PLAIN_TEXT_INPUT_MIN_LENGTH_MIN,
    PLAIN_TEXT_INPUT_PLACEHOLDER_MAX_LENGTH,
    RADIO_BUTTONS_OPTIONS_MAX_ITEMS,
    RADIO_BUTTONS_OPTIONS_MIN_ITEMS,
    RICH_TEXT_INPUT_MAX_LINES_MAX,
    RICH_TEXT_INPUT_MAX_LINES_MIN,
    RICH_TEXT_INPUT_MIN_LINES_MAX,
    RICH_TEXT_INPUT_MIN_LINES_MIN,
    RICH_TEXT_INPUT_PLACEHOLDER_MAX_LENGTH,
    SELECT_MIN_QUERY_LENGTH_MIN,
    SELECT_OPTION_GROUPS_MAX_ITEMS,
    SELECT_OPTION_GROUPS_MIN_ITEMS,
    SELECT_OPTIONS_MAX_ITEMS,
    SELECT_OPTIONS_MIN_ITEMS,
    SELECT_PLACEHOLDER_MAX_LENGTH,
    TIME_PICKER_PLACEHOLDER_MAX_LENGTH,
    URL_INPUT_PLACEHOLDER_MAX_LENGTH,
    WORKFLOW_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
    WORKFLOW_BUTTON_TEXT_MAX_LENGTH,
)
from .errors import (
    InvalidUsageError,
    LengthError,
    MissingRequiredError,
    MutualExclusivityError,
    RangeError,
    TypeMismatchError,
)
from .objects import (
    ConfirmationDialogue,
    ConversationFilter,
    DispatchActionConfiguration,
    Option,
    OptionGroup,
    SlackFile,
    Text,
    TextLike,
    TextType,
    Workflow,
)
from .utils import (
    coerce_to_list,
    validate_action_id,
    validate_int,
    validate_string,
    validate_type,
)

if TYPE_CHECKING:
    from .blocks import RichTextBlock


ButtonStyleName: TypeAlias = Literal["primary", "danger"]
"""The string-valued ``style`` accepted by ``Button`` and ``WorkflowButton``.
Equivalent to using ``ButtonStyle.PRIMARY`` / ``ButtonStyle.DANGER``."""


class ElementType(Enum):
    """
    Convenience class for referencing the various message elements Slack
    provides.
    """

    BUTTON = "button"
    CHECKBOXES = "checkboxes"
    DATE_PICKER = "datepicker"
    DATETIME_PICKER = "datetimepicker"
    EMAIL_INPUT = "email_text_input"
    FEEDBACK_BUTTONS = "feedback_buttons"
    FILE_INPUT = "file_input"
    ICON_BUTTON = "icon_button"
    IMAGE = "image"
    MULTI_SELECT_STATIC = "multi_static_select"
    MULTI_SELECT_EXTERNAL = "multi_external_select"
    MULTI_SELECT_USERS = "multi_users_select"
    MULTI_SELECT_CONVERSATIONS = "multi_conversations_select"
    MULTI_SELECT_CHANNELS = "multi_channels_select"
    NUMBER_INPUT = "number_input"
    OVERFLOW_MENU = "overflow"
    PLAIN_TEXT_INPUT = "plain_text_input"
    RADIO_BUTTON_GROUP = "radio_buttons"
    STATIC_SELECT_MENU = "static_select"
    EXTERNAL_SELECT_MENU = "external_select"
    USERS_SELECT_MENU = "users_select"
    CONVERSATIONS_SELECT_MENU = "conversations_select"
    CHANNELS_SELECT_MENU = "channels_select"
    TIME_PICKER = "timepicker"
    URL_INPUT = "url_text_input"
    URL_SOURCE = "url"
    WORKFLOW_BUTTON = "workflow_button"
    RICH_TEXT_INPUT = "rich_text_input"


class Element(RenderableMixin, ABC):
    """
    Basis element containing attributes and behaviour common to all elements.
    N.B: Element is an abstract class and cannot be used directly.
    """

    def __init__(self, type_: ElementType) -> None:
        super().__init__()
        self._type = type_

    def _attributes(self) -> dict[str, Any]:
        return {"type": self._type.value}

    @abstractmethod
    def _resolve(self) -> dict[str, Any]:
        pass

    @property
    def type(self) -> ElementType:
        return self._type


class _Control(Element):
    """Shared optional interaction state, checked again when a mutable control is rendered."""

    def __init__(
        self, type_: ElementType, *, disabled: bool | None, disabled_reason: TextLike | None
    ) -> None:
        super().__init__(type_)
        self.disabled = disabled
        self.disabled_reason = disabled_reason
        self._control_state()

    def _control_state(self) -> dict[str, Any]:
        if self.disabled is not None and not isinstance(self.disabled, bool):
            raise TypeMismatchError("disabled must be a boolean")
        reason = self.disabled_reason
        if reason is not None:
            if self.disabled is None:
                raise MissingRequiredError("disabled is required with disabled_reason")
            if not self.disabled:
                raise InvalidUsageError("disabled_reason requires disabled to be true")
            if not isinstance(reason, (str, Text)) or (
                isinstance(reason, Text) and reason.text_type != TextType.PLAINTEXT
            ):
                raise TypeMismatchError("disabled_reason must be plain text")
            if isinstance(reason, Text) and not isinstance(reason.emoji, bool):
                raise TypeMismatchError("disabled_reason emoji must be a boolean")
            reason = Text.to_text(
                reason, force_plaintext=True, max_length=ELEMENT_DISABLED_REASON_MAX_LENGTH
            )
        return {"disabled": self.disabled, "disabled_reason": reason}

    def _attributes(self) -> dict[str, Any]:
        return {**super()._attributes(), **self._control_state()}


class Button(_Control):
    """
    An interactive element that inserts a button. The button can be a
    trigger for anything from opening a simple link to starting a complex
    workflow.

    See: <https://api.slack.com/reference/block-kit/block-elements#button>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        text: text on the button (plaintext only; max 75 chars).
        action_id: an identifier so the source of the action can be known.
        url: a URL to load in the user's browser when the button is clicked.
        value: the value sent with the interaction payload.
        style: the visual style of the button, one of `primary`, `danger`.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the button is clicked.
        accessibility_label: a string label for longer descriptive text about
            a button element. Used by screen readers (max 75 chars).
        agent_prompt: prompt sent to Slackbot when AI is available (max 4000
            characters). The app receives an interaction in either case and
            must acknowledge it within three seconds.
        agent_prompt_display: collapsed Slackbot message text; requires
            agent_prompt. Slack uses the button text when this is omitted.
    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        text: TextLike,
        action_id: str | None = None,
        url: str | None = None,
        value: str | None = None,
        style: ButtonStyle | ButtonStyleName | None = None,
        confirm: ConfirmationDialogue | None = None,
        accessibility_label: str | None = None,
        agent_prompt: str | None = None,
        agent_prompt_display: str | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.BUTTON, disabled=disabled, disabled_reason=disabled_reason
        )
        self.text = Text.to_text(text, max_length=BUTTON_TEXT_MAX_LENGTH, force_plaintext=True)
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.url = validate_string(
            url, field_name="url", max_length=BUTTON_URL_MAX_LENGTH, allow_none=True
        )
        self.value = validate_string(
            value,
            field_name="value",
            max_length=BUTTON_VALUE_MAX_LENGTH,
            allow_none=True,
        )
        self.style: str | None = None
        if isinstance(style, ButtonStyle):
            self.style = style.value
        elif isinstance(style, str):
            self.style = style
        else:
            self.style = None
        self.confirm = confirm
        self.accessibility_label = validate_string(
            accessibility_label,
            "accessibility_label",
            max_length=BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
            allow_none=True,
        )

        for name, value in (
            ("agent_prompt", agent_prompt),
            ("agent_prompt_display", agent_prompt_display),
        ):
            if value is not None and not isinstance(value, str):
                raise TypeMismatchError(f"{name} must be a string")
        self.agent_prompt = validate_string(
            agent_prompt, "agent_prompt", max_length=BUTTON_AGENT_PROMPT_MAX_LENGTH, allow_none=True
        )
        self.agent_prompt_display = agent_prompt_display
        if agent_prompt_display is not None and agent_prompt is None:
            raise MissingRequiredError(
                "agent_prompt is required when agent_prompt_display is supplied"
            )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "text": self.text,
                "action_id": self.action_id,
                "style": self.style,
                "url": self.url,
                "value": self.value,
                "confirm": self.confirm,
                "accessibility_label": self.accessibility_label,
                "agent_prompt": self.agent_prompt,
                "agent_prompt_display": self.agent_prompt_display,
            }
        )


class FeedbackButton(RenderableMixin):
    """
    One of the positive or negative buttons in a
    [`FeedbackButtons`](/slackblocks/latest/reference/elements/#elements.FeedbackButtons)
    element.

    See: <https://docs.slack.dev/reference/block-kit/block-elements/feedback-buttons-element>.

    Args:
        text: the text on the button (plaintext only; max 75 chars).
        value: the value sent with the interaction payload (max 2000 chars).
        accessibility_label: a string label for longer descriptive text about
            the button. Used by screen readers (max 75 chars).

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        text: TextLike,
        value: str,
        accessibility_label: str | None = None,
    ) -> None:
        self.text = Text.to_text(
            text, force_plaintext=True, max_length=FEEDBACK_BUTTON_TEXT_MAX_LENGTH
        )
        self.value = validate_string(value, "value", max_length=FEEDBACK_BUTTON_VALUE_MAX_LENGTH)
        self.accessibility_label = validate_string(
            accessibility_label,
            "accessibility_label",
            max_length=FEEDBACK_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                "text": self.text,
                "value": self.value,
                "accessibility_label": self.accessibility_label,
            }
        )


class FeedbackButtons(_Control):
    """
    A paired positive/negative feedback control for a
    [`ContextActionsBlock`](/slackblocks/latest/reference/blocks/#blocks.ContextActionsBlock).

    See: <https://docs.slack.dev/reference/block-kit/block-elements/feedback-buttons-element>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        positive_button: a `FeedbackButton` used to indicate positive feedback.
        negative_button: a `FeedbackButton` used to indicate negative feedback.
        action_id: an identifier so the source of the action can be known.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        positive_button: FeedbackButton,
        negative_button: FeedbackButton,
        action_id: str | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            ElementType.FEEDBACK_BUTTONS, disabled=disabled, disabled_reason=disabled_reason
        )
        self.positive_button = validate_type(positive_button, FeedbackButton, "positive_button")
        self.negative_button = validate_type(negative_button, FeedbackButton, "negative_button")
        self.action_id = validate_action_id(action_id, allow_none=True)

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "positive_button": self.positive_button,
                "negative_button": self.negative_button,
                "action_id": self.action_id,
            }
        )


class IconButton(_Control):
    """
    A compact icon-only action for a
    [`ContextActionsBlock`](/slackblocks/latest/reference/blocks/#blocks.ContextActionsBlock).

    Slack currently supports only the `trash` icon.

    See: <https://docs.slack.dev/reference/block-kit/block-elements/icon-button-element>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        text: the text describing the button (plaintext only).
        icon: the icon to show; `trash` is the only icon currently
            supported by Slack.
        action_id: an identifier so the source of the action can be known.
        value: the value sent with the interaction payload (max 2000 chars).
        confirm: a `ConfirmationDialogue` object that will be presented when
            the button is clicked.
        accessibility_label: a string label for longer descriptive text about
            the button. Used by screen readers (max 75 chars).
        visible_to_user_ids: a list of (string) user IDs for which the button
            is visible (max 10). If not provided, the button is visible to
            all users.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        text: TextLike,
        icon: Literal["trash"] = "trash",
        action_id: str | None = None,
        value: str | None = None,
        confirm: ConfirmationDialogue | None = None,
        accessibility_label: str | None = None,
        visible_to_user_ids: list[str] | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            ElementType.ICON_BUTTON, disabled=disabled, disabled_reason=disabled_reason
        )
        if icon is None:
            raise MissingRequiredError("`icon` is required.")
        if icon != "trash":
            raise TypeMismatchError("`icon` must be `trash`.")
        self.icon = icon
        self.text = Text.to_text(text, force_plaintext=True)
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.value = validate_string(
            value, "value", max_length=ICON_BUTTON_VALUE_MAX_LENGTH, allow_none=True
        )
        self.confirm = validate_type(confirm, ConfirmationDialogue, "confirm", allow_none=True)
        self.accessibility_label = validate_string(
            accessibility_label,
            "accessibility_label",
            max_length=ICON_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
            allow_none=True,
        )
        self.visible_to_user_ids: list[str] | None = coerce_to_list(
            visible_to_user_ids,
            str,
            allow_none=True,
            max_size=ICON_BUTTON_VISIBLE_TO_USER_IDS_MAX_ITEMS,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "icon": self.icon,
                "text": self.text,
                "action_id": self.action_id,
                "value": self.value,
                "confirm": self.confirm,
                "accessibility_label": self.accessibility_label,
                "visible_to_user_ids": self.visible_to_user_ids,
            }
        )


class URLSource(Element):
    """
    A labelled URL source displayed by a
    [`TaskCardBlock`](/slackblocks/latest/reference/blocks/#blocks.TaskCardBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/task-card-block>.

    Args:
        url: the URL of the source.
        text: the label displayed for the source.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, url: str, text: str) -> None:
        super().__init__(ElementType.URL_SOURCE)
        self.url = validate_string(url, "url")
        self.text = validate_string(text, "text")

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "url": self.url, "text": self.text})


class CheckboxGroup(_Control):
    """
    A checkbox group that allows a user to choose multiple items from a list
    of possible options.

    See: <https://api.slack.com/reference/block-kit/block-elements#checkboxes>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        options: a list of
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) objects that will form
            the content of the checkbox group.
        initial_options: a list of
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) objects that will be
            initially selected when first presented to the user.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the checkbox group is used.
        focus_on_load: whether or not the checkbox group will be set to autofocus
            within the view object.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None,
        options: Option | list[Option],
        initial_options: Option | list[Option] | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.CHECKBOXES, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.options = coerce_to_list(
            options,
            Option,
            min_size=CHECKBOXES_OPTIONS_MIN_ITEMS,
            max_size=CHECKBOXES_OPTIONS_MAX_ITEMS,
        )
        self.initial_options = coerce_to_list(initial_options, Option, allow_none=True)
        self.confirm = confirm
        self.focus_on_load = focus_on_load

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "options": self.options,
                "initial_options": self.initial_options if self.initial_options else None,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
            }
        )


class DatePicker(_Control):
    """
    Interactive element that allows users to select a date from a calendar.

    See: <https://api.slack.com/reference/block-kit/block-elements#datepicker>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_date: the date (in `YYYY-MM-DD` format) that will appear on the
            picker when it first renders.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the date picker is clicked.
        focus_on_load: whether or not the date picker will be set to autofocus
            within the view object.
        placeholder: a `TextType.PLAINTEXT` `Text` object that defines what text
            will initially appear on the picker.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_date: str | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.DATE_PICKER, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_date: str | None = None
        if initial_date is not None and (
            not isinstance(initial_date, str)
            or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", initial_date)
        ):
            raise TypeMismatchError("DatePicker.initial_date must have YYYY-MM-DD format")
        if initial_date:
            self.initial_date = datetime.strptime(initial_date, "%Y-%m-%d").strftime("%Y-%m-%d")
        self.confirm = confirm
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=DATE_PICKER_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_date": self.initial_date,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class DateTimePicker(_Control):
    """
    Allows users to select both a date and a time of day.

    Provides the date-time formatted as a Unix timestamp.

    See: <https://api.slack.com/reference/block-kit/block-elements#datetimepicker>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_datetime: the initial value the date-time picker will be set to
            when it first renders.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the button is date-time picker is used.
        focus_on_load: whether or not the datetime picker will be set to autofocus
            within the view object.
    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_datetime: int | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.DATETIME_PICKER, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_datetime = initial_datetime
        self.confirm = confirm
        self.focus_on_load = focus_on_load

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_date_time": self.initial_datetime if self.initial_datetime else None,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
            }
        )


class EmailInput(_Control):
    """
    Allows user to enter an email into a single-line text field.

    See: <https://api.slack.com/reference/block-kit/block-elements#email>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_value: The initial value in the email input when it is loaded.
        dispatch_action_config: a `DispatchActionConfiguration` object that
            determines when during text input the element returns a
            `block_actions` payload.
        focus_on_load: whether or not the email input will be set to autofocus
            within the view object.
        placeholder: a `TextType.PLAINTEXT` `Text` object that defines what text
            will initially appear in the input field.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_value: str | None = None,
        dispatch_action_config: DispatchActionConfiguration | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.EMAIL_INPUT, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_value = initial_value
        self.dispatch_action_config = dispatch_action_config
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=EMAIL_INPUT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_value": self.initial_value if self.initial_value else None,
                "dispatch_action_config": self.dispatch_action_config,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class FileInput(_Control):
    """
    An interactive element that allows users to upload files.

    See: <https://api.slack.com/reference/block-kit/block-elements#file_input>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        filetypes: a list of file extensions (as strings) that will be accepted
            for upload.
        max_files: the maximum number of files that can be uploaded (between 1
            and 10).

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        filetypes: str | list[str] | None = None,
        max_files: int | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(ElementType.FILE_INPUT, disabled=disabled, disabled_reason=disabled_reason)
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.filetypes = coerce_to_list(
            filetypes,
            (str),
            allow_none=True,
        )
        self.max_files = validate_int(
            max_files,
            min_value=FILE_INPUT_MAX_FILES_MIN,
            max_value=FILE_INPUT_MAX_FILES_MAX,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "filetypes": self.filetypes,
                "max_files": self.max_files,
            }
        )


class Image(Element):
    """
    An element to insert an image - this element can be used in section
    and context blocks only. If you want a block with only an image in it,
    you're looking for the Image block.

    You must provide either one of `image_url` or `slack_file`

    See: <https://api.slack.com/reference/block-kit/block-elements#image>.

    Args:
        alt_text: a plain-text-only summary of the content of the image.
        image_url: a URL for a publicly hosted image (the user must provide
            either `image_url` or `slack_file`).
        slack_file: a [`SlackFile`](/slackblocks/latest/reference/objects/#objects.SlackFile)
            (the user must provide either `image_url` or `slack_file`).

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation,
            or both/neither of `image_url` and `slack_file` are provided.
    """

    def __init__(
        self,
        alt_text: str = " ",
        image_url: str | None = None,
        slack_file: SlackFile | None = None,
    ) -> None:
        super().__init__(type_=ElementType.IMAGE)
        if image_url is None and slack_file is None:
            raise MissingRequiredError("Must provide one of `image_url` or `slack_file`")
        if image_url and slack_file:
            raise MutualExclusivityError("Cannot provide both `image_url` or `slack_file`")
        self.image_url = validate_string(
            image_url,
            field_name="image_url",
            max_length=IMAGE_ELEMENT_IMAGE_URL_MAX_LENGTH,
            allow_none=True,
        )
        self.alt_text = validate_string(
            alt_text, field_name="alt_text", max_length=IMAGE_ELEMENT_ALT_TEXT_MAX_LENGTH
        )
        self.slack_file = slack_file

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "image_url": self.image_url,
                "alt_text": self.alt_text,
                "slack_file": self.slack_file,
            }
        )


class StaticMultiSelectMenu(_Control):
    """
    The most basic form of select menu containing a static list of options
    passed in when defining the element.

    See: <https://api.slack.com/reference/block-kit/block-elements#static_multi_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        options: a list of [`Options`](/slackblocks/latest/reference/objects/#objects.Option)
            (max 100). Only one of `options` or `option_groups` must be
            provided.
        option_groups: a list of
            [`OptionGroups`](/slackblocks/latest/reference/objects/#objects.OptionGroup)
            (max 100). Only one of `options` or `option_groups` can be
            provided.
        initial_options: the [`Options`](/slackblocks/latest/reference/objects/#objects.Option)
            to be initially selected when the element is first rendered.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the menu is used.
        max_selected_items: the
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the menu when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None,
        options: Option | list[Option],
        option_groups: OptionGroup | list[OptionGroup] | None = None,
        initial_options: Option | list[Option] | OptionGroup | list[OptionGroup] | None = None,
        confirm: ConfirmationDialogue | None = None,
        max_selected_items: int | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.MULTI_SELECT_STATIC,
            disabled=disabled,
            disabled_reason=disabled_reason,
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        if options and option_groups:
            raise MutualExclusivityError(
                "Cannot set both `options` and `option_groups` parameters."
            )
        self.options = coerce_to_list(
            options,
            class_=Option,
            allow_none=True,
            min_size=SELECT_OPTIONS_MIN_ITEMS,
            max_size=SELECT_OPTIONS_MAX_ITEMS,
        )
        self.option_groups = coerce_to_list(
            option_groups,
            class_=OptionGroup,
            allow_none=True,
            min_size=SELECT_OPTION_GROUPS_MIN_ITEMS,
            max_size=SELECT_OPTION_GROUPS_MAX_ITEMS,
        )
        self.initial_options = coerce_to_list(
            initial_options,  # type: ignore
            class_=(Option, OptionGroup),
            allow_none=True,
        )
        if (
            options
            and self.initial_options
            and not all(isinstance(option, Option) for option in self.initial_options)
        ):
            raise TypeMismatchError(
                "If using `options` then `initial_options` must also be of type `List[Option]`, "
                f"not `{type(self.initial_options)}`."
            )
        if (
            option_groups
            and self.initial_options
            and not all(isinstance(option, OptionGroup) for option in self.initial_options)
        ):
            raise TypeMismatchError(
                "If using `option_groups` then `initial_options` must also be of type "
                f"`List[OptionGroup]`, not `{type(self.initial_options)}`."
            )

        # Check that Option Text is all TextType.PLAINTEXT
        options_to_validate: list[Option] = []
        if self.options:
            options_to_validate = self.options
        if self.option_groups:
            options_to_validate = list(
                chain.from_iterable(option_group.options for option_group in self.option_groups)
            )
        for option in options_to_validate:
            if option.text.text_type == TextType.MARKDOWN:
                raise TypeMismatchError(
                    "Text in Options for StaticSelectMenu can only be of TextType.PLAINTEXT"
                )

        self.confirm = confirm
        self.max_selected_items = validate_int(
            max_selected_items, min_value=MULTI_SELECT_MAX_SELECTED_ITEMS_MIN, allow_none=True
        )
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "options": self.options if self.options else None,
                "option_groups": self.option_groups if self.option_groups else None,
                "initial_options": self.initial_options if self.initial_options else None,
                "confirm": self.confirm,
                "max_selected_items": self.max_selected_items,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class ExternalMultiSelectMenu(_Control):
    """
    An interactive UI element that loads its options from an external data source,
        allowing for a dynamic list of options.

    See: <https://api.slack.com/reference/block-kit/block-elements#external_multi_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        min_query_length: minimum number of characters entered before the query
            is dispactched (defaults to 3 if not provided).
        initial_options: the [`Options`](/slackblocks/latest/reference/objects/#objects.Option)
            to be initially selected when the element is first rendered.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the menu is used.
        max_selected_items: the highest number of items from the list that
            can be selected at one time.
        focus_on_load: deprecated; omit this unsupported external multi-select field.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the menu when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        min_query_length: int | None = None,
        initial_options: Option | list[Option] | OptionGroup | list[OptionGroup] | None = None,
        confirm: ConfirmationDialogue | None = None,
        max_selected_items: int | None = None,
        focus_on_load: bool | None = None,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.MULTI_SELECT_EXTERNAL,
            disabled=disabled,
            disabled_reason=disabled_reason,
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.min_query_length = validate_int(
            min_query_length, min_value=SELECT_MIN_QUERY_LENGTH_MIN, allow_none=True
        )
        self.initial_options = coerce_to_list(
            initial_options,  # type: ignore
            class_=(Option, OptionGroup),
            allow_none=True,
        )
        self.confirm = confirm
        self.max_selected_items = validate_int(
            max_selected_items, min_value=MULTI_SELECT_MAX_SELECTED_ITEMS_MIN, allow_none=True
        )
        if focus_on_load is not None:
            raise InvalidUsageError(
                "`focus_on_load` is unsupported for external multi-select menus"
            )
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "min_query_length": self.min_query_length,
                "initial_options": self.initial_options if self.initial_options else None,
                "confirm": self.confirm,
                "max_selected_items": self.max_selected_items,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class UserMultiSelectMenu(_Control):
    """
    This interactive UI element allows users to select multiple users visible
        to the current user in the active workspace.

    See: <https://api.slack.com/reference/block-kit/block-elements#users_multi_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_users: a list of string user IDs to be initially selected
            when the element is first rendered.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the menu is used.
        max_selected_items: the highest number of items from the list that
            can be selected at one time.
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the menu when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_users: list[str] | None = None,
        confirm: ConfirmationDialogue | None = None,
        max_selected_items: int | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.MULTI_SELECT_USERS, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_users: list[str] | None = coerce_to_list(initial_users, str, allow_none=True)
        self.confirm = confirm
        self.max_selected_items = validate_int(
            max_selected_items, min_value=MULTI_SELECT_MAX_SELECTED_ITEMS_MIN, allow_none=True
        )
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_users": self.initial_users if self.initial_users else None,
                "confirm": self.confirm,
                "max_selected_items": self.max_selected_items,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class ConversationMultiSelectMenu(_Control):
    """
    This interactive UI element allows users to select multiple conversations visible
        to the current user in the active workspace.

    See: <https://api.slack.com/reference/block-kit/block-elements#conversation_multi_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_conversations: a list of conversation IDs as strings that will
            already be selected when the menu renders.
        default_to_current_conversation: Pre-populates the select menu with the
            conversation that the user was viewing when they opened the modal
            (defaults to `False`).
        confirm: a `ConfirmationDialogue` object that will be presented when
            the menu is used.
        max_selected_items: the maximum number of items that can be selected
            in the menu.
        filter: a [`Filter`](/slackblocks/latest/reference/objects/#objects.ConversationFilter)
            object that filters out conversations that don't match the settings
            of the filter.
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the menu when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_conversations: list[str] | None = None,
        default_to_current_conversation: bool | None = False,
        confirm: ConfirmationDialogue | None = None,
        max_selected_items: int | None = None,
        filter: ConversationFilter | None = None,
        focus_on_load: bool | None = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.MULTI_SELECT_CONVERSATIONS,
            disabled=disabled,
            disabled_reason=disabled_reason,
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_conversations: list[str] | None = coerce_to_list(
            initial_conversations, str, allow_none=True
        )
        self.default_to_current_conversation = default_to_current_conversation
        self.confirm = confirm
        self.max_selected_items = validate_int(
            max_selected_items, min_value=MULTI_SELECT_MAX_SELECTED_ITEMS_MIN, allow_none=True
        )
        self.filter = filter
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_conversations": self.initial_conversations
                if self.initial_conversations
                else None,
                "default_to_current_conversation": self.default_to_current_conversation
                if self.default_to_current_conversation
                else None,
                "confirm": self.confirm,
                "max_selected_items": self.max_selected_items,
                "filter": self.filter,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class ChannelMultiSelectMenu(_Control):
    """
    This interactive UI element allows users to select multiple channels visible
        to the current user in the active workspace.

    See: <https://api.slack.com/reference/block-kit/block-elements#channel_multi_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_channels: a list of conversation IDs as strings that will
            already be selected when the menu renders.
        confirm: a `ConfirmationDialogue` object that will be presented when
            the menu is used.
        max_selected_items: the maximum number of items that can be selected
            in the menu.
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the menu when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_channels: list[str] | None = None,
        confirm: ConfirmationDialogue | None = None,
        max_selected_items: int | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.MULTI_SELECT_CHANNELS,
            disabled=disabled,
            disabled_reason=disabled_reason,
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_channels: list[str] | None = coerce_to_list(
            initial_channels, class_=str, allow_none=True
        )
        self.confirm = confirm
        self.max_selected_items = validate_int(
            max_selected_items, min_value=MULTI_SELECT_MAX_SELECTED_ITEMS_MIN, allow_none=True
        )
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_channels": self.initial_channels if self.initial_channels else None,
                "confirm": self.confirm,
                "max_selected_items": self.max_selected_items,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class NumberInput(_Control):
    """
    This input elements accepts both integer and decimal numbers. For example,
    0.25, 5.5, and -10 are all valid input values.

    See <https://api.slack.com/reference/block-kit/block-elements#number>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        is_decimal_allowed: whether to accept decimal values as input.
        action_id: an identifier so the source of the action can be known.
        initial_value: the initial value in the number input when it is loaded.
        min_value: finite numeric string or number; sent as a string.
        max_value: finite numeric string or number; sent as a string.
        dispatch_action_config: a `DispatchActionConfiguration` object that
            determines when during text input the element returns a
            `block_actions` payload.
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        is_decimal_allowed: bool,
        action_id: str | None = None,
        initial_value: str | None = None,
        min_value: str | float | int | None = None,
        max_value: str | float | int | None = None,
        dispatch_action_config: DispatchActionConfiguration | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.NUMBER_INPUT, disabled=disabled, disabled_reason=disabled_reason
        )
        if is_decimal_allowed is None:
            raise MissingRequiredError("`is_decimal_allowed` is required.")
        self.is_decimal_allowed = is_decimal_allowed
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_value = initial_value
        self.min_value = self._bound(min_value, "min_value")
        self.max_value = self._bound(max_value, "max_value")
        if (
            self.min_value is not None
            and self.max_value is not None
            and self._compare_bounds(self.min_value, self.max_value) > 0
        ):
            raise RangeError(
                f"`min_value` ({min_value}) cannot be greater than `max_value` ({max_value})"
            )
        self.dispatch_action_config = dispatch_action_config
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=NUMBER_INPUT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    @staticmethod
    def _bound(value: str | int | float | None, field: str) -> str | None:
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (str, int, float)):
            raise TypeMismatchError(f"`{field}` must be a numeric string or number")
        text = str(value)
        if re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text) is None:
            raise TypeMismatchError(f"`{field}` must be a decimal string")
        return text

    @staticmethod
    def _compare_bounds(left: str, right: str) -> int:
        def parts(value: str) -> tuple[int, str, int]:
            mantissa, *exponent_parts = re.split("[eE]", value)
            exponent_text = exponent_parts[0] if exponent_parts else "0"
            exponent_digits = exponent_text.lstrip("+-")
            exponent = 0
            # Parse in bounded chunks; Python's decimal-int conversion cap must not
            # turn a long but valid exponent into an unrelated ValueError.
            for i in range(0, len(exponent_digits), 1000):
                chunk = exponent_digits[i : i + 1000]
                exponent = exponent * 10 ** len(chunk) + int(chunk)
            if exponent_text.startswith("-"):
                exponent = -exponent
            unsigned = mantissa.lstrip("+-")
            fraction = len(unsigned.split(".")[1]) if "." in unsigned else 0
            digits = unsigned.replace(".", "").lstrip("0")
            sign = 0 if not digits else -1 if mantissa.startswith("-") else 1
            return sign, digits, exponent + len(digits) - fraction

        a, x, rank_x = parts(left)
        b, y, rank_y = parts(right)
        if a != b:
            return (a > b) - (a < b)
        if not a:
            return 0
        if rank_x != rank_y:
            return ((rank_x > rank_y) - (rank_x < rank_y)) * a
        width = max(len(x), len(y))
        x, y = x.ljust(width, "0"), y.ljust(width, "0")
        return ((x > y) - (x < y)) * a

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "is_decimal_allowed": self.is_decimal_allowed,
                "action_id": self.action_id if self.action_id else None,
                "initial_value": self.initial_value if self.initial_value else None,
                "min_value": self.min_value,
                "max_value": self.max_value,
                "dispatch_action_config": self.dispatch_action_config,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class OverflowMenu(_Control):
    """
    Context menu for additional options (think '...').

    See <https://api.slack.com/reference/block-kit/block-elements#overflow>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        options: a list of
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) objects that will form
            the content of the overflow menu.
        confirm: a `ConfirmationDialogue` object that will be presented when an
            option in the overflow menu is selected.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None,
        options: Option | list[Option],
        confirm: ConfirmationDialogue | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.OVERFLOW_MENU, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.options = coerce_to_list(
            options,
            Option,
            min_size=OVERFLOW_OPTIONS_MIN_ITEMS,
            max_size=OVERFLOW_OPTIONS_MAX_ITEMS,
        )
        self.confirm = confirm

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "options": [option for option in self.options if option is not None]
                if self.options is not None
                else None,
                "confirm": self.confirm,
            }
        )


class PlainTextInput(_Control):
    """
    A plain-text input, similar to the HTML `<input>` tag, creates a field where a user
    can enter freeform data. It can appear as a single-line field or a larger text
    area using the multiline flag.

    See: <https://api.slack.com/reference/block-kit/block-elements#input>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_value: the initial value in the plain-text input when it is loaded.
        multiline: whether to accept multiple lines of input(defaults to false).
        min_length: minimum number of characters to accept as input.
        max_length: maximum number of characters to accept as input.
        dispatch_action_config: a `DispatchActionConfiguration` object that
            determines when during text input the element returns a
            `block_actions` payload.
        focus_on_load: whether or not the input will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_value: str | None = None,
        multiline: bool = False,
        min_length: int | None = None,
        max_length: int | None = None,
        dispatch_action_config: DispatchActionConfiguration | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.PLAIN_TEXT_INPUT, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.multiline = multiline
        self.initial_value = initial_value
        self.min_length = validate_int(
            min_length,
            min_value=PLAIN_TEXT_INPUT_MIN_LENGTH_MIN,
            max_value=PLAIN_TEXT_INPUT_MIN_LENGTH_MAX,
            allow_none=True,
        )
        self.max_length = validate_int(
            max_length,
            min_value=PLAIN_TEXT_INPUT_MAX_LENGTH_MIN,
            max_value=PLAIN_TEXT_INPUT_MAX_LENGTH_MAX,
            allow_none=True,
        )
        if (
            self.min_length is not None
            and self.max_length is not None
            and self.min_length > self.max_length
        ):
            raise RangeError("PlainTextInput.min_length cannot exceed max_length")
        self.dispatch_action_config = dispatch_action_config
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=PLAIN_TEXT_INPUT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "multiline": self.multiline if self.multiline else None,
                "action_id": self.action_id if self.action_id else None,
                "initial_value": self.initial_value if self.initial_value else None,
                "min_length": self.min_length if self.min_length else None,
                "max_length": self.max_length if self.max_length else None,
                "dispatch_action_config": self.dispatch_action_config,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class RadioButtonGroup(_Control):
    """
    A radio button group that allows a user to choose one item from a list of possible options.

    See: <https://api.slack.com/reference/block-kit/block-elements#radio>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        options: a list of
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) objects that will form
            the content of the radio button group.
        initial_option: an
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) object that will be
            initially selected when first presented to the user.
        confirm: a `ConfirmationDialogue` object that will be presented when an
            option in the overflow menu is selected.
        focus_on_load: whether or not the input will be set to autofocus
            within the view object.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None,
        options: list[Option],
        initial_option: Option | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.RADIO_BUTTON_GROUP, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        if (
            len(options) < RADIO_BUTTONS_OPTIONS_MIN_ITEMS
            or len(options) > RADIO_BUTTONS_OPTIONS_MAX_ITEMS
        ):
            raise LengthError(
                "Number of options to RadioButtonGroup must be between 1 and 10 (inclusive)."
            )
        self.options: list[Option] | None = coerce_to_list(options, class_=Option, allow_none=False)
        if initial_option is not None and initial_option not in options:
            raise TypeMismatchError("`initial_option` must be a member of `options`")
        self.initial_option = initial_option
        self.confirm = confirm
        self.focus_on_load = focus_on_load

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "options": self.options,
                "initial_option": self.initial_option,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
            }
        )


class StaticSelectMenu(_Control):
    """
    A simple select menu interactive UI element, with a static list of options passed in when
        defining the element.

    See: <https://api.slack.com/reference/block-kit/block-elements#static_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        options: a list of
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) objects that will form
            the content of the menu (max 100).
        option_groups: a list of
            [`OptionGroups`](/slackblocks/latest/reference/objects/#objects.OptionGroup)
            (max 100). Only one of `options` or `option_groups` can be
            provided.
        initial_option: an
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) object that will be
            initially selected when first presented to the user.
        confirm: a `ConfirmationDialogue` object that will be presented when an
            option in the overflow menu is selected.
        focus_on_load: whether or not the input will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

        show_search_input: show a search box, hide it, or leave unset for Slack’s default.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        options: list[Option] | None = None,
        option_groups: list[OptionGroup] | None = None,
        initial_option: Option | OptionGroup | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
        show_search_input: bool | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.STATIC_SELECT_MENU, disabled=disabled, disabled_reason=disabled_reason
        )
        self.show_search_input = show_search_input
        self._validate_search()
        self.action_id = validate_action_id(action_id, allow_none=True)
        if options and option_groups:
            raise MutualExclusivityError(
                "Cannot set both `options` and `option_groups` parameters."
            )
        self.options: list[Option] | None = coerce_to_list(
            options,
            class_=Option,
            allow_none=True,
            min_size=SELECT_OPTIONS_MIN_ITEMS,
            max_size=SELECT_OPTIONS_MAX_ITEMS,
        )
        self.option_groups: list[OptionGroup] | None = coerce_to_list(
            option_groups,
            class_=OptionGroup,
            allow_none=True,
            min_size=SELECT_OPTION_GROUPS_MIN_ITEMS,
            max_size=SELECT_OPTION_GROUPS_MAX_ITEMS,
        )
        if options and initial_option and not isinstance(initial_option, Option):
            raise TypeMismatchError(
                "If using `options` then `initial_option` must also be of type `Option`, "
                f"not `{type(initial_option)}`."
            )
        if option_groups and initial_option and not isinstance(initial_option, OptionGroup):
            raise TypeMismatchError(
                "If using `option_groups` then `initial_option` must also be of type "
                f"`OptionGroup`, not `{type(initial_option)}`."
            )

        # Check that Option Text is all TextType.PLAINTEXT
        options_to_validate: list[Option] = []
        if self.options:
            options_to_validate = self.options
        if self.option_groups:
            options_to_validate = list(
                chain.from_iterable(option_group.options for option_group in self.option_groups)
            )
        for option in options_to_validate:
            if option.text.text_type == TextType.MARKDOWN:
                raise TypeMismatchError(
                    "Text in Options for StaticSelectMenu can only be of TextType.PLAINTEXT"
                )

        self.initial_option = initial_option
        self.confirm = confirm
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    def _validate_search(self) -> None:
        if self.show_search_input is not None and not isinstance(self.show_search_input, bool):
            raise TypeMismatchError("show_search_input must be a boolean")

    def _resolve(self) -> dict[str, Any]:
        self._validate_search()
        return resolve(
            {
                **self._attributes(),
                "show_search_input": self.show_search_input,
                "action_id": self.action_id,
                "options": self.options if self.options else None,
                "option_groups": self.option_groups if self.option_groups else None,
                "initial_option": self.initial_option,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class ExternalSelectMenu(_Control):
    """
    A select menu interactive UI element, sourced with externally provided options.

    See:
        <https://api.slack.com/slackblocks/latest/reference/block-kit/block-elements#external_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_option: an
            [`Option`](/slackblocks/latest/reference/objects/#objects.Option) object that will be
            initially selected when first presented to the user.
        min_query_length: minimum number of characters entered before the query
            is dispactched (defaults to 3 if not provided).
        confirm: a `ConfirmationDialogue` object that will be presented when an
            option in the overflow menu is selected.
        focus_on_load: whether or not the input will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_option: Option | OptionGroup | None = None,
        min_query_length: int | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.EXTERNAL_SELECT_MENU,
            disabled=disabled,
            disabled_reason=disabled_reason,
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_option = initial_option
        self.min_query_length = validate_int(
            min_query_length, min_value=SELECT_MIN_QUERY_LENGTH_MIN, allow_none=True
        )
        self.confirm = confirm
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_option": self.initial_option,
                "min_query_length": self.min_query_length,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class UserSelectMenu(_Control):
    """
    A select menu interactive UI element, sourced automatically with Slack users from the
        current workspace visible to the current user.

    See: <https://api.slack.com/reference/block-kit/block-elements#users_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_user: the single (string) user ID that will be initially selected
            when first presented to the user.
        confirm: a `ConfirmationDialogue` object that will be presented when an
            option in the overflow menu is selected.
        focus_on_load: whether or not the input will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_user: str | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.USERS_SELECT_MENU, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_user = initial_user
        self.confirm = confirm
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_user": self.initial_user if self.initial_user else None,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class ConversationSelectMenu(_Control):
    """
    A select menu interactive UI element, sourced with a list of public and private channels,
        DMs, and MPIMs visible to the current user.

    See: <https://api.slack.com/reference/block-kit/block-elements#conversations_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_conversation: the single (string) conversation ID that will be initially
            selected when first presented to the user.
        default_to_current_conversation: Pre-populates the select menu with the
            conversation that the user was viewing when they opened the modal
            (defaults to `False`).
        confirm: a `ConfirmationDialogue` object that will be presented when an
            option in the overflow menu is selected.
        response_url_enabled: When set to true, the view_submission payload from the
            menu's parent view will contain a response_url. (This response_url can be
            used for message responses).
        filter: a [`Filter`](/slackblocks/latest/reference/objects/#objects.ConversationFilter)
            object that filters out conversations that don't match the settings
            of the filter.
        focus_on_load: whether or not the input will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_conversation: str | None = None,
        default_to_current_conversation: bool | None = False,
        confirm: ConfirmationDialogue | None = None,
        response_url_enabled: bool | None = False,
        filter: ConversationFilter | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.CONVERSATIONS_SELECT_MENU,
            disabled=disabled,
            disabled_reason=disabled_reason,
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_conversation = initial_conversation
        self.default_to_current_conversation = default_to_current_conversation
        self.confirm = confirm
        self.response_url_enabled = response_url_enabled
        self.filter = filter
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_conversation": self.initial_conversation
                if self.initial_conversation
                else None,
                "default_to_current_conversation": self.default_to_current_conversation
                if self.default_to_current_conversation
                else None,
                "confirm": self.confirm,
                "response_url_enabled": self.response_url_enabled
                if self.response_url_enabled
                else None,
                "filter": self.filter,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class ChannelSelectMenu(_Control):
    """
    A select menu interactive UI element, sourced with a list of public channels visible
        to the current user.

    See: <https://api.slack.com/reference/block-kit/block-elements#channels_select>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_channel: the single (string) user ID that will be initially selected
            when first presented to the user.
        confirm: a `ConfirmationDialogue` object that will be presented when an
            option in the overflow menu is selected.
        response_url_enabled: When set to true, the view_submission payload from the
            menu's parent view will contain a response_url. (This response_url can be
            used for message responses).
        focus_on_load: whether or not the input will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_channel: str | None = None,
        confirm: ConfirmationDialogue | None = None,
        response_url_enabled: bool | None = False,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.CHANNELS_SELECT_MENU,
            disabled=disabled,
            disabled_reason=disabled_reason,
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_channel = initial_channel
        self.confirm = confirm
        self.response_url_enabled = response_url_enabled
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=SELECT_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_channel": self.initial_channel if self.initial_channel else None,
                "confirm": self.confirm,
                "response_url_enabled": self.response_url_enabled
                if self.response_url_enabled
                else None,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class TimePicker(_Control):
    """
    An interactive UI element that allows users to select a time of day.

    See: <https://api.slack.com/reference/block-kit/block-elements#timepicker>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_time:
        confirm: a `ConfirmationDialogue` object that will be presented when
            the input field is used.
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the menu when it's initially rendered.
        timezone: a string in the IANA format, e.g. "America/Chicago".

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_time: str | None = None,
        confirm: ConfirmationDialogue | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        timezone: str | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.TIME_PICKER, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        if initial_time is not None and (
            not isinstance(initial_time, str)
            or not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", initial_time)
        ):
            raise TypeMismatchError("TimePicker.initial_time must have HH:mm 24-hour format")
        self.initial_time = initial_time
        self.confirm = confirm
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            max_length=TIME_PICKER_PLACEHOLDER_MAX_LENGTH,
            force_plaintext=True,
            allow_none=True,
        )
        self.timezone = timezone

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_time": self.initial_time if self.initial_time else None,
                "confirm": self.confirm,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
                "timezone": self.timezone,
            }
        )


class URLInput(_Control):
    """
    An interactive UI element for collecting URL input from users.

    See: <https://api.slack.com/reference/block-kit/block-elements#url>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_value: the text to populate the input field with when it
            is first rendered.
        dispatch_action_config: a `DispatchActionConfiguration` object that
            determines when during text input the element returns a
            `block_actions` payload.
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the input when it's initially rendered.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str | None = None,
        initial_value: str | None = None,
        dispatch_action_config: DispatchActionConfiguration | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.URL_INPUT, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id, allow_none=True)
        self.initial_value = initial_value
        self.dispatch_action_config = dispatch_action_config
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=URL_INPUT_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_value": self.initial_value,
                "dispatch_action_config": self.dispatch_action_config,
                "focus_on_load": self.focus_on_load if self.focus_on_load else None,
                "placeholder": self.placeholder if self.placeholder else None,
            }
        )


class ButtonStyle(Enum):
    """
    Utility class for determining the style of `Buttons` and `WorkflowButtons`.
    """

    DEFAULT = None
    PRIMARY = "primary"
    DANGER = "danger"

    @staticmethod
    def to_button_style(style: ButtonStyle | str | None) -> ButtonStyle:
        if isinstance(style, ButtonStyle):
            return style
        if style is None:
            return ButtonStyle.DEFAULT
        if isinstance(style, str):
            if style in ButtonStyle.__members__:
                return ButtonStyle[style]
            try:
                return ButtonStyle(style)
            except ValueError:
                pass
        raise TypeMismatchError("style must be primary, danger, a ButtonStyle member, or None.")


ButtonStyleLike: TypeAlias = ButtonStyle | str


class WorkflowButton(_Control):
    """
    An interactive component that allows users to run a link trigger with
        customizable inputs.

    See: <https://api.slack.com/reference/block-kit/block-elements#workflow_button>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        text: the text content that will appear in the button.
        workflow: a [`Workflow`](/slackblocks/latest/reference/objects/#objects.Workflow) object
            that contains details about the workflow that will run when the
            button is clicked.
        style: one of `Default`, `Primary`, or `Danger`, determines the
            visual style of the button. Consider using the `ButtonStyle`
            object for this.
        accessibility_label: a string label for longer descriptive text about
            a button element. Used by screen readers (max 75 chars).
        action_id: an identifier so the source of the action can be known (required).
        confirm: an optional confirmation dialog shown before starting the workflow.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        text: TextLike,
        workflow: Workflow | None = None,
        style: ButtonStyleLike | None = ButtonStyle.DEFAULT,
        accessibility_label: str | None = None,
        action_id: str | None = None,
        confirm: ConfirmationDialogue | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        super().__init__(
            type_=ElementType.WORKFLOW_BUTTON, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id)
        self.text = Text.to_text(
            text, force_plaintext=True, max_length=WORKFLOW_BUTTON_TEXT_MAX_LENGTH
        )
        self.workflow = workflow
        self.confirm = validate_type(confirm, ConfirmationDialogue, "confirm", allow_none=True)
        self.style = ButtonStyle.to_button_style(style).value
        self.accessibility_label = validate_string(
            accessibility_label,
            "accessibility_label",
            max_length=WORKFLOW_BUTTON_ACCESSIBILITY_LABEL_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "text": self.text,
                "action_id": self.action_id,
                "workflow": self.workflow,
                "confirm": self.confirm,
                "style": self.style,
                "accessibility_label": self.accessibility_label
                if self.accessibility_label
                else None,
            }
        )


class RichTextInput(_Control):
    """
    Allows users to enter formatted text in a WYSIWYG editor, similar to the Slack
        messaging experience.

    See: <https://api.slack.com/reference/block-kit/block-elements#rich_text_input>.

    Args:
        disabled: set to True to prevent interaction. Omit for Slack's default.
        disabled_reason: optional plain-text explanation (1–150 characters) when disabled is True.
        action_id: an identifier so the source of the action can be known.
        initial_value: a [`RichTextBlock`](/slackblocks/latest/reference/blocks/#blocks.RichTextBlock)
            holding the initial value of the rich text input when it is loaded.
        dispatch_action_config: a `DispatchActionConfiguration` object that
            determines when during text input the element returns a
            `block_actions` payload.
        focus_on_load: whether or not the menu will be set to autofocus
            within the view object.
        placeholder: a plain-text `Text` object (max 150 chars) that shows
            in the menu when it's initially rendered.
        min_lines: the minimum visible height of the input, in lines (1-100).
        max_lines: the maximum visible height of the input, in lines (1-100).

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        action_id: str,
        initial_value: RichTextBlock | None = None,
        dispatch_action_config: DispatchActionConfiguration | None = None,
        focus_on_load: bool = False,
        placeholder: TextLike | None = None,
        min_lines: int | None = None,
        max_lines: int | None = None,
        disabled: bool | None = None,
        disabled_reason: TextLike | None = None,
    ) -> None:
        from .blocks import RichTextBlock

        super().__init__(
            ElementType.RICH_TEXT_INPUT, disabled=disabled, disabled_reason=disabled_reason
        )
        self.action_id = validate_action_id(action_id)
        self.initial_value = validate_type(
            initial_value, RichTextBlock, "initial_value", allow_none=True
        )
        self.min_lines = validate_int(
            min_lines,
            min_value=RICH_TEXT_INPUT_MIN_LINES_MIN,
            max_value=RICH_TEXT_INPUT_MIN_LINES_MAX,
            allow_none=True,
        )
        self.max_lines = validate_int(
            max_lines,
            min_value=RICH_TEXT_INPUT_MAX_LINES_MIN,
            max_value=RICH_TEXT_INPUT_MAX_LINES_MAX,
            allow_none=True,
        )
        self.dispatch_action_config = dispatch_action_config
        self.focus_on_load = focus_on_load
        self.placeholder = Text.to_text(
            placeholder,
            force_plaintext=True,
            max_length=RICH_TEXT_INPUT_PLACEHOLDER_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        # Note: focus_on_load is emitted unconditionally (the check used to be
        # ``if self.focus_on_load is not None``, which is always true given the
        # default of False). Preserving this behaviour to avoid breaking the
        # existing test golden file.
        initial_value = resolve(self.initial_value)
        if self.initial_value is not None and self.initial_value._generated_block_id:
            # A generated block_id carries no meaning inside an initial value.
            del initial_value["block_id"]
        return resolve(
            {
                **self._attributes(),
                "action_id": self.action_id,
                "initial_value": initial_value,
                "dispatch_action_config": self.dispatch_action_config,
                "focus_on_load": self.focus_on_load,
                "placeholder": self.placeholder,
                "min_lines": self.min_lines,
                "max_lines": self.max_lines,
            }
        )
