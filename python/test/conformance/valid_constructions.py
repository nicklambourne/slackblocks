"""Registry mapping every valid-fixture ID in ``spec/manifest.json`` to a
construction of that fixture through the public ``slackblocks`` API.

The conformance suite parametrises over the manifest and asserts that the
JSON rendered by each construction here is semantically identical to the
fixture on disk. A manifest entry without a registered construction fails
the suite, as does a construction that renders different JSON.

The constructions are ported from the unit tests that originally pinned each
fixture (see ``test/unit`` and ``test/integration``).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from slackblocks import (
    ActionsBlock,
    AlertBlock,
    AreaChart,
    Attachment,
    AuthProviderBlock,
    AxisConfig,
    BarChart,
    Button,
    CardBlock,
    CarouselBlock,
    ChannelMultiSelectMenu,
    ChannelSelectMenu,
    ChartSegment,
    CheckboxGroup,
    Color,
    ColumnSettings,
    ConfirmationDialogue,
    ContainerBlock,
    ContextActionsBlock,
    ContextBlock,
    ConversationFilter,
    ConversationMultiSelectMenu,
    ConversationSelectMenu,
    DataPoint,
    DataSeries,
    DataTableBlock,
    DataVisualizationBlock,
    DatePicker,
    DateTimePicker,
    DispatchActionConfiguration,
    DividerBlock,
    EmailInput,
    ExternalMultiSelectMenu,
    ExternalSelectMenu,
    FeedbackButton,
    FeedbackButtons,
    FileBlock,
    FileInput,
    HeaderBlock,
    HomeTabView,
    IconButton,
    Image,
    ImageBlock,
    InputBlock,
    InputParameter,
    LayoutBlock,
    LayoutItem,
    LayoutRow,
    LineChart,
    MarkdownBlock,
    Message,
    MessageResponse,
    Modal,
    NumberInput,
    Option,
    OptionGroup,
    OverflowMenu,
    PieChart,
    PlainText,
    PlainTextInput,
    PlanBlock,
    RadioButtonGroup,
    RawNumber,
    RawText,
    ResponseType,
    RichTextBlock,
    RichTextInput,
    SectionBlock,
    SlackFile,
    SlackIcon,
    StaticMultiSelectMenu,
    StaticSelectMenu,
    TableBlock,
    TaskCardBlock,
    Text,
    TextType,
    TimePicker,
    Trigger,
    URLInput,
    URLSource,
    UserMultiSelectMenu,
    UserSelectMenu,
    VideoBlock,
    WebhookMessage,
    Workflow,
    WorkflowButton,
)
from slackblocks.elements import ButtonStyle
from slackblocks.rich_text import (
    ExternalCitationDetails,
    FileCitationDetails,
    ListType,
    MemoryCitationDetails,
    MessageCitationDetails,
    RichText,
    RichTextCanvasMessageUnfurl,
    RichTextChannel,
    RichTextCitation,
    RichTextCodeBlock,
    RichTextColor,
    RichTextDate,
    RichTextEmoji,
    RichTextFile,
    RichTextLink,
    RichTextList,
    RichTextQuote,
    RichTextSection,
    RichTextUser,
    RichTextUserGroup,
    WebCitationDetails,
)

if TYPE_CHECKING:
    from collections.abc import Callable


def _option(label: str) -> Option:
    return Option(text=Text(label, type_=TextType.PLAINTEXT), value=label)


def _two_options() -> list[Option]:
    return [_option("A"), _option("B")]


def _three_options() -> list[Option]:
    return [_option("A"), _option("B"), _option("C")]


def _input_parameters() -> list[InputParameter]:
    return [InputParameter(name="A", value="A"), InputParameter(name="B", value="B")]


def _trigger() -> Trigger:
    return Trigger(
        url="https://slack.com/shortcuts/Ft012KXZK1MZ/8831723c452aac3e87c6d3219bebd44c",
        customizable_input_parameters=_input_parameters(),
    )


def _task_output(text: str, block_id: str) -> RichTextBlock:
    return RichTextBlock(RichTextSection(RichText(text)), block_id=block_id)


def _radio_button_group() -> RadioButtonGroup:
    options = _three_options()
    return RadioButtonGroup(action_id="radio_buttons", initial_option=options[0], options=options)


def _compound_message() -> Message:
    block_1 = SectionBlock("Block, One", block_id="fake_block1")
    block_2 = SectionBlock("Block, Two", block_id="fake_block2")
    block_3 = ImageBlock(
        title=" ",
        image_url="http://bit.ly/slack-block-test-image",
        alt_text="crash",
        block_id="fake_block3",
    )
    return Message(
        channel="#slackblocks",
        blocks=[block_1, block_3],
        attachments=[
            Attachment(blocks=block_1, color=Color.PURPLE),
            Attachment(blocks=[block_2, block_3], color=Color.YELLOW),
        ],
    )


def _rich_text_list(style: ListType, **arguments: int) -> Callable[[], RichTextList]:
    words = ["Oh", "Hi", "Mark"] if style is ListType.BULLET else ["Oh", "Hi"]
    return lambda: RichTextList(
        elements=[RichTextSection(elements=[RichText(text=word)]) for word in words],
        style=style,
        **arguments,
    )


CONSTRUCTIONS: dict[str, Callable[[], object]] = {
    "attachments/attachment_multi_block": lambda: Attachment(
        blocks=[
            SectionBlock("I like pretty colours", block_id="fake_block_id_0"),
            SectionBlock("I don't like pretty colours", block_id="fake_block_id_1"),
        ],
        color=Color.PURPLE,
    ),
    "attachments/attachment_simple": lambda: Attachment(
        blocks=SectionBlock("I like pretty colours", block_id="fake_block_id"),
        color=Color.BLACK,
        fallback="Colours preference",
    ),
    "blocks/actions_block_checkboxes": lambda: ActionsBlock(
        block_id="fake_block_id",
        elements=CheckboxGroup(
            action_id="actionId-0",
            options=[
                Option(text="*a*", value="a", description="*a*"),
                Option(text="*b*", value="b", description="*b*"),
                Option(text="*c*", value="c", description="*c*"),
            ],
        ),
    ),
    "blocks/alert_block": lambda: AlertBlock(
        "The work is mysterious and important.",
        level="info",
        block_id="fake_block_id",
    ),
    "blocks/card_block": lambda: CardBlock(
        block_id="fake_block_id",
        hero_image=Image(
            image_url="https://picsum.photos/400/300",
            alt_text="Sample hero image",
        ),
        title="Lumon Industries",
        subtitle="Committed to work-life balance",
        body="Please enjoy each card equally.",
        actions=Button(text="Action Button", action_id="button_action"),
        slack_icon=SlackIcon("bot"),
        subtext="A card assembled by slackblocks.",
    ),
    "blocks/carousel_block": lambda: CarouselBlock(
        block_id="fake_block_id",
        elements=[
            CardBlock(title="First result", block_id="card_1"),
            CardBlock(title="Second result", block_id="card_2"),
        ],
    ),
    "blocks/container_block": lambda: ContainerBlock(
        block_id="fake_block_id",
        title="Deployment summary",
        subtitle="Production is healthy",
        child_blocks=[SectionBlock("All systems operational.", block_id="child_1")],
        has_header_divider=True,
    ),
    "blocks/context_actions_feedback_buttons": lambda: ContextActionsBlock(
        block_id="fake_block_id",
        elements=[
            FeedbackButtons(
                action_id="feedback_buttons_1",
                positive_button=FeedbackButton(
                    "Good",
                    "positive_feedback",
                    "Mark this response as good",
                ),
                negative_button=FeedbackButton(
                    "Bad",
                    "negative_feedback",
                    "Mark this response as bad",
                ),
            )
        ],
    ),
    "blocks/context_actions_icon_button": lambda: ContextActionsBlock(
        block_id="fake_block_id",
        elements=[
            IconButton(
                text="Delete",
                action_id="delete_button",
                value="delete_item",
            )
        ],
    ),
    "blocks/context_block_text_only": lambda: ContextBlock(
        elements=[Text("Hello, world!")], block_id="fake_block_id"
    ),
    "blocks/data_table_block": lambda: DataTableBlock(
        block_id="fake_block_id",
        rows=[
            [RawText("Name"), RawText("Score")],
            [RawText("Alice"), RawNumber(42, "42")],
        ],
        caption="Team scores",
    ),
    "blocks/data_visualization_area": lambda: DataVisualizationBlock(
        block_id="fake_block_id",
        title="Daily Active Users",
        chart=AreaChart(
            [
                DataSeries(
                    "Free Tier",
                    [DataPoint("Mon", 12000), DataPoint("Tue", 13500)],
                )
            ],
            AxisConfig(["Mon", "Tue"], x_label="Day", y_label="Users"),
        ),
    ),
    "blocks/data_visualization_bar": lambda: DataVisualizationBlock(
        block_id="fake_block_id",
        title="Pies by Tastiness",
        chart=BarChart(
            [
                DataSeries(
                    "Pies",
                    [DataPoint("Pumpkin", 70), DataPoint("Blueberry", 90)],
                )
            ],
            AxisConfig(
                ["Pumpkin", "Blueberry"],
                x_label="Pies",
                y_label="Tastiness",
            ),
        ),
    ),
    "blocks/data_visualization_line": lambda: DataVisualizationBlock(
        block_id="fake_block_id",
        title="Weekly Paper Sales",
        chart=LineChart(
            [
                DataSeries(
                    "Website",
                    [DataPoint("Week 1", 32000), DataPoint("Week 2", 35000)],
                ),
                DataSeries(
                    "In-store",
                    [DataPoint("Week 1", 28000), DataPoint("Week 2", 31000)],
                ),
            ],
            AxisConfig(
                ["Week 1", "Week 2"],
                x_label="Week",
                y_label="Paper Sales (USD)",
            ),
        ),
    ),
    "blocks/data_visualization_pie": lambda: DataVisualizationBlock(
        block_id="fake_block_id",
        title="My Favorite Candy Bars",
        chart=PieChart(
            [
                ChartSegment("Kit Kat", 45),
                ChartSegment("Twix", 28),
                ChartSegment("Crunch", 18),
                ChartSegment("Milky Way", 9),
            ]
        ),
    ),
    "blocks/divider_block_only": lambda: DividerBlock(block_id="fake_block_id"),
    "blocks/file_block_only": lambda: FileBlock(
        external_id="external_id", block_id="fake_block_id"
    ),
    "blocks/header_block_emoji_at_limit": lambda: HeaderBlock(
        text="\U0001f600" * 150, block_id="fake_block_id"
    ),
    "blocks/header_block_only": lambda: HeaderBlock(text="AloHa!", block_id="fake_block_id"),
    "blocks/header_block_text_at_limit": lambda: HeaderBlock(
        text="x" * 150, block_id="fake_block_id"
    ),
    "blocks/image_block_only": lambda: ImageBlock(
        image_url="https://api.slack.com/img/blocks/bkb_template_images/beagle.png",
        alt_text="image1",
        title="image1",
        block_id="fake_block_id",
    ),
    "blocks/image_block_slack_file": lambda: ImageBlock(
        slack_file=SlackFile(
            url="https://files.slack.com/files-pri/T0123456-F0123ABC456/kitten.png", id=None
        ),
        alt_text="An incredibly cute kitten.",
        block_id="fake_block_id",
    ),
    "blocks/input_block_only": lambda: InputBlock(
        label=Text("Label", type_=TextType.PLAINTEXT, emoji=True),
        hint=Text("Hint", type_=TextType.PLAINTEXT, emoji=True),
        element=PlainTextInput(action_id="action"),
        block_id="fake_block_id",
        optional=True,
    ),
    "blocks/markdown_block_basic": lambda: MarkdownBlock(
        text="**Hello**, _world_!", block_id="fake_block_id"
    ),
    "blocks/markdown_empty": lambda: MarkdownBlock(text="", block_id="fake_block_id"),
    "blocks/plan_block": lambda: PlanBlock(
        block_id="fake_block_id",
        title="Thinking completed",
        tasks=[
            TaskCardBlock(
                task_id="call_001",
                title="Fetched user profile information",
                status="complete",
                output=_task_output("Profile data loaded", "plan_output"),
            ),
            TaskCardBlock(
                task_id="call_002",
                title="Checked user permissions",
                status="pending",
            ),
        ],
    ),
    "blocks/rich_text_block_basic": lambda: RichTextBlock(
        RichTextSection(
            [
                RichText(
                    "You 'bout to witness hip-hop in its most purest",
                    bold=True,
                ),
                RichText(
                    "Most rawest form, flow almost flawless",
                    strike=True,
                ),
                RichText(
                    "Most hardest, most honest known artist",
                    italic=True,
                ),
            ]
        ),
        block_id="fake_block_id",
    ),
    "blocks/section_block_both_text_and_fields": lambda: SectionBlock(
        text="Hello",
        block_id="fake_block_id",
        fields=[
            Text("Are you", type_=TextType.MARKDOWN),
            Text("There?", type_=TextType.PLAINTEXT, emoji=True),
        ],
    ),
    "blocks/section_block_empty_text_field_value": lambda: SectionBlock(
        block_id="fake_block_id",
        fields=[
            Text("Highly", type_=TextType.MARKDOWN),
            Text("Strung", type_=TextType.PLAINTEXT, emoji=True),
        ],
    ),
    "blocks/section_block_fields": lambda: SectionBlock(
        "Test:",
        fields=[Text(text="foo", type_=TextType.PLAINTEXT), Text(text="bar")],
        block_id="fake_block_id",
    ),
    "blocks/section_block_single_field_value_coercion": lambda: SectionBlock(
        block_id="fake_block_id",
        fields="Lowly",
    ),
    "blocks/section_block_text_only": lambda: SectionBlock(
        "Hello, world!", block_id="fake_block_id"
    ),
    "blocks/table_block": lambda: TableBlock(
        block_id="fake_block_id",
        column_settings=[
            ColumnSettings(is_wrapped=True),
            ColumnSettings(align="right"),
        ],
        rows=[
            [
                RawText(text="Header A"),
                RawText(text="Header B"),
            ],
            [
                RawText(text="Data 1A"),
                RichTextSection(elements=RichTextLink(url="https://slack.com", text="Data 1B")),
            ],
            [
                RawText(text="Data 2A"),
                RichTextSection(elements=RichTextLink(url="https://slack.com", text="Data 2B")),
            ],
        ],
    ),
    "blocks/table_sparse_defaults": lambda: TableBlock(
        rows=[[RawText("Defaults")]], column_settings=[None] * 20, block_id="fake_block_id"
    ),
    "blocks/table_numeric": lambda: TableBlock(
        block_id="fake_block_id",
        rows=[
            [RawText("Count"), RawNumber(42, "42 items"), RawNumber(0, "0")],
            [RawNumber(3, "Three")],
        ],
        column_settings=[None, ColumnSettings(align="right"), None],
    ),
    "blocks/table_text_at_limit": lambda: TableBlock(
        block_id="fake_block_id", rows=[[RawNumber(1, "😀" * 10000)]]
    ),
    "messages/message_table_total_at_limit": lambda: Message(
        channel="C123",
        blocks=[
            TableBlock(block_id="fake_block_id", rows=[[RawText("😀" * 5000)]]),
            TableBlock(block_id="fake_block_id", rows=[[RawNumber(1, "😀" * 5000)]]),
        ],
    ),
    "blocks/table_ragged_rows": lambda: TableBlock(
        block_id="fake_block_id",
        rows=[
            [RawText(text="Header A"), RawText(text="Header B")],
            [RawText(text="Only one cell")],
        ],
    ),
    "blocks/task_card_block": lambda: TaskCardBlock(
        block_id="fake_block_id",
        task_id="task_1",
        title="Fetching weather data",
        output=_task_output("Found weather data for Chicago from 2 sources", "task_output"),
        sources=[
            URLSource("https://weather.com/", "weather.com"),
            URLSource("https://www.accuweather.com/", "accuweather.com"),
        ],
        status="in_progress",
    ),
    "blocks/video_block_basic": lambda: VideoBlock(
        alt_text="alt",
        thumbnail_url="https://example.com/t.png",
        title="Title",
        video_url="https://example.com/v.mp4",
        block_id="b1",
    ),
    "blocks/video_block_full": lambda: VideoBlock(
        alt_text="How to use Slack",
        thumbnail_url="https://example.com/thumb.png",
        title="Getting Started",
        video_url="https://example.com/video.mp4",
        author_name="Slack",
        description="A short intro",
        provider_icon_url="https://example.com/icon.png",
        provider_name="YouTube",
        title_url="https://example.com",
        block_id="video_1",
    ),
    "elements/button_agent_prompt": lambda: Button(
        text="Summarize", agent_prompt="Summarize this incident."
    ),
    "elements/button_agent_prompt_display": lambda: Button(
        text="Summarize",
        action_id="summarize",
        agent_prompt="Summarize this incident.",
        agent_prompt_display="x" * 80,
    ),
    "elements/button_agent_prompt_at_limit": lambda: Button(
        text="Summarize", agent_prompt="😀" * 4000
    ),
    "elements/button_agent_prompt_empty": lambda: Button(
        text="Summarize", agent_prompt="", agent_prompt_display=""
    ),
    "elements/button_enabled": lambda: Button(text="Approve", disabled=False),
    "elements/button_disabled": lambda: Button(text="Approve", disabled=True),
    "elements/button_disabled_reason": lambda: Button(
        text="Approve", disabled=True, disabled_reason="Pending"
    ),
    "elements/button_disabled_at_limit": lambda: Button(
        text="Approve", disabled=True, disabled_reason="😀" * 150
    ),
    "elements/select_search_false": lambda: StaticSelectMenu(
        options=[Option(PlainText("A"), "a")], show_search_input=False
    ),
    "elements/select_search_true": lambda: StaticSelectMenu(
        options=[Option(PlainText("A"), "a")], show_search_input=True
    ),
    "blocks/plan_task_sources": lambda: PlanBlock(
        title="Plan",
        tasks=[
            TaskCardBlock(
                task_id="read",
                title="Read",
                status="complete",
                icon=SlackIcon("book"),
                hide_title=True,
                sources=[URLSource("https://docs.slack.dev/", "Docs")],
            )
        ],
        block_id="plan",
    ),
    "blocks/task_icon": lambda: TaskCardBlock(
        task_id="read",
        title="Read",
        status="complete",
        icon=SlackIcon("book"),
        hide_title=False,
        sources=[URLSource("https://docs.slack.dev/", "Docs")],
        block_id="task",
    ),
    "rich_text/text_content_style": lambda: RichText(
        "Sample", underline=True, highlight=True, client_highlight=False, unlink=False, code=False
    ),
    "rich_text/link_content_style": lambda: RichTextLink(
        "https://example.com",
        underline=True,
        highlight=True,
        client_highlight=False,
        unlink=False,
        code=False,
    ),
    "rich_text/citation_file_minimal": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=FileCitationDetails(file_id="F12345678"),
    ),
    "rich_text/citation_file_full": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=FileCitationDetails(file_id="F12345678", descriptor="Brief"),
        index=0,
        from_llm=False,
        is_slack_url=False,
    ),
    "rich_text/citation_external_minimal": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=ExternalCitationDetails(
            app_name="Docs", app_icon_url="https://example.com/icon.png"
        ),
    ),
    "rich_text/citation_external_full": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=ExternalCitationDetails(
            app_name="Docs", app_icon_url="https://example.com/icon.png"
        ),
        index=1,
        from_llm=False,
        is_slack_url=False,
    ),
    "rich_text/citation_web_minimal": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=WebCitationDetails(display_name="Slack"),
    ),
    "rich_text/citation_web_full": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=WebCitationDetails(display_name="Slack", title="Guide", snippet="Read the guide"),
        index=1.5,
        from_llm=False,
        is_slack_url=False,
    ),
    "rich_text/citation_message_minimal": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=MessageCitationDetails(channel="C12345678", message_ts="1701000042.010000"),
    ),
    "rich_text/citation_message_full": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=MessageCitationDetails(channel="C12345678", message_ts="1701000042.010000"),
        index=-1,
        from_llm=False,
        is_slack_url=True,
    ),
    "rich_text/citation_memory_minimal": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=MemoryCitationDetails(memory_id="M12345678"),
    ),
    "rich_text/citation_memory_full": lambda: RichTextCitation(
        url="https://docs.slack.dev/",
        text="Developer documentation",
        details=MemoryCitationDetails(memory_id="M12345678"),
        index=2,
        from_llm=False,
        is_slack_url=False,
    ),
    "blocks/alert_plain_text_limit": lambda: AlertBlock(
        PlainText("😀" * 200), level="info", block_id="a" * 255
    ),
    "elements/button_basic": lambda: Button(text="Click Me", value="click_me", action_id="button"),
    "elements/button_link": lambda: Button(text="Link!", url="https://ndl.im/", action_id="button"),
    "elements/button_style": lambda: Button(
        text="Load",
        style=ButtonStyle.PRIMARY,
        value="im_a_style_button",
        action_id="button",
    ),
    "elements/button_text_at_limit": lambda: Button(text="x" * 75, action_id="button"),
    "elements/button_without_action_id": lambda: Button(text="Click Me", value="click_me"),
    "elements/checkbox_basic": lambda: CheckboxGroup(
        options=_two_options(), action_id="and...action", initial_options=_option("A")
    ),
    "elements/date_picker_basic": lambda: DatePicker(
        action_id="datepicker", initial_date="1970-01-01", placeholder="Pick a date"
    ),
    "elements/datetime_picker_basic": lambda: DateTimePicker(
        action_id="datetime_picker", initial_datetime=1628633830
    ),
    "elements/email_input_basic": lambda: EmailInput(
        action_id="email_input", placeholder="Enter your email"
    ),
    "elements/file_input_basic": lambda: FileInput(
        action_id="file_input_action_id_1",
        filetypes=["jpg", "png"],
        max_files=5,
    ),
    "elements/image_basic": lambda: Image(
        image_url="https://ndl.im/img/logo.png", alt_text="Logo for ndl.im"
    ),
    "elements/image_slack_file_id": lambda: Image(
        alt_text="An incredibly cute kitten.",
        slack_file=SlackFile(url=None, id="F0123ABC456"),
    ),
    "elements/image_slack_file_url": lambda: Image(
        alt_text="An incredibly cute kitten.",
        slack_file=SlackFile(
            url="https://files.slack.com/files-pri/T0123456-F0123456/xyz.png",
            id=None,
        ),
    ),
    "elements/multi_select_channel": lambda: ChannelMultiSelectMenu(
        action_id="multi_channels_select",
        placeholder=Text("Select channels", type_=TextType.PLAINTEXT),
    ),
    "elements/multi_select_conversation": lambda: ConversationMultiSelectMenu(
        action_id="multi_conversations_select",
        placeholder=Text("Select conversations", type_=TextType.PLAINTEXT),
    ),
    "elements/multi_select_external": lambda: ExternalMultiSelectMenu(
        action_id="multi_external_select",
        placeholder=Text("Select items", type_=TextType.PLAINTEXT),
        min_query_length=3,
    ),
    "elements/multi_select_static": lambda: StaticMultiSelectMenu(
        action_id="multi_static_select",
        placeholder=Text("Select one or more", type_=TextType.PLAINTEXT),
        options=_two_options(),
    ),
    "elements/multi_select_user": lambda: UserMultiSelectMenu(
        action_id="multi_users_select",
        placeholder=Text("Select one or more users", type_=TextType.PLAINTEXT),
    ),
    "elements/multi_select_user_with_initial_users": lambda: UserMultiSelectMenu(
        action_id="multi_users_select",
        placeholder=Text("Select one or more users", type_=TextType.PLAINTEXT),
        initial_users=["U064B5H1309", "U063JR973UP"],
    ),
    "elements/number_input_scientific_bounds": lambda: NumberInput(
        True, min_value="0.1000", max_value="1e-1"
    ),
    "elements/number_input_large_exponent": lambda: NumberInput(
        True, min_value="1e309", max_value="2e309"
    ),
    "elements/number_input_bounds": lambda: NumberInput(
        action_id="bounds", is_decimal_allowed=True, min_value="-1.5", max_value="10.25"
    ),
    "elements/number_input_basic": lambda: NumberInput(
        action_id="number_input", is_decimal_allowed=False
    ),
    "elements/overflow_menu_basic": lambda: OverflowMenu(
        options=_three_options(), action_id="overflow"
    ),
    "elements/plaintext_input_basic": lambda: PlainTextInput(
        action_id="plaintext_input", placeholder="Enter your plain text"
    ),
    "elements/radio_button_group_basic": _radio_button_group,
    "elements/rich_text_input_basic": lambda: RichTextInput(
        action_id="action_id",
        initial_value=RichTextBlock(RichTextSection(RichText("I'm rich"))),
        focus_on_load=False,
        placeholder="Hello",
    ),
    "elements/select_menu_channel": lambda: ChannelSelectMenu(
        action_id="channels_select", placeholder="Select a channel"
    ),
    "elements/select_menu_conversation": lambda: ConversationSelectMenu(
        action_id="conversations_select", placeholder="Select one conversation"
    ),
    "elements/select_menu_external": lambda: ExternalSelectMenu(
        action_id="external_select", placeholder="Select one item", min_query_length=4
    ),
    "elements/select_menu_static": lambda: StaticSelectMenu(
        action_id="static_select", placeholder="Select one item", options=_three_options()
    ),
    "elements/select_menu_user": lambda: UserSelectMenu(
        action_id="users_select", placeholder="Select one user"
    ),
    "elements/timepicker_basic": lambda: TimePicker(
        timezone="Australia/Sydney",
        action_id="timepicker",
        initial_time="12:00",
        placeholder="Select your time",
    ),
    "elements/url_input_basic": lambda: URLInput(action_id="url_text_input"),
    "elements/url_source_basic": lambda: URLSource("https://docs.slack.dev/", "Slack API docs"),
    "elements/workflow_button_basic": lambda: WorkflowButton(
        text=Text("Run Your Workflow", type_=TextType.PLAINTEXT),
        action_id="run_workflow",
        workflow=Workflow(
            trigger=Trigger(
                url="https://slack.com/shortcuts/Ft012KXZK1MZ/8831723c452aac3e87c6d3219bebd44c",
                customizable_input_parameters=[
                    InputParameter(name="name_a", value="value_a"),
                    InputParameter(name="name_b", value="value_b"),
                ],
            )
        ),
    ),
    "views/home_six_charts": lambda: HomeTabView(
        blocks=[
            DataVisualizationBlock("Chart", PieChart([ChartSegment("A", 1)]), block_id=f"chart_{i}")
            for i in range(6)
        ]
    ),
    "messages/message_two_charts": lambda: Message(
        channel="C123",
        blocks=[
            DataVisualizationBlock("Chart", PieChart([ChartSegment("A", 1)]), block_id=f"chart_{i}")
            for i in range(2)
        ],
    ),
    "messages/message_basic": lambda: Message(
        channel="#slackblocks",
        blocks=SectionBlock("Hello, world!", block_id="fake_block_id"),
    ),
    "messages/message_basic_attachment": lambda: Message(
        channel="#slackblocks",
        attachments=[
            Attachment(
                blocks=SectionBlock("Hello, world!", block_id="block1"),
                color=Color.BLACK,
            )
        ],
    ),
    "messages/message_compound": _compound_message,
    "messages/message_response": lambda: MessageResponse(
        blocks=SectionBlock("Hello, world!", block_id="fake_block_id"), ephemeral=True
    ),
    "messages/message_with_attachments": lambda: Message(
        channel="#slackblocks",
        attachments=[
            Attachment(
                blocks=SectionBlock("Hello, world!", block_id="fake_block_id"),
                color=Color.YELLOW,
            )
        ],
    ),
    "messages/message_with_optional_arguments": lambda: Message(
        channel="#slackblocks",
        blocks=SectionBlock("Hello, world!", block_id="fake_block_id"),
        unfurl_links=False,
        unfurl_media=False,
    ),
    "messages/webhook_message_basic": lambda: WebhookMessage(
        blocks=[
            SectionBlock(
                Text("You wouldn't do ol' Hook in now, would you, lad?"),
                block_id="fake_block_id",
            ),
            SectionBlock(
                Text("Well, all right... if you... say you're a codfish."),
                block_id="fake_block_id",
            ),
        ],
        response_type=ResponseType.EPHEMERAL,
        replace_original=True,
        unfurl_links=False,
        unfurl_media=False,
        metadata={
            "sender": "Walt",
            "event_payload": {
                "type": "markdown",
                "items": [{"type": "data_table"}, {"type": "markdown", "text": "x" * 12001}],
            },
        },
    ),
    "messages/webhook_message_delete": lambda: WebhookMessage(
        attachments=[
            Attachment(blocks=[SectionBlock(Text("I'M A CODFISH!"), block_id="fake_block_id")])
        ],
        blocks=[
            SectionBlock(Text("I'm a codfish."), block_id="fake_block_id"),
            SectionBlock(Text("Louder!"), block_id="fake_block_id"),
        ],
        response_type="in_channel",
        delete_original=True,
        unfurl_links=True,
        unfurl_media=True,
        metadata={"sender": "Walt"},
    ),
    "objects/confirmation_dialogue_basic": lambda: ConfirmationDialogue(
        title=Text("Maybe?", type_=TextType.PLAINTEXT),
        text=Text("Would you like to play checkers?", type_=TextType.PLAINTEXT),
        confirm=Text("Yes", type_=TextType.PLAINTEXT),
        deny=Text("Nope!", type_=TextType.PLAINTEXT),
    ),
    "objects/conversation_filter_basic": lambda: ConversationFilter(
        include=["public", "mpim"],
        exclude_bot_users=True,
    ),
    "objects/dispatch_action_configuration_basic": lambda: DispatchActionConfiguration(
        trigger_actions_on=["on_character_entered"]
    ),
    "objects/input_parameter_basic": lambda: InputParameter(name="name", value="value"),
    "objects/option_basic": lambda: Option(
        text=Text(text="Canberra", type_=TextType.PLAINTEXT),
        value="canberra",
    ),
    "objects/option_group_basic": lambda: OptionGroup(
        label="Group A",
        options=_three_options(),
    ),
    "objects/option_value_at_limit": lambda: Option(
        text=Text(text="At limit", type_=TextType.PLAINTEXT),
        value="x" * 150,
    ),
    "objects/text_markdown_basic": lambda: Text(text="hi", type_=TextType.MARKDOWN),
    "objects/text_markdown_verbatim": lambda: Text(
        text="hi", type_=TextType.MARKDOWN, verbatim=True
    ),
    "objects/text_plaintext_basic": lambda: Text(text="hi", type_=TextType.PLAINTEXT),
    "objects/text_plaintext_emoji": lambda: Text(text="hi", type_=TextType.PLAINTEXT, emoji=True),
    "objects/trigger_basic": _trigger,
    "objects/workflow_basic": lambda: Workflow(trigger=_trigger()),
    "rich_text/rich_text_basic": lambda: RichText(
        text="I am a bold rich text block!",
        bold=True,
        italic=True,
        strike=False,
    ),
    "rich_text/rich_text_channel_basic": lambda: RichTextChannel(
        channel_id="C0261C65XNY",
        bold=True,
        italic=False,
        strike=True,
        highlight=True,
        client_highlight=True,
        unlink=False,
    ),
    "rich_text/rich_text_code_block_basic": lambda: RichTextCodeBlock(
        elements=[RichText(text="\ndef hello_world():\n    print('hello, world')")],
        border=0,
    ),
    "rich_text/rich_text_emoji_basic": lambda: RichTextEmoji(name="wave"),
    "rich_text/rich_text_link_basic": lambda: RichTextLink(
        url="https://google.com/",
        text="Google",
        unsafe=False,
        bold=True,
        italic=False,
        strike=True,
        code=True,
    ),
    "rich_text/rich_text_list_basic": _rich_text_list(
        ListType.BULLET, indent=0, offset=0, border=1
    ),
    "rich_text/rich_text_list_ordered": _rich_text_list(
        ListType.ORDERED, indent=1, offset=2, border=1
    ),
    "rich_text/rich_text_quote_basic": lambda: RichTextQuote(
        elements=[RichText(text="Great and good are seldom the same man")], border=1
    ),
    "rich_text/rich_text_section_basic": lambda: RichTextSection(
        elements=[RichText(text="The only true wisdom is in knowing you know nothing")]
    ),
    "rich_text/rich_text_user_basic": lambda: RichTextUser(
        user_id="DR36TNNLA",
        bold=True,
        italic=False,
        strike=True,
        highlight=True,
        client_highlight=True,
        unlink=False,
    ),
    "rich_text/rich_text_user_group_basic": lambda: RichTextUserGroup(
        user_group_id="C01RGRU0RUK",
        bold=True,
        italic=False,
        strike=True,
        highlight=True,
        client_highlight=True,
        unlink=False,
    ),
    "views/hometab_view": lambda: HomeTabView(
        blocks=[SectionBlock(text="Example Block", block_id="fake_id")]
    ),
    "views/modal_with_blocks": lambda: Modal(
        title="Hello, world!",
        close="Close button",
        submit="Submit button",
        blocks=[
            SectionBlock(text="first section block", block_id="1"),
            DividerBlock(block_id="2"),
            SectionBlock(text="second section block", block_id="3"),
        ],
    ),
    "views/modal_without_blocks": lambda: Modal(title="Empty", blocks=[]),
}

# Layout examples exercise typed children and preserve explicit/omitted defaults.
CONSTRUCTIONS.update(
    {
        "blocks/layout_chart_majority": lambda: LayoutBlock(
            label="Chart summary",
            block_id="layout",
            rows=[
                LayoutRow(
                    items=[
                        LayoutItem(
                            block=DataVisualizationBlock(
                                title="Chart",
                                block_id="chart",
                                chart=PieChart(segments=[ChartSegment(label="One", value=1)]),
                            ),
                            width="wide",
                        ),
                        LayoutItem(block=DividerBlock(block_id="child"), width="standard"),
                    ]
                )
            ],
        ),
        "blocks/layout_block": lambda: LayoutBlock(
            label="Layout",
            rows=[LayoutRow(items=[LayoutItem(block=DividerBlock(block_id="child"))])],
            block_id="layout",
        ),
        "blocks/layout_styled": lambda: LayoutBlock(
            label="Status",
            rows=[
                LayoutRow(
                    items=[
                        LayoutItem(
                            block=DividerBlock(block_id="0"),
                            width="narrow",
                            horizontal_alignment="start",
                        ),
                        LayoutItem(
                            block=DividerBlock(block_id="1"),
                            width="standard",
                            horizontal_alignment="center",
                        ),
                        LayoutItem(
                            block=DividerBlock(block_id="2"),
                            width="wide",
                            horizontal_alignment="end",
                        ),
                    ]
                )
            ],
            block_id="layout",
            is_label_visible=True,
            grid_lines="rows",
            fallback=[DividerBlock(block_id="fallback")],
        ),
        "blocks/layout_empty_fallback": lambda: LayoutBlock(
            label="Layout",
            rows=[LayoutRow(items=[LayoutItem(block=DividerBlock(block_id="child"))])],
            block_id="layout",
            is_label_visible=False,
            grid_lines="none",
            fallback=[],
        ),
        "blocks/layout_limits": lambda: LayoutBlock(
            label="😀" * 150,
            rows=[
                LayoutRow(
                    items=[
                        LayoutItem(block=DividerBlock(block_id="child_0_0")),
                        LayoutItem(block=DividerBlock(block_id="child_0_1")),
                        LayoutItem(block=DividerBlock(block_id="child_0_2")),
                    ]
                ),
                LayoutRow(
                    items=[
                        LayoutItem(block=DividerBlock(block_id="child_1_0")),
                        LayoutItem(block=DividerBlock(block_id="child_1_1")),
                        LayoutItem(block=DividerBlock(block_id="child_1_2")),
                    ]
                ),
                LayoutRow(
                    items=[
                        LayoutItem(block=DividerBlock(block_id="child_2_0")),
                        LayoutItem(block=DividerBlock(block_id="child_2_1")),
                        LayoutItem(block=DividerBlock(block_id="child_2_2")),
                    ]
                ),
                LayoutRow(
                    items=[
                        LayoutItem(block=DividerBlock(block_id="child_3_0")),
                        LayoutItem(block=DividerBlock(block_id="child_3_1")),
                        LayoutItem(block=DividerBlock(block_id="child_3_2")),
                    ]
                ),
                LayoutRow(
                    items=[
                        LayoutItem(block=DividerBlock(block_id="child_4_0")),
                        LayoutItem(block=DividerBlock(block_id="child_4_1")),
                        LayoutItem(block=DividerBlock(block_id="child_4_2")),
                    ]
                ),
            ],
            block_id="layout",
            grid_lines="outer",
        ),
        "blocks/layout_container": lambda: LayoutBlock(
            label="Layout",
            rows=[
                LayoutRow(
                    items=[
                        LayoutItem(
                            block=ContainerBlock(
                                title=PlainText("Container"),
                                child_blocks=[DividerBlock(block_id="child")],
                                width="standard",
                                is_collapsible=False,
                                default_collapsed=False,
                                has_header_divider=False,
                                block_id="container",
                            )
                        )
                    ]
                )
            ],
            block_id="layout",
        ),
        "blocks/container_layout": lambda: ContainerBlock(
            title=PlainText("Container"),
            child_blocks=[
                LayoutBlock(
                    label="Layout",
                    rows=[LayoutRow(items=[LayoutItem(block=DividerBlock(block_id="child"))])],
                    block_id="layout",
                )
            ],
            width="standard",
            is_collapsible=False,
            default_collapsed=False,
            has_header_divider=False,
            block_id="container",
        ),
    }
)

CONSTRUCTIONS.update(
    {
        "views/home_surface_updates": lambda: HomeTabView(
            blocks=[
                AlertBlock(text=PlainText(text="Home alert"), level="info", block_id="alert"),
                MarkdownBlock(text="**Home markdown**", block_id="markdown"),
                LayoutBlock(
                    label="Layout",
                    rows=[
                        LayoutRow(
                            items=[
                                LayoutItem(
                                    block=AlertBlock(
                                        text=PlainText(text="Home alert"),
                                        level="info",
                                        block_id="nested-alert",
                                    )
                                )
                            ]
                        )
                    ],
                    block_id="layout",
                ),
            ]
        ),
        "views/modal_surface_updates": lambda: Modal(
            title=PlainText(text="Surface updates"),
            blocks=[
                MarkdownBlock(text="**Modal markdown**", block_id="markdown"),
                TableBlock(rows=[[RawText(text="Cell")]], block_id="table"),
                LayoutBlock(
                    label="Layout",
                    rows=[LayoutRow(items=[LayoutItem(block=DividerBlock(block_id="divider"))])],
                    block_id="layout",
                    fallback=[TableBlock(rows=[[RawText(text="Cell")]], block_id="fallback-table")],
                ),
            ],
        ),
        "views/home_markdown_at_limit": lambda: HomeTabView(
            blocks=[
                MarkdownBlock(text="😀" * 6000, block_id="first"),
                MarkdownBlock(text="😀" * 6000, block_id="second"),
            ]
        ),
        "views/modal_markdown_at_limit": lambda: Modal(
            title=PlainText(text="Surface updates"),
            blocks=[
                MarkdownBlock(text="😀" * 6000, block_id="first"),
                MarkdownBlock(text="😀" * 6000, block_id="second"),
            ],
        ),
    }
)

CONSTRUCTIONS.update(
    {
        "rich_text/channel_code_tab": lambda: RichTextChannel("C0261C65XNY", tab_id="code"),
        "rich_text/channel_view_tab": lambda: RichTextChannel("C0261C65XNY", tab_id="V12345678"),
        "rich_text/channel_long_tab_id": lambda: RichTextChannel("C0261C65XNY", tab_id="x" * 3001),
    }
)

CONSTRUCTIONS.update(
    {
        "blocks/auth_provider_disconnected": lambda: AuthProviderBlock(
            value="github", name=PlainText(text="GitHub"), is_connected=False, block_id="auth-0"
        ),
        "blocks/auth_provider_connected": lambda: AuthProviderBlock(
            value="github",
            name=PlainText(text="GitHub"),
            is_connected=True,
            description=PlainText(text="Connect your account"),
            icon_url="https://example.com/icon.png",
            auth_url="https://example.com/connect",
            disconnect_url="https://example.com/disconnect",
            connected_identity=PlainText(text="octocat"),
            connected_context=PlainText(text="Example"),
            accessory=OverflowMenu(
                action_id="provider-menu",
                options=[
                    Option(text=PlainText(text="Account"), value="account"),
                    Option(text=PlainText(text="Settings"), value="settings"),
                ],
            ),
            fallback=[DividerBlock(block_id="auth-0")],
            block_id="provider",
        ),
        "blocks/auth_provider_localhost": lambda: AuthProviderBlock(
            value="github",
            name=PlainText(text="GitHub"),
            is_connected=False,
            auth_url="http://localhost:3000/connect",
            disconnect_url="http://127.0.0.1/disconnect",
            block_id="auth-0",
        ),
        "blocks/auth_provider_limits": lambda: AuthProviderBlock(
            value="😀" * 150,
            name=PlainText(text="😀" * 75),
            is_connected=False,
            description=PlainText(text="😀" * 150),
            connected_identity=PlainText(text="😀" * 75),
            connected_context=PlainText(text="😀" * 75),
            auth_url="https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
            block_id="auth-0",
        ),
        "blocks/auth_provider_five_options": lambda: AuthProviderBlock(
            value="github",
            name=PlainText(text="GitHub"),
            is_connected=False,
            accessory=OverflowMenu(
                action_id="options",
                options=[
                    Option(text=PlainText(text="Option 0"), value="opt0"),
                    Option(text=PlainText(text="Option 1"), value="opt1"),
                    Option(text=PlainText(text="Option 2"), value="opt2"),
                    Option(text=PlainText(text="Option 3"), value="opt3"),
                    Option(text=PlainText(text="Option 4"), value="opt4"),
                ],
            ),
            block_id="auth-0",
        ),
        "blocks/auth_provider_large_fallback": lambda: AuthProviderBlock(
            value="github",
            name=PlainText(text="GitHub"),
            is_connected=False,
            fallback=[
                DividerBlock(block_id="auth-1"),
                DividerBlock(block_id="auth-2"),
                DividerBlock(block_id="auth-3"),
                DividerBlock(block_id="auth-4"),
                DividerBlock(block_id="auth-5"),
                DividerBlock(block_id="auth-6"),
                DividerBlock(block_id="auth-7"),
                DividerBlock(block_id="auth-8"),
                DividerBlock(block_id="auth-9"),
                DividerBlock(block_id="auth-10"),
                DividerBlock(block_id="auth-11"),
                DividerBlock(block_id="auth-12"),
                DividerBlock(block_id="auth-13"),
                DividerBlock(block_id="auth-14"),
                DividerBlock(block_id="auth-15"),
                DividerBlock(block_id="auth-16"),
                DividerBlock(block_id="auth-17"),
                DividerBlock(block_id="auth-18"),
                DividerBlock(block_id="auth-19"),
                DividerBlock(block_id="auth-20"),
                DividerBlock(block_id="auth-21"),
                DividerBlock(block_id="auth-22"),
                DividerBlock(block_id="auth-23"),
                DividerBlock(block_id="auth-24"),
                DividerBlock(block_id="auth-25"),
                DividerBlock(block_id="auth-26"),
                DividerBlock(block_id="auth-27"),
                DividerBlock(block_id="auth-28"),
                DividerBlock(block_id="auth-29"),
                DividerBlock(block_id="auth-30"),
                DividerBlock(block_id="auth-31"),
                DividerBlock(block_id="auth-32"),
                DividerBlock(block_id="auth-33"),
                DividerBlock(block_id="auth-34"),
                DividerBlock(block_id="auth-35"),
                DividerBlock(block_id="auth-36"),
                DividerBlock(block_id="auth-37"),
                DividerBlock(block_id="auth-38"),
                DividerBlock(block_id="auth-39"),
                DividerBlock(block_id="auth-40"),
                DividerBlock(block_id="auth-41"),
                DividerBlock(block_id="auth-42"),
                DividerBlock(block_id="auth-43"),
                DividerBlock(block_id="auth-44"),
                DividerBlock(block_id="auth-45"),
                DividerBlock(block_id="auth-46"),
                DividerBlock(block_id="auth-47"),
                DividerBlock(block_id="auth-48"),
                DividerBlock(block_id="auth-49"),
                DividerBlock(block_id="auth-50"),
                DividerBlock(block_id="auth-51"),
                DividerBlock(block_id="auth-52"),
                DividerBlock(block_id="auth-53"),
                DividerBlock(block_id="auth-54"),
                DividerBlock(block_id="auth-55"),
                DividerBlock(block_id="auth-56"),
                DividerBlock(block_id="auth-57"),
                DividerBlock(block_id="auth-58"),
                DividerBlock(block_id="auth-59"),
                DividerBlock(block_id="auth-60"),
                DividerBlock(block_id="auth-61"),
                DividerBlock(block_id="auth-62"),
                DividerBlock(block_id="auth-63"),
                DividerBlock(block_id="auth-64"),
                DividerBlock(block_id="auth-65"),
                DividerBlock(block_id="auth-66"),
                DividerBlock(block_id="auth-67"),
                DividerBlock(block_id="auth-68"),
                DividerBlock(block_id="auth-69"),
                DividerBlock(block_id="auth-70"),
                DividerBlock(block_id="auth-71"),
                DividerBlock(block_id="auth-72"),
                DividerBlock(block_id="auth-73"),
                DividerBlock(block_id="auth-74"),
                DividerBlock(block_id="auth-75"),
                DividerBlock(block_id="auth-76"),
                DividerBlock(block_id="auth-77"),
                DividerBlock(block_id="auth-78"),
                DividerBlock(block_id="auth-79"),
                DividerBlock(block_id="auth-80"),
                DividerBlock(block_id="auth-81"),
                DividerBlock(block_id="auth-82"),
                DividerBlock(block_id="auth-83"),
                DividerBlock(block_id="auth-84"),
                DividerBlock(block_id="auth-85"),
                DividerBlock(block_id="auth-86"),
                DividerBlock(block_id="auth-87"),
                DividerBlock(block_id="auth-88"),
                DividerBlock(block_id="auth-89"),
                DividerBlock(block_id="auth-90"),
                DividerBlock(block_id="auth-91"),
                DividerBlock(block_id="auth-92"),
                DividerBlock(block_id="auth-93"),
                DividerBlock(block_id="auth-94"),
                DividerBlock(block_id="auth-95"),
                DividerBlock(block_id="auth-96"),
                DividerBlock(block_id="auth-97"),
                DividerBlock(block_id="auth-98"),
                DividerBlock(block_id="auth-99"),
                DividerBlock(block_id="auth-100"),
                DividerBlock(block_id="auth-101"),
            ],
            block_id="auth-0",
        ),
        "views/home_auth_provider": lambda: HomeTabView(
            blocks=[
                AuthProviderBlock(
                    value="github",
                    name=PlainText(text="GitHub"),
                    is_connected=False,
                    block_id="auth-0",
                )
            ]
        ),
        "views/modal_auth_provider": lambda: Modal(
            title=PlainText(text="Surface updates"),
            blocks=[
                AuthProviderBlock(
                    value="github",
                    name=PlainText(text="GitHub"),
                    is_connected=False,
                    block_id="auth-0",
                )
            ],
        ),
    }
)

CONSTRUCTIONS.update(
    {
        "blocks/auth_provider_all_fallbacks": lambda: AuthProviderBlock(
            value="github",
            name=PlainText(text="GitHub"),
            is_connected=False,
            fallback=[
                ContextBlock(elements=[PlainText(text="Account status")], block_id="context"),
                DividerBlock(block_id="divider"),
                HeaderBlock(text=PlainText(text="GitHub"), block_id="header"),
                ImageBlock(
                    image_url="https://example.com/icon.png",
                    alt_text="GitHub icon",
                    block_id="image",
                ),
                SectionBlock(text=PlainText(text="Connect your account"), block_id="section"),
                TableBlock(rows=[[RawText(text="Account")]], block_id="table"),
                VideoBlock(
                    alt_text="Connection guide",
                    thumbnail_url="https://example.com/thumb.png",
                    title=PlainText(text="Connection guide"),
                    video_url="https://example.com/guide",
                    block_id="video",
                ),
            ],
            block_id="provider",
        ),
    }
)

CONSTRUCTIONS.update(
    {
        "rich_text/rich_text_emoji_styled": lambda: RichTextEmoji(
            "wave",
            skin_tone=2,
            bold=True,
            italic=False,
            strike=True,
            highlight=False,
            client_highlight=True,
            underline=True,
            unlink=False,
        ),
        "rich_text/rich_text_emoji_style_false": lambda: RichTextEmoji(
            "wave",
            bold=False,
            italic=False,
            strike=False,
            highlight=False,
            client_highlight=False,
            underline=False,
            unlink=False,
        ),
        "rich_text/rich_text_link_code_false": lambda: RichTextLink(
            "https://example.com", code=False
        ),
    }
)

CONSTRUCTIONS.update(
    {
        "rich_text/date_minimal": lambda: RichTextDate(timestamp=0, format="{date_short}"),
        "rich_text/date_full": lambda: RichTextDate(
            timestamp=-1,
            format="At {date_long_pretty} • {time_secs}",
            timezone="Australia/Sydney",
            url="https://example.com/event",
            fallback="Before the epoch",
            bold=False,
            italic=False,
            strike=False,
            code=False,
            highlight=False,
            client_highlight=False,
            underline=False,
            unlink=False,
        ),
        "rich_text/date_parents": lambda: RichTextBlock(
            elements=[
                RichTextSection(elements=[RichTextDate(timestamp=0, format="{date_short}")]),
                RichTextQuote(elements=[RichTextDate(timestamp=0, format="{date_short}")]),
                RichTextList(
                    style="bullet",
                    offset=None,
                    border=None,
                    elements=[
                        RichTextSection(elements=[RichTextDate(timestamp=0, format="{date_short}")])
                    ],
                ),
            ],
            block_id="dates",
        ),
    }
)

CONSTRUCTIONS.update(
    {
        "rich_text/color_minimal": lambda: RichTextColor(value="#aBc"),
        "rich_text/color_full": lambda: RichTextColor(
            value="#aBc",
            bold=False,
            italic=False,
            strike=False,
            highlight=False,
            client_highlight=False,
            underline=False,
            unlink=False,
        ),
        "rich_text/file_minimal": lambda: RichTextFile(file_id="F12345678"),
        "rich_text/file_full": lambda: RichTextFile(
            file_id="F12345678",
            bold=False,
            italic=False,
            strike=False,
            highlight=False,
            client_highlight=False,
            underline=False,
            unlink=False,
            text="Quarterly notes",
            url="https://example.com/file",
            is_skill_invocation=False,
        ),
        "rich_text/canvas_message_unfurl_minimal": lambda: RichTextCanvasMessageUnfurl(
            root_message_ts="1797026400.123456", root_message_channel="C12345678"
        ),
        "rich_text/canvas_message_unfurl_full": lambda: RichTextCanvasMessageUnfurl(
            root_message_ts="1797026400.123456",
            root_message_channel="C12345678",
            bold=False,
            italic=False,
            strike=False,
            highlight=False,
            client_highlight=False,
            underline=False,
            unlink=False,
        ),
        "rich_text/references_parents": lambda: RichTextBlock(
            block_id="references",
            elements=[
                RichTextSection(
                    elements=[
                        RichTextColor(value="#aBc"),
                        RichTextFile(file_id="F12345678"),
                        RichTextCanvasMessageUnfurl(
                            root_message_ts="1797026400.123456",
                            root_message_channel="C12345678",
                        ),
                    ]
                ),
                RichTextQuote(
                    elements=[
                        RichTextColor(value="#aBc"),
                        RichTextFile(file_id="F12345678"),
                        RichTextCanvasMessageUnfurl(
                            root_message_ts="1797026400.123456",
                            root_message_channel="C12345678",
                        ),
                    ]
                ),
                RichTextList(
                    style="bullet",
                    elements=[
                        RichTextSection(
                            elements=[
                                RichTextColor(value="#aBc"),
                                RichTextFile(file_id="F12345678"),
                                RichTextCanvasMessageUnfurl(
                                    root_message_ts="1797026400.123456",
                                    root_message_channel="C12345678",
                                ),
                            ]
                        )
                    ],
                    offset=None,
                    border=None,
                ),
            ],
        ),
    }
)
