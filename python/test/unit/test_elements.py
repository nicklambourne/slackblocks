from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from slackblocks.blocks import RichTextBlock
from slackblocks.elements import (
    Button,
    ButtonStyle,
    ChannelMultiSelectMenu,
    ChannelSelectMenu,
    CheckboxGroup,
    ConversationMultiSelectMenu,
    ConversationSelectMenu,
    DatePicker,
    DateTimePicker,
    Element,
    EmailInput,
    ExternalMultiSelectMenu,
    ExternalSelectMenu,
    FeedbackButton,
    FeedbackButtons,
    FileInput,
    IconButton,
    Image,
    NumberInput,
    OverflowMenu,
    PlainTextInput,
    RadioButtonGroup,
    RichTextInput,
    StaticMultiSelectMenu,
    StaticSelectMenu,
    TimePicker,
    URLInput,
    URLSource,
    UserMultiSelectMenu,
    UserSelectMenu,
    WorkflowButton,
)
from slackblocks.errors import (
    InvalidUsageError,
    LengthError,
    MissingRequiredError,
    TypeMismatchError,
)
from slackblocks.objects import (
    ConfirmationDialogue,
    ConversationFilter,
    DispatchActionConfiguration,
    InputParameter,
    Option,
    OptionGroup,
    SlackFile,
    Text,
    TextType,
    Trigger,
    Workflow,
)
from slackblocks.rich_text import RichText, RichTextSection

from .utils import OPTION_A, THREE_OPTIONS, TWO_OPTIONS, fetch_sample

if TYPE_CHECKING:
    from collections.abc import Callable


def test_control_state_revalidates_edits_and_preserves_false() -> None:
    button = Button("Approve", disabled=True, disabled_reason="Pending")
    assert button._resolve()["disabled_reason"] == {"type": "plain_text", "text": "Pending"}
    button.disabled = False
    with pytest.raises(InvalidUsageError):
        button._resolve()
    button.disabled_reason = None
    assert button._resolve()["disabled"] is False
    assert "disabled_reason" not in button._resolve()
    with pytest.raises(TypeMismatchError):
        Button("Approve", disabled=True, disabled_reason=Text("*Pending*", type_=TextType.MARKDOWN))
    with pytest.raises(TypeMismatchError):
        Button("Approve", **{"disabled": 1})  # type: ignore[arg-type]


def test_disabled_reason_revalidates_plain_text_options() -> None:
    reason = Text("Waiting", type_=TextType.PLAINTEXT, emoji=True)
    button = Button("Approve", disabled=True, disabled_reason=reason)
    assert button._resolve()["disabled_reason"]["emoji"] is True
    reason.emoji = "false"  # type: ignore[assignment]
    with pytest.raises(TypeMismatchError, match="emoji"):
        button._resolve()


def test_button_basic() -> None:
    button = Button(text="Click Me", value="click_me", action_id="button")
    assert fetch_sample(path="elements/button_basic.json") == repr(button)


def test_button_link() -> None:
    link_button = Button(text="Link!", url="https://ndl.im/", action_id="button")
    assert fetch_sample(path="elements/button_link.json") == repr(link_button)


def test_button_style() -> None:
    style_button = Button(
        text="Load",
        style=ButtonStyle.PRIMARY,
        value="im_a_style_button",
        action_id="button",
    )
    assert fetch_sample(path="elements/button_style.json") == repr(style_button)


def test_checkbox_basic() -> None:
    checkbox = CheckboxGroup(
        options=TWO_OPTIONS, action_id="and...action", initial_options=OPTION_A
    )
    assert fetch_sample(path="elements/checkbox_basic.json") == repr(checkbox)


def test_checkbox_group_with_no_options_throws() -> None:
    with pytest.raises(LengthError):
        CheckboxGroup(action_id="action", options=[])


def test_checkbox_group_with_more_than_ten_options_throws() -> None:
    with pytest.raises(LengthError):
        CheckboxGroup(
            action_id="action",
            options=[
                Option(text=Text(str(index), type_=TextType.PLAINTEXT), value=str(index))
                for index in range(11)
            ],
        )


def test_datepicker_basic() -> None:
    datepicker = DatePicker(
        action_id="datepicker", initial_date="1970-01-01", placeholder="Pick a date"
    )
    assert fetch_sample(path="elements/date_picker_basic.json") == repr(datepicker)


def test_datepicker_without_initial_date() -> None:
    """Regression test for #135: DatePicker without ``initial_date`` must not
    raise AttributeError on ``_resolve``."""
    from json import dumps

    datepicker = DatePicker(action_id="datepicker")
    resolved = datepicker._resolve()
    dumps(resolved)  # Must not raise.
    assert "initial_date" not in resolved


def test_datepicker_with_confirm_resolves() -> None:
    """Regression test for #135: DatePicker must call ``_resolve()`` on its
    nested ``confirm`` so the result is JSON-serializable."""
    from json import dumps

    datepicker = DatePicker(
        action_id="datepicker",
        confirm=ConfirmationDialogue(
            title=Text("Sure?", type_=TextType.PLAINTEXT),
            text=Text("Pick this date?", type_=TextType.PLAINTEXT),
            confirm=Text("Yes", type_=TextType.PLAINTEXT),
            deny=Text("No", type_=TextType.PLAINTEXT),
        ),
    )
    resolved = datepicker._resolve()
    dumps(resolved)
    assert resolved["confirm"]["title"]["text"] == "Sure?"


def test_datetime_picker_basic() -> None:
    datetime_picker = DateTimePicker(action_id="datetime_picker", initial_datetime=1628633830)
    assert fetch_sample(path="elements/datetime_picker_basic.json") == repr(datetime_picker)


def test_datetime_picker_without_initial_datetime() -> None:
    """Regression test for #136: DateTimePicker without ``initial_datetime``
    must not raise AttributeError on ``_resolve``."""
    from json import dumps

    datetime_picker = DateTimePicker(action_id="datetime_picker")
    resolved = datetime_picker._resolve()
    dumps(resolved)
    assert "initial_date_time" not in resolved


def test_datetime_picker_with_confirm_resolves() -> None:
    """Regression test for #136: DateTimePicker must call ``_resolve()`` on
    its nested ``confirm`` so the result is JSON-serializable."""
    from json import dumps

    datetime_picker = DateTimePicker(
        action_id="datetime_picker",
        confirm=ConfirmationDialogue(
            title=Text("Sure?", type_=TextType.PLAINTEXT),
            text=Text("Pick this datetime?", type_=TextType.PLAINTEXT),
            confirm=Text("Yes", type_=TextType.PLAINTEXT),
            deny=Text("No", type_=TextType.PLAINTEXT),
        ),
    )
    resolved = datetime_picker._resolve()
    dumps(resolved)
    assert resolved["confirm"]["title"]["text"] == "Sure?"


def test_email_input_basic() -> None:
    email_input = EmailInput(action_id="email_input", placeholder="Enter your email")
    assert fetch_sample(path="elements/email_input_basic.json") == repr(email_input)


def test_file_input_basic() -> None:
    file_input = FileInput(
        action_id="file_input_action_id_1",
        filetypes=["jpg", "png"],
        max_files=5,
    )
    assert fetch_sample(path="elements/file_input_basic.json") == repr(file_input)


def test_file_input_is_valid_inside_input_block() -> None:
    from slackblocks import InputBlock

    block = InputBlock(label="Upload files", element=FileInput(action_id="file_input"))
    assert block._resolve()["element"]["type"] == "file_input"


def test_image_basic() -> None:
    image = Image(image_url="https://ndl.im/img/logo.png", alt_text="Logo for ndl.im")
    assert fetch_sample(path="elements/image_basic.json") == repr(image)


@pytest.mark.parametrize(
    ("fixture_id", "slack_file"),
    [
        ("elements/image_slack_file_id.json", SlackFile(url=None, id="F0123ABC456")),
        (
            "elements/image_slack_file_url.json",
            SlackFile(
                url="https://files.slack.com/files-pri/T0123456-F0123456/xyz.png",
                id=None,
            ),
        ),
    ],
)
def test_image_with_slack_file_fixture(fixture_id: str, slack_file: SlackFile) -> None:
    image = Image(alt_text="An incredibly cute kitten.", slack_file=slack_file)
    assert fetch_sample(path=fixture_id) == repr(image)


def test_image_with_slack_file_resolves() -> None:
    """Regression test for #130: Image element must call ``_resolve()`` on
    its nested ``slack_file`` so the result is JSON-serializable."""
    from json import dumps

    image = Image(
        alt_text="alt",
        slack_file=SlackFile(url="https://example.com/img.png", id=None),
    )
    resolved = image._resolve()
    # Should not raise.
    dumps(resolved)
    assert resolved["slack_file"] == {"url": "https://example.com/img.png"}


def test_multi_select_channel() -> None:
    multi_select_channel = ChannelMultiSelectMenu(
        action_id="multi_channels_select",
        placeholder=Text("Select channels", type_=TextType.PLAINTEXT),
    )
    assert fetch_sample(path="elements/multi_select_channel.json") == repr(multi_select_channel)


def test_multi_select_conversation() -> None:
    multi_select_conversation = ConversationMultiSelectMenu(
        action_id="multi_conversations_select",
        placeholder=Text("Select conversations", type_=TextType.PLAINTEXT),
    )
    assert fetch_sample(path="elements/multi_select_conversation.json") == repr(
        multi_select_conversation
    )


def test_multi_select_conversation_initial_conversations_key() -> None:
    """Regression test for #144: ConversationMultiSelectMenu must emit the
    correctly-spelled ``initial_conversations`` JSON key (Slack silently
    ignores the previous typo'd ``intial_conversations``)."""
    multi_select = ConversationMultiSelectMenu(
        action_id="multi_conversations_select",
        initial_conversations=["C123", "C456"],
    )
    resolved = multi_select._resolve()
    assert "initial_conversations" in resolved
    assert resolved["initial_conversations"] == ["C123", "C456"]
    assert "intial_conversations" not in resolved


def test_multi_select_external() -> None:
    multi_select_external = ExternalMultiSelectMenu(
        action_id="multi_external_select",
        placeholder=Text("Select items", type_=TextType.PLAINTEXT),
        min_query_length=3,
    )
    assert fetch_sample(path="elements/multi_select_external.json") == repr(multi_select_external)


def test_multi_select_static() -> None:
    multi_select_static = StaticMultiSelectMenu(
        action_id="multi_static_select",
        placeholder=Text("Select one or more", type_=TextType.PLAINTEXT),
        options=TWO_OPTIONS,
    )
    assert fetch_sample(path="elements/multi_select_static.json") == repr(multi_select_static)


def test_multi_select_static_invalid_option() -> None:
    with pytest.raises(InvalidUsageError):
        StaticMultiSelectMenu(
            action_id="multi_static_select",
            placeholder=Text("Select one or more", type_=TextType.PLAINTEXT),
            options=TWO_OPTIONS + [Option(text=Text("C", type_=TextType.MARKDOWN), value="X")],
        )


def test_multi_select_initial_options_are_not_capped() -> None:
    """Slack's validator accepts more than 100 initial options on both
    static and external multi-selects; no cap is documented."""
    initial = [
        Option(text=Text(f"Option {i}", type_=TextType.PLAINTEXT), value=str(i)) for i in range(101)
    ]
    static = StaticMultiSelectMenu(
        action_id="multi_static_select", options=TWO_OPTIONS, initial_options=initial
    )
    external = ExternalMultiSelectMenu(action_id="multi_external_select", initial_options=initial)
    assert len(static._resolve()["initial_options"]) == 101
    assert len(external._resolve()["initial_options"]) == 101


def test_static_select_menu_without_options_or_groups_does_not_raise() -> None:
    """Regression test for #150: StaticSelectMenu must not raise
    UnboundLocalError when neither ``options`` nor ``option_groups`` is set."""
    menu = StaticSelectMenu(action_id="action", placeholder="Select")
    resolved = menu._resolve()
    assert resolved["type"] == "static_select"


def test_static_multi_select_menu_without_options_or_groups_does_not_raise() -> None:
    """Regression test for #150: StaticMultiSelectMenu must not raise
    UnboundLocalError when ``options`` is None and ``option_groups`` is unset."""
    menu = StaticMultiSelectMenu(action_id="action", placeholder="Select", options=None)
    resolved = menu._resolve()
    assert resolved["type"] == "multi_static_select"


def test_static_multi_select_with_option_groups_validates_text() -> None:
    """Regression test for #148: option_groups flattening must continue to
    visit every option for plaintext validation after the migration from
    sum([list], []) to itertools.chain."""
    valid = StaticMultiSelectMenu(
        action_id="multi_static_select",
        placeholder="Pick",
        options=None,
        option_groups=[
            OptionGroup(label="Group 1", options=TWO_OPTIONS),
            OptionGroup(label="Group 2", options=TWO_OPTIONS),
        ],
    )
    assert "option_groups" in valid._resolve()
    # Markdown-typed option in a later group still raises.
    with pytest.raises(InvalidUsageError):
        StaticMultiSelectMenu(
            action_id="multi_static_select",
            placeholder="Pick",
            options=None,
            option_groups=[
                OptionGroup(label="Group 1", options=TWO_OPTIONS),
                OptionGroup(
                    label="Group 2",
                    options=[Option(text=Text("Bad", type_=TextType.MARKDOWN), value="bad")],
                ),
            ],
        )


def test_multi_select_user() -> None:
    multi_select_user = UserMultiSelectMenu(
        action_id="multi_users_select",
        placeholder=Text("Select one or more users", type_=TextType.PLAINTEXT),
    )
    assert fetch_sample(path="elements/multi_select_user.json") == repr(multi_select_user)


def test_multi_select_user_with_initial_users() -> None:
    multi_select_user = UserMultiSelectMenu(
        action_id="multi_users_select",
        placeholder=Text("Select one or more users", type_=TextType.PLAINTEXT),
        initial_users=["U064B5H1309", "U063JR973UP"],
    )
    assert fetch_sample(path="elements/multi_select_user_with_initial_users.json") == repr(
        multi_select_user
    )


def test_number_input_basic() -> None:
    number_input = NumberInput(action_id="number_input", is_decimal_allowed=False)
    assert fetch_sample(path="elements/number_input_basic.json") == repr(number_input)


def test_number_input_zero_min_value_emitted() -> None:
    """Regression test for #146: NumberInput must emit ``min_value=0`` and
    ``max_value=0`` (legitimate constraints), not silently drop them."""
    number_input = NumberInput(
        is_decimal_allowed=False,
        action_id="number_input",
        min_value=0,
        max_value=0,
    )
    resolved = number_input._resolve()
    assert resolved["min_value"] == "0"
    assert resolved["max_value"] == "0"


def test_number_input_min_greater_than_max_error_message() -> None:
    """Regression test for #146: cross-validation error message must include
    both min_value and max_value (previously interpolated min_value twice)."""
    with pytest.raises(InvalidUsageError) as excinfo:
        NumberInput(
            is_decimal_allowed=False,
            action_id="number_input",
            min_value=10,
            max_value=5,
        )
    msg = str(excinfo.value)
    assert "10" in msg and "5" in msg


def test_overflow_menu_basic() -> None:
    overflow_menu = OverflowMenu(options=THREE_OPTIONS, action_id="overflow")
    assert fetch_sample(path="elements/overflow_menu_basic.json") == repr(overflow_menu)


def test_plaintext_input_menu_basic() -> None:
    plaintext_input = PlainTextInput(
        action_id="plaintext_input", placeholder="Enter your plain text"
    )
    assert fetch_sample(path="elements/plaintext_input_basic.json") == repr(plaintext_input)


def test_radio_button_group_basic() -> None:
    radio_button_group = RadioButtonGroup(
        action_id="radio_buttons", initial_option=OPTION_A, options=THREE_OPTIONS
    )
    assert fetch_sample(path="elements/radio_button_group_basic.json") == repr(radio_button_group)


def test_select_menu_channel() -> None:
    select_menu_channel = ChannelSelectMenu(
        action_id="channels_select", placeholder="Select a channel"
    )
    assert fetch_sample(path="elements/select_menu_channel.json") == repr(select_menu_channel)


def test_select_menu_conversation() -> None:
    select_menu_conversation = ConversationSelectMenu(
        action_id="conversations_select", placeholder="Select one conversation"
    )
    assert fetch_sample(path="elements/select_menu_conversation.json") == repr(
        select_menu_conversation
    )


def test_conversation_select_menu_with_filter_resolves() -> None:
    """Regression test for #140: ConversationSelectMenu must call
    ``_resolve()`` on its nested ``filter`` so the result is JSON-serializable."""
    from json import dumps

    select_menu = ConversationSelectMenu(
        action_id="conversations_select",
        placeholder="Pick a conversation",
        filter=ConversationFilter(include=["public"], exclude_bot_users=True),
    )
    resolved = select_menu._resolve()
    dumps(resolved)
    assert resolved["filter"] == {
        "include": ["public"],
        "exclude_bot_users": True,
    }


def test_select_menu_external() -> None:
    select_menu_external = ExternalSelectMenu(
        action_id="external_select", placeholder="Select one item", min_query_length=4
    )
    assert fetch_sample(path="elements/select_menu_external.json") == repr(select_menu_external)


def test_select_menu_static() -> None:
    select_menu_static = StaticSelectMenu(
        action_id="static_select", placeholder="Select one item", options=THREE_OPTIONS
    )
    assert fetch_sample(path="elements/select_menu_static.json") == repr(select_menu_static)


def test_select_menu_static_invalid_option() -> None:
    with pytest.raises(InvalidUsageError):
        StaticSelectMenu(
            action_id="static_select",
            placeholder="Select one item",
            options=THREE_OPTIONS + [Option(text=Text("C", type_=TextType.MARKDOWN), value="X")],
        )


def test_select_menu_user() -> None:
    select_menu_user = UserSelectMenu(action_id="users_select", placeholder="Select one user")
    assert fetch_sample(path="elements/select_menu_user.json") == repr(select_menu_user)


def test_timepicker_basic() -> None:
    timepicker = TimePicker(
        timezone="Australia/Sydney",
        action_id="timepicker",
        initial_time="12:00",
        placeholder="Select your time",
    )
    assert fetch_sample(path="elements/timepicker_basic.json") == repr(timepicker)


def test_timepicker_with_confirm_resolves() -> None:
    """Regression test for #134: TimePicker must call ``_resolve()`` on its
    nested ``confirm`` so the result is JSON-serializable."""
    from json import dumps

    timepicker = TimePicker(
        action_id="timepicker",
        confirm=ConfirmationDialogue(
            title=Text("Sure?", type_=TextType.PLAINTEXT),
            text=Text("Pick a time?", type_=TextType.PLAINTEXT),
            confirm=Text("Yes", type_=TextType.PLAINTEXT),
            deny=Text("No", type_=TextType.PLAINTEXT),
        ),
    )
    resolved = timepicker._resolve()
    dumps(resolved)  # Must not raise.
    assert resolved["confirm"]["title"]["text"] == "Sure?"


def test_url_input_basic() -> None:
    url_input = URLInput(action_id="url_text_input")
    assert fetch_sample(path="elements/url_input_basic.json") == repr(url_input)


def test_url_input_with_placeholder_resolves() -> None:
    """Regression test for #132: URLInput must call ``_resolve()`` on its
    nested ``placeholder`` so the result is JSON-serializable."""
    from json import dumps

    url_input = URLInput(action_id="url_text_input", placeholder="Enter a URL")
    resolved = url_input._resolve()
    dumps(resolved)  # Must not raise.
    assert resolved["placeholder"] == {"type": "plain_text", "text": "Enter a URL"}


def test_workflow_button_basic() -> None:
    workflow_button = WorkflowButton(
        text=Text("Run Your Workflow", type_=TextType.PLAINTEXT),
        action_id="run_workflow",
        workflow=Workflow(
            trigger=Trigger(
                url="https://slack.com/shortcuts/Ft012KXZK1MZ/8831723c452aac3e87c6d3219bebd44c",
                customizable_input_parameters=[
                    InputParameter(
                        name="name_a",
                        value="value_a",
                    ),
                    InputParameter(
                        name="name_b",
                        value="value_b",
                    ),
                ],
            )
        ),
    )
    assert fetch_sample(path="elements/workflow_button_basic.json") == repr(workflow_button)


def test_rich_text_input_basic() -> None:
    assert fetch_sample(path="elements/rich_text_input_basic.json") == repr(
        RichTextInput(
            action_id="action_id",
            initial_value=RichTextBlock(RichTextSection(RichText("I'm rich"))),
            focus_on_load=False,
            placeholder="Hello",
        )
    )


def test_rich_text_input_initial_value_keeps_an_explicit_block_id() -> None:
    initial_value = RichTextBlock(RichTextSection(RichText("Hi")), block_id="initial")
    resolved = RichTextInput(action_id="rt", initial_value=initial_value)._resolve()
    assert resolved["initial_value"]["block_id"] == "initial"


def test_rich_text_input_initial_value_must_be_a_rich_text_block() -> None:
    with pytest.raises(TypeMismatchError):
        RichTextInput(action_id="rt", initial_value=RichText("Hi"))  # type: ignore[arg-type]


def test_rich_text_input_dispatch_action_config_resolves() -> None:
    """Regression test for #142: RichTextInput must call ``_resolve()`` on
    its nested ``dispatch_action_config`` and coerce a ``placeholder`` string
    to a ``Text`` object so the result is JSON-serializable."""
    from json import dumps

    rich_text_input = RichTextInput(
        action_id="rt",
        placeholder="Type something",
        dispatch_action_config=DispatchActionConfiguration(trigger_actions_on=["on_enter_pressed"]),
    )
    resolved = rich_text_input._resolve()
    dumps(resolved)
    assert resolved["dispatch_action_config"] == {"trigger_actions_on": ["on_enter_pressed"]}
    assert resolved["placeholder"] == {"type": "plain_text", "text": "Type something"}


def test_feedback_buttons_positive_button_must_be_a_feedback_button() -> None:
    with pytest.raises(TypeMismatchError):
        FeedbackButtons(
            positive_button="yay",
            negative_button=FeedbackButton("Bad", "negative_feedback"),
        )


def test_feedback_buttons_negative_button_must_be_a_feedback_button() -> None:
    with pytest.raises(TypeMismatchError):
        FeedbackButtons(
            positive_button=FeedbackButton("Good", "positive_feedback"),
            negative_button="nay",
        )


def test_icon_button_confirm_must_be_a_confirmation_dialogue() -> None:
    with pytest.raises(TypeMismatchError):
        IconButton("Delete", confirm="are you sure?")


def test_url_source_url_has_no_length_limits() -> None:
    assert URLSource("", "empty").url == ""
    long_url = "https://ndl.im/" + "x" * 30000
    assert URLSource(long_url, "long").url == long_url


@pytest.mark.parametrize(
    "build",
    [
        lambda: Button(text="Click"),
        lambda: CheckboxGroup(action_id=None, options=TWO_OPTIONS),
        lambda: DatePicker(),
        lambda: DateTimePicker(),
        lambda: EmailInput(),
        lambda: FileInput(),
        lambda: StaticMultiSelectMenu(action_id=None, options=TWO_OPTIONS),
        lambda: ExternalMultiSelectMenu(),
        lambda: UserMultiSelectMenu(),
        lambda: ConversationMultiSelectMenu(),
        lambda: ChannelMultiSelectMenu(),
        lambda: NumberInput(is_decimal_allowed=False),
        lambda: OverflowMenu(action_id=None, options=TWO_OPTIONS),
        lambda: PlainTextInput(),
        lambda: RadioButtonGroup(action_id=None, options=TWO_OPTIONS),
        lambda: StaticSelectMenu(options=TWO_OPTIONS),
        lambda: ExternalSelectMenu(),
        lambda: UserSelectMenu(),
        lambda: ConversationSelectMenu(),
        lambda: ChannelSelectMenu(),
        lambda: TimePicker(),
        lambda: URLInput(),
    ],
)
def test_action_id_is_optional_and_omitted_when_unset(build: Callable[[], Element]) -> None:
    assert "action_id" not in build()._resolve()


def test_optional_action_id_keeps_its_length_limit() -> None:
    with pytest.raises(LengthError):
        Button(text="Click", action_id="a" * 256)


def test_rich_text_input_still_requires_action_id() -> None:
    with pytest.raises(MissingRequiredError):
        RichTextInput(action_id=None)  # type: ignore[arg-type]
