"""
Blocks are a series of container components that can be combined to create rich and
interactive messages.

See: <https://api.slack.com/reference/block-kit/blocks>.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Literal, TypeAlias
from uuid import uuid4

from slackblocks._core import RenderableMixin, resolve
from slackblocks._limits import (
    ACTIONS_ELEMENTS_MAX_ITEMS,
    ALERT_TEXT_MAX_LENGTH,
    BLOCK_ID_MAX_LENGTH,
    CARD_ACTIONS_MAX_ITEMS,
    CARD_BODY_MAX_LENGTH,
    CARD_SUBTEXT_MAX_LENGTH,
    CARD_SUBTITLE_MAX_LENGTH,
    CARD_TITLE_MAX_LENGTH,
    CAROUSEL_ELEMENTS_MAX_ITEMS,
    CAROUSEL_ELEMENTS_MIN_ITEMS,
    CONTAINER_CHILD_BLOCKS_MAX_ITEMS,
    CONTAINER_CHILD_BLOCKS_MIN_ITEMS,
    CONTAINER_SUBTITLE_MAX_LENGTH,
    CONTAINER_TITLE_MAX_LENGTH,
    CONTEXT_ACTIONS_ELEMENTS_MAX_ITEMS,
    CONTEXT_ELEMENTS_MAX_ITEMS,
    DATA_TABLE_CELL_TEXT_MIN_LENGTH,
    DATA_TABLE_COLUMNS_MAX_ITEMS,
    DATA_TABLE_COLUMNS_MIN_ITEMS,
    DATA_TABLE_CONTENT_MAX_LENGTH,
    DATA_TABLE_PAGE_SIZE_MAX,
    DATA_TABLE_PAGE_SIZE_MIN,
    DATA_TABLE_ROW_HEADER_COLUMN_INDEX_MIN,
    DATA_TABLE_ROWS_MAX_ITEMS,
    DATA_TABLE_ROWS_MIN_ITEMS,
    DATA_VISUALIZATION_TITLE_MAX_LENGTH,
    HEADER_TEXT_MAX_LENGTH,
    IMAGE_ALT_TEXT_MAX_LENGTH,
    IMAGE_IMAGE_URL_MAX_LENGTH,
    IMAGE_TITLE_MAX_LENGTH,
    INPUT_HINT_MAX_LENGTH,
    INPUT_LABEL_MAX_LENGTH,
    LAYOUT_ITEMS_MAX_ITEMS,
    LAYOUT_ITEMS_MIN_ITEMS,
    LAYOUT_LABEL_MAX_LENGTH,
    LAYOUT_LABEL_MIN_LENGTH,
    LAYOUT_ROWS_MAX_ITEMS,
    LAYOUT_ROWS_MIN_ITEMS,
    MARKDOWN_TEXT_MAX_LENGTH,
    PLAN_TASKS_MAX_ITEMS,
    SECTION_FIELDS_ITEM_MAX_LENGTH,
    SECTION_FIELDS_MAX_ITEMS,
    SECTION_TEXT_MAX_LENGTH,
    TABLE_COLUMN_SETTINGS_MAX_ITEMS,
    TABLE_COLUMNS_MAX_ITEMS,
    TABLE_CONTENT_MAX_LENGTH,
    TABLE_ROWS_MAX_ITEMS,
    VIDEO_ALT_TEXT_MAX_LENGTH,
    VIDEO_AUTHOR_NAME_MAX_LENGTH,
    VIDEO_DESCRIPTION_MAX_LENGTH,
    VIDEO_PROVIDER_ICON_URL_MAX_LENGTH,
    VIDEO_PROVIDER_NAME_MAX_LENGTH,
    VIDEO_THUMBNAIL_URL_MAX_LENGTH,
    VIDEO_TITLE_MAX_LENGTH,
    VIDEO_TITLE_URL_MAX_LENGTH,
    VIDEO_VIDEO_URL_MAX_LENGTH,
)
from slackblocks.elements import (
    Button,
    ChannelMultiSelectMenu,
    ChannelSelectMenu,
    CheckboxGroup,
    ConversationMultiSelectMenu,
    ConversationSelectMenu,
    DatePicker,
    DateTimePicker,
    Element,
    ElementType,
    EmailInput,
    ExternalMultiSelectMenu,
    ExternalSelectMenu,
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
)
from slackblocks.errors import (
    InvalidUsageError,
    LengthError,
    MissingRequiredError,
    MutualExclusivityError,
    TypeMismatchError,
)
from slackblocks.objects import (
    Chart,
    ColumnSettings,
    CompositionObject,
    CompositionObjectType,
    ConfirmationDialogue,
    Option,
    RawNumber,
    RawText,
    SlackFile,
    SlackIcon,
    Text,
    TextLike,
    TextType,
)
from slackblocks.rich_text import (
    RichTextCodeBlock,
    RichTextList,
    RichTextObject,
    RichTextQuote,
    RichTextSection,
)
from slackblocks.utils import (
    coerce_to_list,
    coerce_to_list_nonnull,
    validate_int,
    validate_string,
    validate_string_nonnull,
    validate_type,
)

ALLOWED_INPUT_ELEMENTS = (
    PlainTextInput,
    NumberInput,
    CheckboxGroup,
    RadioButtonGroup,
    DatePicker,
    DateTimePicker,
    ChannelSelectMenu,
    ChannelMultiSelectMenu,
    ConversationSelectMenu,
    ConversationMultiSelectMenu,
    ExternalSelectMenu,
    ExternalMultiSelectMenu,
    StaticSelectMenu,
    StaticMultiSelectMenu,
    UserSelectMenu,
    UserMultiSelectMenu,
    RichTextInput,
    EmailInput,
    TimePicker,
    URLInput,
    FileInput,
)


ALLOWED_TABLE_CELL_ELEMENTS = (
    RawText,
    RawNumber,
    RichTextList,
    RichTextCodeBlock,
    RichTextQuote,
    RichTextSection,
)


class BlockType(Enum):
    """
    Convenience class for identifying the different types of blocks available
    in the Slack Blocks API and their programmatic names.
    """

    ACTIONS = "actions"
    ALERT = "alert"
    AUTH_PROVIDER = "auth_provider"
    CARD = "card"
    CAROUSEL = "carousel"
    CONTAINER = "container"
    CONTEXT = "context"
    CONTEXT_ACTIONS = "context_actions"
    DATA_TABLE = "data_table"
    DATA_VISUALIZATION = "data_visualization"
    DIVIDER = "divider"
    FILE = "file"
    HEADER = "header"
    IMAGE = "image"
    INPUT = "input"
    LAYOUT = "layout"
    MARKDOWN = "markdown"
    PLAN = "plan"
    RICH_TEXT = "rich_text"
    SECTION = "section"
    TABLE = "table"
    TASK_CARD = "task_card"
    VIDEO = "video"


class Block(RenderableMixin, ABC):
    """
    Basis block containing attributes and behaviour common to all blocks.
    N.B: Block is an abstract class and cannot be sent directly.
    """

    def __init__(self, type_: BlockType, block_id: str | None = None) -> None:
        self.type = type_
        self.block_id = validate_string(
            block_id, "block_id", max_length=BLOCK_ID_MAX_LENGTH, allow_none=True
        ) or str(uuid4())
        self._generated_block_id = self.block_id != block_id

    def __add__(self, other: Block):
        return [self, other]

    def _attributes(self):
        return {"type": self.type.value, "block_id": self.block_id}

    @abstractmethod
    def _resolve(self) -> dict[str, Any]:
        pass

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Block:
        """Parse a Slack block payload back into the appropriate ``Block`` subclass.

        Reads ``data["type"]`` and dispatches to the matching subclass's
        ``from_dict``.

        Block types that currently round-trip: ``AlertBlock``,
        ``AuthProviderBlock`` (subject to its fallback children's parser support),
        ``ContextBlock`` (text elements only), ``DividerBlock``,
        ``FileBlock``, ``HeaderBlock``, ``ImageBlock``, ``MarkdownBlock``,
        ``SectionBlock`` (without an accessory), and ``VideoBlock``.

        Throws:
            MissingRequiredError: if ``data["type"]`` is absent.
            TypeMismatchError: if ``data["type"]`` is not a recognised
                block type.
            NotImplementedError: when the block type is recognised but its
                round-trip parser depends on a part of the API that is not
                yet implemented (currently: ``RichTextBlock`` and any block
                containing nested elements, cards, tasks, charts, or
                rich text -- ``ActionsBlock``, ``InputBlock``,
                ``TableBlock``, ``CardBlock``, ``CarouselBlock``,
                ``ContainerBlock``, ``LayoutBlock``, ``ContextActionsBlock``,
                ``DataTableBlock``, ``DataVisualizationBlock``,
                ``TaskCardBlock``, and ``PlanBlock`` -- see Phase 7.4b
                and 7.4c).
        """
        if "type" not in data:
            raise MissingRequiredError("Block payload is missing required `type` field.")
        type_str = data["type"]
        registry = _block_from_dict_registry()
        if type_str not in registry:
            raise TypeMismatchError(
                f"Unknown block type {type_str!r}; expected one of {sorted(registry)}."
            )
        return registry[type_str](data)


def _require_block_type(data: dict[str, Any], expected: str) -> None:
    if "type" not in data:
        raise MissingRequiredError(f"{expected}.type is required.")
    if data["type"] != expected:
        raise TypeMismatchError(f"{expected}.type must be {expected!r}, got {data['type']!r}.")


def _block_from_dict_registry() -> dict[str, Any]:
    """Lazy registry mapping ``BlockType`` values to subclass ``from_dict``
    callables. Built on first call to avoid forward-reference issues."""
    return {
        BlockType.ACTIONS.value: ActionsBlock.from_dict,
        BlockType.ALERT.value: AlertBlock.from_dict,
        BlockType.AUTH_PROVIDER.value: AuthProviderBlock.from_dict,
        BlockType.CARD.value: CardBlock.from_dict,
        BlockType.CAROUSEL.value: CarouselBlock.from_dict,
        BlockType.CONTAINER.value: ContainerBlock.from_dict,
        BlockType.CONTEXT.value: ContextBlock.from_dict,
        BlockType.CONTEXT_ACTIONS.value: ContextActionsBlock.from_dict,
        BlockType.DATA_TABLE.value: DataTableBlock.from_dict,
        BlockType.DATA_VISUALIZATION.value: DataVisualizationBlock.from_dict,
        BlockType.DIVIDER.value: DividerBlock.from_dict,
        BlockType.FILE.value: FileBlock.from_dict,
        BlockType.HEADER.value: HeaderBlock.from_dict,
        BlockType.IMAGE.value: ImageBlock.from_dict,
        BlockType.INPUT.value: InputBlock.from_dict,
        BlockType.LAYOUT.value: LayoutBlock.from_dict,
        BlockType.MARKDOWN.value: MarkdownBlock.from_dict,
        BlockType.PLAN.value: PlanBlock.from_dict,
        BlockType.RICH_TEXT.value: RichTextBlock.from_dict,
        BlockType.SECTION.value: SectionBlock.from_dict,
        BlockType.TABLE.value: TableBlock.from_dict,
        BlockType.TASK_CARD.value: TaskCardBlock.from_dict,
        BlockType.VIDEO.value: VideoBlock.from_dict,
    }


class ActionsBlock(Block):
    """
    A `Block` that is used to hold interactive elements (normally for users to interface with).

    Args:
        elements: a list of [Elements](/slackblocks/latest/reference/elements)
            (up to a maximum of 25).
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the items in `elements` are invalid.
    """

    def __init__(
        self,
        elements: list[Element] | None = None,
        block_id: str | None = None,
    ) -> None:
        super().__init__(type_=BlockType.ACTIONS, block_id=block_id)
        self.elements: list[Element] | None = coerce_to_list(
            elements, (Element), allow_none=True, max_size=ACTIONS_ELEMENTS_MAX_ITEMS
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "elements": self.elements})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ActionsBlock:
        """Parse a Slack ``actions`` block payload.

        Currently raises ``NotImplementedError`` because round-tripping
        depends on parsing nested elements; ``Element.from_dict`` will land
        in Phase 7.4b.
        """
        raise NotImplementedError(
            "ActionsBlock.from_dict requires Element.from_dict, which is not yet "
            "implemented (see issue #208 and the planned Phase 7.4b)."
        )


class ContextBlock(Block):
    """
    A `ContextBlock` displays contextul message info, including both images and text.

    Args:
        elements: a list of `Text` objects and `Image` elements.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: when items in `elements` are not `Text` or `Image` or exceed 10 items.
    """

    def __init__(
        self,
        elements: list[Element | CompositionObject] | None = None,
        block_id: str | None = None,
    ) -> None:
        super().__init__(type_=BlockType.CONTEXT, block_id=block_id)
        self.elements = []
        if elements is not None:
            for element in elements:
                if element.type == CompositionObjectType.TEXT or element.type == ElementType.IMAGE:
                    self.elements.append(element)
                else:
                    raise TypeMismatchError(
                        f"Context blocks can only hold image and text elements, not {element.type}"
                    )
        if len(self.elements) > CONTEXT_ELEMENTS_MAX_ITEMS:
            raise LengthError("Context blocks can hold a maximum of ten elements")

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "elements": self.elements})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ContextBlock:
        """Parse a Slack ``context`` block payload.

        Text elements within the block are parsed back to ``Text``; image
        elements raise ``NotImplementedError`` because ``Element.from_dict``
        has not yet shipped (Phase 7.4b).
        """
        _require_block_type(data, "context")
        elements: list[Element | CompositionObject] = []
        for raw in data.get("elements", []):
            etype = raw.get("type")
            if etype in {TextType.MARKDOWN.value, TextType.PLAINTEXT.value}:
                elements.append(Text.from_dict(raw))
            else:
                raise NotImplementedError(
                    f"ContextBlock.from_dict cannot parse element of type {etype!r}; "
                    "non-Text elements depend on Element.from_dict (Phase 7.4b)."
                )
        return cls(elements=elements or None, block_id=data.get("block_id"))


class DividerBlock(Block):
    """
    A content divider, like an `<hr>` in HTML, to split up different blocks inside of
    a message.

    Args:
        block_id: you can use this field to provide a deterministic identifier for the block.
    """

    def __init__(self, block_id: str | None = None) -> None:
        super().__init__(type_=BlockType.DIVIDER, block_id=block_id)

    def _resolve(self) -> dict[str, Any]:
        return self._attributes()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DividerBlock:
        """Parse a Slack ``divider`` block payload."""
        _require_block_type(data, "divider")
        return cls(block_id=data.get("block_id"))


class FileBlock(Block):
    """
    A retrieved remote-file representation (e.g. a PDF), not an outgoing message block.
    Register and share remote files with the Files API, then read back this representation.

    For details on how remote files are exposed to Slack, see
    <https://api.slack.com/messaging/files#adding>.

    Args:
        external_id: the ID assigned to the remote file when it was added to Slack.
        block_id: you can use this field to provide a deterministic identifier for the block.
        source: always "remote" as per the Slack API (may change in the future).
    """

    def __init__(
        self,
        external_id: str,
        block_id: str | None = None,
        source: str = "remote",
    ) -> None:
        super().__init__(type_=BlockType.FILE, block_id=block_id)
        self.external_id = external_id
        self.source = validate_string(source, "source")

    def _resolve(self) -> dict[str, Any]:
        return {
            **self._attributes(),
            "external_id": self.external_id,
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> FileBlock:
        """Parse a Slack ``file`` block payload."""
        _require_block_type(data, "file")
        if "external_id" not in data:
            raise MissingRequiredError("FileBlock payload is missing required `external_id` field.")
        return cls(
            external_id=data["external_id"],
            block_id=data.get("block_id"),
            source=data.get("source", "remote"),
        )


class HeaderBlock(Block):
    """
    A Header Block is a plain-text block that displays in a larger, bold font.

    Args:
        text: the text that will be rendered as a heading.
        block_id: you can use this field to provide a deterministic identifier for the block.
    """

    def __init__(self, text: str | Text, block_id: str | None = None) -> None:
        super().__init__(type_=BlockType.HEADER, block_id=block_id)
        self.text = Text.to_text_nonnull(
            text=text, force_plaintext=True, max_length=HEADER_TEXT_MAX_LENGTH
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "text": self.text})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> HeaderBlock:
        """Parse a Slack ``header`` block payload."""
        _require_block_type(data, "header")
        if "text" not in data:
            raise MissingRequiredError("HeaderBlock payload is missing required `text` field.")
        return cls(text=Text.from_dict(data["text"]), block_id=data.get("block_id"))


class ImageBlock(Block):
    """
    An Image Block contains a single graphic, accessed by URL or hosted in Slack.

    Exactly one of `image_url` or `slack_file` must be provided.

    Args:
        image_url: the URL pointing to the image file you want to display.
        alt_text: alternative text for accessibility purposes and when the image fails to load.
        title: an optional text title to be presented with the image (max 2000 chars).
        block_id: you can use this field to provide a deterministic identifier for the block.
        slack_file: a [`SlackFile`](/slackblocks/latest/reference/objects/#objects.SlackFile)
            to display in place of `image_url`.

    Throws:
        InvalidUsageError: when one or more of the provided args fails validation,
            or both/neither of `image_url` and `slack_file` are provided.
    """

    def __init__(
        self,
        image_url: str | None = None,
        alt_text: str | None = " ",
        title: Text | str | None = None,
        block_id: str | None = None,
        slack_file: SlackFile | None = None,
    ) -> None:
        super().__init__(type_=BlockType.IMAGE, block_id=block_id)
        if image_url is None and slack_file is None:
            raise MissingRequiredError("ImageBlock requires one of `image_url` or `slack_file`.")
        if image_url is not None and slack_file is not None:
            raise MutualExclusivityError(
                "ImageBlock cannot have both `image_url` and `slack_file`."
            )
        self.image_url = validate_string(
            string=image_url,
            field_name="image_url",
            max_length=IMAGE_IMAGE_URL_MAX_LENGTH,
            allow_none=True,
        )
        self.slack_file = validate_type(slack_file, SlackFile, "slack_file", allow_none=True)
        self.alt_text = validate_string(
            alt_text, field_name="alt_text", max_length=IMAGE_ALT_TEXT_MAX_LENGTH
        )
        self.title = Text.to_text(
            title, force_plaintext=True, max_length=IMAGE_TITLE_MAX_LENGTH, allow_none=True
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "image_url": self.image_url,
                "slack_file": self.slack_file,
                "alt_text": self.alt_text if self.alt_text else None,
                "title": self.title,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ImageBlock:
        """Parse a Slack ``image`` block payload."""
        _require_block_type(data, "image")
        title_raw = data.get("title")
        slack_file_raw = data.get("slack_file")
        return cls(
            image_url=data.get("image_url"),
            alt_text=data.get("alt_text", " "),
            title=Text.from_dict(title_raw) if title_raw is not None else None,
            block_id=data.get("block_id"),
            slack_file=SlackFile.from_dict(slack_file_raw) if slack_file_raw is not None else None,
        )


class InputBlock(Block):
    """
    A block that collects information from users - it can hold a plain-text
    input element, a checkbox element, a radio button element, a select
    menu element, a multi-select menu element, or a datepicker.

    Args:
        label: the name which identifies the input field.
        element: an interactive [Element](/slackblocks/latest/reference/elements)
            (e.g. a text field).
        dispatch_action: whether the [Element](/slackblocks/latest/reference/elements)
            should trigger the sending of a `block_actions` payload.
        block_id: you can use this field to provide a deterministic identifier for the block.
        hint: an optional additional guide on what input the user should provide.
        optional: whether this input field may be empty when the user submits e.g. the modal.

    Throws:
        InvalidUsageError: when any of the provided arguments fail validation.
    """

    def __init__(
        self,
        label: TextLike,
        element: Element,
        dispatch_action: bool = False,
        block_id: str | None = None,
        hint: TextLike | None = None,
        optional: bool = False,
    ) -> None:
        super().__init__(type_=BlockType.INPUT, block_id=block_id)
        self.label = Text.to_text(
            label, force_plaintext=True, max_length=INPUT_LABEL_MAX_LENGTH, allow_none=False
        )
        if not isinstance(element, ALLOWED_INPUT_ELEMENTS):
            raise TypeMismatchError(
                f"InputBlocks can only hold elements of type: {ALLOWED_INPUT_ELEMENTS}"
            )
        self.element = element
        self.dispatch_action = dispatch_action
        self.hint = Text.to_text(
            hint, force_plaintext=True, max_length=INPUT_HINT_MAX_LENGTH, allow_none=True
        )
        self.optional = optional

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "label": self.label,
                "element": self.element,
                "hint": self.hint if self.hint else None,
                "dispatch_action": self.dispatch_action if self.dispatch_action else None,
                "optional": self.optional if self.optional else None,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> InputBlock:
        """Parse a Slack ``input`` block payload.

        Currently raises ``NotImplementedError`` because the nested
        ``element`` requires ``Element.from_dict``, which lands in Phase 7.4b.
        """
        raise NotImplementedError(
            "InputBlock.from_dict requires Element.from_dict, which is not yet "
            "implemented (see issue #208 and the planned Phase 7.4b)."
        )


class MarkdownBlock(Block):
    """
    Displays formatted Markdown text. Unlike the `mrkdwn` text style used in
    [`SectionBlock`](/slackblocks/latest/reference/blocks/#blocks.SectionBlock),
    `MarkdownBlock` uses **GitHub-flavored Markdown** for richer formatting,
    including features like tables and code blocks. Added to Slack in 2024
    for AI / agentic app outputs.
    Supported in messages, modals and App Home, with a cumulative limit of
    12,000 Unicode code points across Markdown blocks in each payload.

    See: <https://api.slack.com/reference/block-kit/blocks#markdown>.

    Args:
        text: the Markdown-formatted text to display (max 12000 characters).
        block_id: accepted for compatibility; Slack ignores it and does not retain it.

    Throws:
        LengthError: if `text` is longer than 12000 characters.
    """

    def __init__(
        self,
        text: str,
        block_id: str | None = None,
    ) -> None:
        super().__init__(type_=BlockType.MARKDOWN, block_id=block_id)
        self.text = validate_string_nonnull(
            text,
            field_name="text",
            max_length=MARKDOWN_TEXT_MAX_LENGTH,
        )

    def _resolve(self) -> dict[str, Any]:
        return {**self._attributes(), "text": self.text}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MarkdownBlock:
        """Parse a Slack ``markdown`` block payload."""
        _require_block_type(data, "markdown")
        if "text" not in data:
            raise MissingRequiredError("MarkdownBlock payload is missing required `text` field.")
        return cls(text=data["text"], block_id=data.get("block_id"))


class RichTextBlock(Block):
    """
    A RichTextBlock is used to provide easier rich text formatting
        than standard markdown text (e.g. in a
        [`SectionBlock`](/slackblocks/latest/reference/blocks/#blocks.SectionBlock))
        and access to text formatting features not available in traditional
        markdown (e.g. strikethrough). See the various rich text elements
        you can include [here](/slackblocks/latest/reference/rich_text).

    Args:
        elements: a single [rich text element](rich_text)
            or a list of those elements.
        block_id: you can use this field to provide a deterministic identifier
            for the block.

    Throws:
        InvalidUsageError: if the elements in `elements` are not valid rich
            text elements.
    """

    def __init__(
        self,
        elements: RichTextObject | list[RichTextObject],
        block_id: str | None = None,
    ) -> None:
        super().__init__(type_=BlockType.RICH_TEXT, block_id=block_id)
        self.elements = coerce_to_list(
            elements,
            (
                RichTextList,
                RichTextCodeBlock,
                RichTextQuote,
                RichTextSection,
            ),
            min_size=1,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "elements": self.elements})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RichTextBlock:
        """Parse a Slack ``rich_text`` block payload.

        Currently raises ``NotImplementedError`` because the rich-text
        object hierarchy has a deeply nested element graph; round-tripping
        is deferred to Phase 7.4c.
        """
        raise NotImplementedError(
            "RichTextBlock.from_dict is not yet implemented; rich-text "
            "round-tripping is scheduled for Phase 7.4c (see issue #208)."
        )


class SectionBlock(Block):
    """
    A section is one of the most flexible blocks available -
    it can be used as a simple text block, or with any of the
    available block elements.

    Section blocks can also optionally be given an "accessory,"
    which is typically one of the interactive
    [Elements](/slackblocks/latest/reference/elements).

    Args:
        text: text to include in the block. Can be a string or `Text` object (of either
            `mrkdwn` or `plaintext` variety). Defaults to markdown if unspecified. One of either
            `text` or `fields` must be provided.
        block_id: you can use this field to provide a deterministic identifier for the block.
        fields: a list of text objects. One of either `text` or `fields` must be provided.
        accessory: an optional [Element](/slackblocks/latest/reference/elements) object
            that will take a secondary place in the block (after or to the side of  `text`
            or `fields`).

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation checks.
    """

    def __init__(
        self,
        text: TextLike | None = None,
        block_id: str | None = None,
        fields: TextLike | list[TextLike] | None = None,
        accessory: Element | None = None,
    ) -> None:
        super().__init__(type_=BlockType.SECTION, block_id=block_id)
        if not text and not fields:
            raise MissingRequiredError(
                "Must supply either `text` or `fields` or `both` to SectionBlock."
            )
        self.text = Text.to_text(text, max_length=SECTION_TEXT_MAX_LENGTH, allow_none=True)
        self.fields: list[Text] | None
        if fields is not None:
            field_list: list[str | Text] = coerce_to_list_nonnull(fields, class_=(str, Text))
            self.fields = [
                Text.to_text_nonnull(field, max_length=SECTION_FIELDS_ITEM_MAX_LENGTH)
                for field in field_list
                if field is not None
            ]
            if len(self.fields) > SECTION_FIELDS_MAX_ITEMS:
                raise LengthError("Section blocks can hold a maximum of ten fields")
        else:
            self.fields = None

        self.accessory = accessory

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "text": self.text if self.text else None,
                "fields": [field for field in self.fields if isinstance(field, Text)]
                if self.fields
                else None,
                "accessory": self.accessory if self.accessory else None,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SectionBlock:
        """Parse a Slack ``section`` block payload.

        Round-trips ``text`` and ``fields``. Raises ``NotImplementedError``
        if an ``accessory`` is present, because the accessory is an
        ``Element`` and ``Element.from_dict`` is not yet implemented
        (Phase 7.4b).
        """
        _require_block_type(data, "section")
        if data.get("accessory") is not None:
            raise NotImplementedError(
                "SectionBlock.from_dict cannot yet parse an `accessory`; "
                "this requires Element.from_dict (Phase 7.4b)."
            )
        text_raw = data.get("text")
        fields_raw = data.get("fields")
        return cls(
            text=Text.from_dict(text_raw) if text_raw is not None else None,
            fields=[Text.from_dict(f) for f in fields_raw] if fields_raw else None,
            accessory=None,
            block_id=data.get("block_id"),
        )


class TableBlock(Block):
    """
    A `TableBlock` displays data in a table format.

    Args:
        rows: a list of lists of `RawText`, `RawNumber` or `RichTextObject` objects.
        column_settings: settings for leading columns; omitted trailing columns use Slack defaults.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: when items in `rows` are not `RawText`, `RawNumber` or `RichTextObject` objects.
        InvalidUsageError: when the number of rows is greater than 100.
        InvalidUsageError: when the number of columns in a row is greater than 20.
        InvalidUsageError: when the number of column_settings is greater than 20.
        LengthError: when displayed cell text exceeds 10,000 Unicode code points.
    """

    def __init__(
        self,
        rows: list[list[RawText | RawNumber | RichTextObject]],
        column_settings: list[ColumnSettings | None] | None = None,
        block_id: str | None = None,
    ) -> None:
        super().__init__(type_=BlockType.TABLE, block_id=block_id)
        # Validate that there is at least one row
        if len(rows) < 1:
            raise LengthError("`rows` must have at least one row.")
        if len(rows) > TABLE_ROWS_MAX_ITEMS:
            raise LengthError("`rows` can have a maximum of 100 items.")
        for row in rows:
            if len(row) > TABLE_COLUMNS_MAX_ITEMS:
                raise LengthError("Each row can have a maximum of 20 cells.")
        # Validate each cell is an allowed type
        self.rows = []
        for row in rows:
            validated_row = []
            for cell in row:
                # Validate cell type
                if not isinstance(cell, ALLOWED_TABLE_CELL_ELEMENTS):
                    raise TypeMismatchError(
                        f"Table cells must be one of {ALLOWED_TABLE_CELL_ELEMENTS}"
                    )
                validated_row.append(cell)
            self.rows.append(validated_row)
        if column_settings and len(column_settings) > TABLE_COLUMN_SETTINGS_MAX_ITEMS:
            raise LengthError("`column_settings` can have a maximum of 20 items.")
        if column_settings is not None:
            for setting in column_settings:
                if setting is not None and not isinstance(setting, ColumnSettings):
                    raise TypeMismatchError("Column settings must be ColumnSettings or None.")
        self.column_settings = column_settings
        if _text_character_count(self._resolve()["rows"]) > TABLE_CONTENT_MAX_LENGTH:
            raise LengthError("Table cell text exceeds the 10,000-character limit.")

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "rows": [[self._resolve_cell(cell) for cell in row] for row in self.rows],
                "column_settings": [
                    setting if setting is not None else {} for setting in self.column_settings
                ]
                if self.column_settings
                else None,
            }
        )

    def _resolve_cell(self, cell: RawText | RawNumber | RichTextObject) -> dict[str, Any]:
        """
        Resolve a table cell to its JSON representation.

        RawText and RawNumber cells are resolved directly.
        RichTextObject cells are wrapped in a rich_text structure.
        """
        if isinstance(cell, (RawText, RawNumber)):
            return cell._resolve()
        else:
            # Wrap RichTextObject in rich_text structure
            return {"type": "rich_text", "elements": [cell._resolve()]}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TableBlock:
        """Parse a Slack ``table`` block payload.

        Currently raises ``NotImplementedError`` because table cells may
        contain rich-text objects whose round-trip parser is deferred to
        Phase 7.4c.
        """
        raise NotImplementedError(
            "TableBlock.from_dict is not yet implemented; round-tripping requires "
            "the rich-text parsers planned for Phase 7.4c (see issue #208)."
        )


class VideoBlock(Block):
    """
    Embeds a video. Used to display video content inside a Slack message,
    modal, or App Home tab.

    See: <https://api.slack.com/reference/block-kit/blocks#video>.

    Note: Slack restricts which domains may be embedded. The server-side
    whitelist (e.g. YouTube, Vimeo) is enforced by Slack on receipt of the
    payload, not by this library; supplying an unsupported URL will result
    in a Slack API error rather than an `InvalidUsageError` at construction.

    Args:
        alt_text: a plain-text summary of the video, used for accessibility
            and notifications (max 2000 chars; may be empty).
        thumbnail_url: a URL pointing to the preview image shown before
            playback. Must be HTTPS in production usage.
        title: the title shown above the video player (plain text, max 200
            chars). A `str` is coerced to `TextType.PLAINTEXT` `Text`.
        video_url: the URL of the video to embed. Must point to a
            Slack-supported provider (see Slack's documentation).
        author_name: optional author name shown beneath the video
            (max 50 chars).
        block_id: an optional deterministic identifier for the block.
        description: optional plain-text description below the video
            (max 200 chars). A `str` is coerced to `TextType.PLAINTEXT`.
        provider_icon_url: an optional URL to the provider's icon.
        provider_name: an optional provider name shown alongside the icon
            (max 50 chars).
        title_url: an optional URL to link the title to.

    Throws:
        LengthError: if any length-constrained string exceeds its limit.
    """

    def __init__(
        self,
        alt_text: str,
        thumbnail_url: str,
        title: TextLike,
        video_url: str,
        author_name: str | None = None,
        block_id: str | None = None,
        description: TextLike | None = None,
        provider_icon_url: str | None = None,
        provider_name: str | None = None,
        title_url: str | None = None,
    ) -> None:
        super().__init__(type_=BlockType.VIDEO, block_id=block_id)
        self.alt_text = validate_string_nonnull(
            alt_text,
            field_name="alt_text",
            max_length=VIDEO_ALT_TEXT_MAX_LENGTH,
        )
        self.thumbnail_url = validate_string_nonnull(
            thumbnail_url,
            field_name="thumbnail_url",
            min_length=1,
            max_length=VIDEO_THUMBNAIL_URL_MAX_LENGTH,
        )
        self.title = Text.to_text(title, force_plaintext=True, max_length=VIDEO_TITLE_MAX_LENGTH)
        self.video_url = validate_string_nonnull(
            video_url, field_name="video_url", min_length=1, max_length=VIDEO_VIDEO_URL_MAX_LENGTH
        )
        self.author_name = validate_string(
            author_name,
            field_name="author_name",
            max_length=VIDEO_AUTHOR_NAME_MAX_LENGTH,
            allow_none=True,
        )
        self.description = Text.to_text(
            description,
            force_plaintext=True,
            max_length=VIDEO_DESCRIPTION_MAX_LENGTH,
            allow_none=True,
        )
        self.provider_icon_url = validate_string(
            provider_icon_url,
            field_name="provider_icon_url",
            max_length=VIDEO_PROVIDER_ICON_URL_MAX_LENGTH,
            allow_none=True,
        )
        self.provider_name = validate_string(
            provider_name,
            field_name="provider_name",
            max_length=VIDEO_PROVIDER_NAME_MAX_LENGTH,
            allow_none=True,
        )
        self.title_url = validate_string(
            title_url,
            field_name="title_url",
            max_length=VIDEO_TITLE_URL_MAX_LENGTH,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "alt_text": self.alt_text,
                "thumbnail_url": self.thumbnail_url,
                "title": self.title,
                "video_url": self.video_url,
                "author_name": self.author_name,
                "description": self.description,
                "provider_icon_url": self.provider_icon_url,
                "provider_name": self.provider_name,
                "title_url": self.title_url,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VideoBlock:
        """Parse a Slack ``video`` block payload."""
        _require_block_type(data, "video")
        required = ("alt_text", "thumbnail_url", "title", "video_url")
        for field in required:
            if field not in data:
                raise MissingRequiredError(
                    f"VideoBlock payload is missing required `{field}` field."
                )
        description_raw = data.get("description")
        return cls(
            alt_text=data["alt_text"],
            thumbnail_url=data["thumbnail_url"],
            title=Text.from_dict(data["title"]),
            video_url=data["video_url"],
            author_name=data.get("author_name"),
            block_id=data.get("block_id"),
            description=Text.from_dict(description_raw) if description_raw is not None else None,
            provider_icon_url=data.get("provider_icon_url"),
            provider_name=data.get("provider_name"),
            title_url=data.get("title_url"),
        )


AlertLevel: TypeAlias = Literal["default", "info", "warning", "error", "success"]


class AlertBlock(Block):
    """
    A severity-labelled alert displayed in a modal or App Home tab.

    See: <https://docs.slack.dev/reference/block-kit/blocks/alert-block>.

    Args:
        text: the text to display in the alert (max 200 chars). Can be a
            string or `Text` object.
        level: the severity of the alert, one of `default`, `info`,
            `warning`, `error`, or `success`.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        text: TextLike,
        level: AlertLevel = "default",
        block_id: str | None = None,
    ) -> None:
        super().__init__(BlockType.ALERT, block_id)
        if level not in {"default", "info", "warning", "error", "success"}:
            raise TypeMismatchError("Unknown alert `level`.")
        self.text = Text.to_text(text, max_length=ALERT_TEXT_MAX_LENGTH)
        self.level = level

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "text": self.text, "level": self.level})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AlertBlock:
        _require_block_type(data, "alert")
        if "text" not in data:
            raise MissingRequiredError("AlertBlock payload is missing required `text` field.")
        return cls(
            text=Text.from_dict(data["text"]),
            level=data.get("level", "default"),
            block_id=data.get("block_id"),
        )


class CardBlock(Block):
    """
    A compact card with text, images, and up to three actions. Cards can
    stand alone or be grouped in a
    [`CarouselBlock`](/slackblocks/latest/reference/blocks/#blocks.CarouselBlock).

    At least one of `hero_image`, `title`, `actions`, or `body` must be
    provided.

    See: <https://docs.slack.dev/reference/block-kit/blocks/card-block>.

    Args:
        hero_image: an `Image` element displayed prominently at the top
            of the card.
        icon: an `Image` element displayed as the card's icon. Cannot be
            combined with `slack_icon`.
        title: the card's title (max 150 chars). Can be a string or `Text` object.
        subtitle: the card's subtitle (max 150 chars). Can be a string or `Text` object.
        body: the card's body text (max 200 chars). Can be a string or `Text` object.
        actions: up to three `Button` elements, serialized in the supplied order.
            Slack right-aligns buttons with primary last. With two buttons,
            danger precedes the other button in that group; with three,
            danger sits at the card's far left.
        slack_icon: a `SlackIcon` naming a Slack-provided icon. Cannot be
            combined with `icon`.
        subtext: additional text displayed at the bottom of the card
            (max 200 chars). Can be a string or `Text` object.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation,
            or both `icon` and `slack_icon` are provided.
    """

    def __init__(
        self,
        hero_image: Image | None = None,
        icon: Image | None = None,
        title: TextLike | None = None,
        subtitle: TextLike | None = None,
        body: TextLike | None = None,
        actions: Button | list[Button] | None = None,
        slack_icon: SlackIcon | None = None,
        subtext: TextLike | None = None,
        block_id: str | None = None,
    ) -> None:
        super().__init__(BlockType.CARD, block_id)
        if icon is not None and slack_icon is not None:
            raise MutualExclusivityError("`icon` and `slack_icon` cannot both be provided.")
        self.actions = coerce_to_list(
            actions, Button, allow_none=True, max_size=CARD_ACTIONS_MAX_ITEMS
        )
        if hero_image is None and title is None and body is None and not self.actions:
            raise MissingRequiredError(
                "CardBlock requires at least one of `hero_image`, `title`, `actions`, or `body`."
            )
        self.hero_image = validate_type(hero_image, Image, "hero_image", allow_none=True)
        self.icon = validate_type(icon, Image, "icon", allow_none=True)
        self.title = Text.to_text(title, max_length=CARD_TITLE_MAX_LENGTH, allow_none=True)
        self.subtitle = Text.to_text(subtitle, max_length=CARD_SUBTITLE_MAX_LENGTH, allow_none=True)
        self.body = Text.to_text(body, max_length=CARD_BODY_MAX_LENGTH, allow_none=True)
        self.slack_icon = validate_type(slack_icon, SlackIcon, "slack_icon", allow_none=True)
        self.subtext = Text.to_text(subtext, max_length=CARD_SUBTEXT_MAX_LENGTH, allow_none=True)

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "hero_image": self.hero_image,
                "icon": self.icon,
                "title": self.title,
                "subtitle": self.subtitle,
                "body": self.body,
                "actions": self.actions,
                "slack_icon": self.slack_icon,
                "subtext": self.subtext,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CardBlock:
        raise NotImplementedError(
            "CardBlock.from_dict requires nested element parsing, which is not implemented."
        )


class CarouselBlock(Block):
    """
    A horizontally scrolling group of between 1 and 10
    [`CardBlocks`](/slackblocks/latest/reference/blocks/#blocks.CardBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/carousel-block>.

    Args:
        elements: a list of between 1 and 10 `CardBlock` objects.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the items in `elements` are not
            `CardBlock` objects, or the number of cards is invalid.
    """

    def __init__(self, elements: list[CardBlock], block_id: str | None = None) -> None:
        super().__init__(BlockType.CAROUSEL, block_id)
        self.elements: list[CardBlock] = coerce_to_list_nonnull(
            elements,
            CardBlock,
            min_size=CAROUSEL_ELEMENTS_MIN_ITEMS,
            max_size=CAROUSEL_ELEMENTS_MAX_ITEMS,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "elements": self.elements})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CarouselBlock:
        raise NotImplementedError(
            "CarouselBlock.from_dict requires nested card parsing, which is not implemented."
        )


ContainerWidth: TypeAlias = Literal["narrow", "standard", "wide", "full"]


class ContainerBlock(Block):
    """
    A titled container grouping up to ten supported child blocks.

    One of `title` or `rich_text_title` must be provided.

    See: <https://docs.slack.dev/reference/block-kit/blocks/container-block>.

    Args:
        child_blocks: a list of between 1 and 10 blocks to display inside
            the container. Supported child block types are actions, context,
            divider, file, header, image, input, rich text, section, table,
            layout, and video blocks.
        title: the container's title (plaintext only; max 150 chars).
        rich_text_title: a `RichTextBlock` used as the container's title in
            place of `title`.
        subtitle: the container's subtitle (max 150 chars). Can be a string
            or `Text` object.
        width: the width of the container, one of `narrow`, `standard`,
            `wide`, or `full`.
        icon: an `Image` element displayed alongside the title.
        is_collapsible: whether the container can be collapsed by the user.
        default_collapsed: whether the container is initially collapsed
            (requires `is_collapsible=True`).
        has_header_divider: whether a divider is shown under the header
            (only valid on non-collapsible containers).
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation,
            or an unsupported child block type is provided.
    """

    _CHILD_TYPES = {
        BlockType.ACTIONS,
        BlockType.CONTEXT,
        BlockType.DIVIDER,
        BlockType.FILE,
        BlockType.HEADER,
        BlockType.IMAGE,
        BlockType.INPUT,
        BlockType.LAYOUT,
        BlockType.RICH_TEXT,
        BlockType.SECTION,
        BlockType.TABLE,
        BlockType.VIDEO,
    }

    def __init__(
        self,
        child_blocks: list[Block],
        title: TextLike | None = None,
        rich_text_title: RichTextBlock | None = None,
        subtitle: TextLike | None = None,
        width: ContainerWidth = "standard",
        icon: Image | None = None,
        is_collapsible: bool = False,
        default_collapsed: bool = False,
        has_header_divider: bool = False,
        block_id: str | None = None,
    ) -> None:
        super().__init__(BlockType.CONTAINER, block_id)
        if title is None and rich_text_title is None:
            raise MissingRequiredError("ContainerBlock requires `title` or `rich_text_title`.")
        if width not in {"narrow", "standard", "wide", "full"}:
            raise TypeMismatchError("Unknown container `width`.")
        if default_collapsed and not is_collapsible:
            raise InvalidUsageError("`default_collapsed` requires `is_collapsible=True`.")
        if has_header_divider and is_collapsible:
            raise InvalidUsageError(
                "`has_header_divider` is only valid on non-collapsible containers."
            )
        self.child_blocks: list[Block] = coerce_to_list_nonnull(
            child_blocks,
            Block,
            min_size=CONTAINER_CHILD_BLOCKS_MIN_ITEMS,
            max_size=CONTAINER_CHILD_BLOCKS_MAX_ITEMS,
        )
        if any(block.type not in self._CHILD_TYPES for block in self.child_blocks):
            raise TypeMismatchError("ContainerBlock contains an unsupported child block type.")
        self.title = Text.to_text(
            title, force_plaintext=True, max_length=CONTAINER_TITLE_MAX_LENGTH, allow_none=True
        )
        self.rich_text_title = validate_type(
            rich_text_title, RichTextBlock, "rich_text_title", allow_none=True
        )
        self.subtitle = Text.to_text(
            subtitle, max_length=CONTAINER_SUBTITLE_MAX_LENGTH, allow_none=True
        )
        self.width = width
        self.icon = validate_type(icon, Image, "icon", allow_none=True)
        self.is_collapsible = is_collapsible
        self.default_collapsed = default_collapsed
        self.has_header_divider = has_header_divider
        from ._layout import validate_composite_depth

        validate_composite_depth(self._resolve())

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "title": self.title,
                "rich_text_title": self.rich_text_title,
                "subtitle": self.subtitle,
                "child_blocks": self.child_blocks,
                "width": self.width,
                "icon": self.icon,
                "is_collapsible": self.is_collapsible,
                "default_collapsed": self.default_collapsed,
                "has_header_divider": self.has_header_divider,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ContainerBlock:
        raise NotImplementedError(
            "ContainerBlock.from_dict requires nested block parsing, which is not implemented."
        )


class ContextActionsBlock(Block):
    """
    Up to five feedback or icon actions displayed as contextual controls.

    See: <https://docs.slack.dev/reference/block-kit/blocks/context-actions-block>.

    Args:
        elements: a list of between 1 and 5 `FeedbackButtons` or
            `IconButton` elements.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the items in `elements` are invalid.
    """

    def __init__(
        self,
        elements: list[FeedbackButtons | IconButton],
        block_id: str | None = None,
    ) -> None:
        super().__init__(BlockType.CONTEXT_ACTIONS, block_id)
        self.elements: list[FeedbackButtons | IconButton] = coerce_to_list_nonnull(
            elements,
            (FeedbackButtons, IconButton),
            min_size=1,
            max_size=CONTEXT_ACTIONS_ELEMENTS_MAX_ITEMS,
        )

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "elements": self.elements})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ContextActionsBlock:
        raise NotImplementedError(
            "ContextActionsBlock.from_dict requires nested element parsing, which is not implemented."
        )


class DataTableBlock(Block):
    """
    A sortable data table containing raw text, raw numbers, or rich text.

    The first row is the header row; header cells cannot contain rich text.

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-table-block>.

    Args:
        rows: a list of between 2 and 201 rows (one header row plus up to
            200 data rows), each a list of between 1 and 20 `RawText`,
            `RawNumber`, or `RichTextBlock` cells. All rows must have the
            same number of columns, and the combined cell text cannot
            exceed 20,000 characters.
        caption: a description of the table for accessibility purposes.
        page_size: the number of rows displayed per page (between 1 and 100).
        row_header_column_index: the (zero-based) index of the column to
            treat as the row header.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        rows: list[list[RawText | RawNumber | RichTextBlock]],
        caption: str,
        page_size: int = 5,
        row_header_column_index: int = 0,
        block_id: str | None = None,
    ) -> None:
        super().__init__(BlockType.DATA_TABLE, block_id)
        if len(rows) < DATA_TABLE_ROWS_MIN_ITEMS or len(rows) > DATA_TABLE_ROWS_MAX_ITEMS:
            raise LengthError("`rows` must contain between 2 and 201 rows.")
        column_count = len(rows[0])
        if (
            column_count < DATA_TABLE_COLUMNS_MIN_ITEMS
            or column_count > DATA_TABLE_COLUMNS_MAX_ITEMS
        ):
            raise LengthError("Data table rows must contain between 1 and 20 columns.")
        for row in rows:
            if len(row) != column_count:
                raise InvalidUsageError("All data table rows must have the same number of columns.")
            for cell in row:
                if not isinstance(cell, RawText | RawNumber | RichTextBlock):
                    raise TypeMismatchError("Unsupported data table cell type.")
                if (
                    isinstance(cell, RawText | RawNumber)
                    and len(cell.text) < DATA_TABLE_CELL_TEXT_MIN_LENGTH
                ):
                    raise LengthError("Data table raw text and numeric labels cannot be empty.")
        if any(isinstance(cell, RichTextBlock) for cell in rows[0]):
            raise TypeMismatchError("Data table header cells cannot contain rich text.")
        self.page_size = validate_int(
            page_size, min_value=DATA_TABLE_PAGE_SIZE_MIN, max_value=DATA_TABLE_PAGE_SIZE_MAX
        )
        self.row_header_column_index = validate_int(
            row_header_column_index,
            min_value=DATA_TABLE_ROW_HEADER_COLUMN_INDEX_MIN,
            max_value=column_count - 1,
        )
        self.caption = validate_string_nonnull(caption, "caption", min_length=1)
        self.rows = rows
        if _text_character_count(resolve(rows)) > DATA_TABLE_CONTENT_MAX_LENGTH:
            raise LengthError("Data table cell text cannot exceed 20,000 total characters.")

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "rows": self.rows,
                "page_size": self.page_size,
                "caption": self.caption,
                "row_header_column_index": self.row_header_column_index,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DataTableBlock:
        raise NotImplementedError(
            "DataTableBlock.from_dict requires nested cell parsing, which is not implemented."
        )


def _text_character_count(value: Any) -> int:
    if isinstance(value, dict):
        if value.get("type") in {"raw_text", "raw_number", "text", "link", "file", "citation"}:
            text = value.get("text")
            return len(text) if isinstance(text, str) else 0
        if value.get("type") in {
            "rich_text",
            "rich_text_section",
            "rich_text_list",
            "rich_text_quote",
            "rich_text_preformatted",
        }:
            return _text_character_count(value.get("elements", []))
        return 0
    if isinstance(value, list):
        return sum(_text_character_count(item) for item in value)
    return 0


class DataVisualizationBlock(Block):
    """
    A pie, bar, area, or line chart rendered by Slack.

    See: <https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block>.

    Args:
        title: the title displayed above the chart (max 50 chars).
        chart: the chart to render, one of `PieChart`, `BarChart`,
            `AreaChart`, or `LineChart`.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(self, title: str, chart: Chart, block_id: str | None = None) -> None:
        super().__init__(BlockType.DATA_VISUALIZATION, block_id)
        self.title = validate_string_nonnull(
            title, "title", min_length=1, max_length=DATA_VISUALIZATION_TITLE_MAX_LENGTH
        )
        if not isinstance(chart, Chart):
            raise TypeMismatchError("`chart` must be a pie, bar, area, or line chart.")
        self.chart = chart

    def _resolve(self) -> dict[str, Any]:
        return resolve({**self._attributes(), "title": self.title, "chart": self.chart})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DataVisualizationBlock:
        raise NotImplementedError(
            "DataVisualizationBlock.from_dict requires nested chart parsing, which is not implemented."
        )


TaskStatus: TypeAlias = Literal["pending", "in_progress", "complete", "error"]


class TaskCardBlock(Block):
    """
    One task, its state, rich-text details or output, and source links.
    Task cards can stand alone or be grouped in a
    [`PlanBlock`](/slackblocks/latest/reference/blocks/#blocks.PlanBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/task-card-block>.

    Args:
        task_id: a unique identifier for the task.
        title: the title of the task.
        details: a `RichTextBlock` describing the task in detail.
        output: a `RichTextBlock` containing the output of the task.
        sources: a list of `URLSource` elements linking to the sources
            used by the task.
        status: the state of the task (required), one of `pending`, `in_progress`,
            `complete`, or `error`. Only tasks in a `PlanBlock` can be `pending`;
            a standalone task card with `pending` status is rejected when placed
            in a message or attachment.
        icon: a Slack-provided icon for the task.
        hide_title: hide the required title to display the details first.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        task_id: str,
        title: str,
        details: RichTextBlock | None = None,
        output: RichTextBlock | None = None,
        sources: list[URLSource] | None = None,
        status: TaskStatus | None = None,
        block_id: str | None = None,
        icon: SlackIcon | None = None,
        hide_title: bool | None = None,
    ) -> None:
        super().__init__(BlockType.TASK_CARD, block_id)
        if status is None:
            raise MissingRequiredError("TaskCardBlock requires a `status`.")
        if status not in {"pending", "in_progress", "complete", "error"}:
            raise TypeMismatchError("Unknown task-card `status`.")
        self.task_id = validate_string_nonnull(task_id, "task_id", min_length=1)
        self.title = validate_string_nonnull(title, "title", min_length=1)
        self.details = validate_type(details, RichTextBlock, "details", allow_none=True)
        self.output = validate_type(output, RichTextBlock, "output", allow_none=True)
        self.sources: list[URLSource] | None = coerce_to_list(sources, URLSource, allow_none=True)
        self.status = status
        self.icon = validate_type(icon, SlackIcon, "icon", allow_none=True)
        self.hide_title = validate_type(hide_title, bool, "hide_title", allow_none=True)

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "task_id": self.task_id,
                "title": self.title,
                "details": self.details,
                "output": self.output,
                "sources": self.sources,
                "status": self.status,
                "icon": validate_type(self.icon, SlackIcon, "icon", allow_none=True),
                "hide_title": validate_type(self.hide_title, bool, "hide_title", allow_none=True),
            }
        )

    def _resolve_for_plan(self) -> dict[str, Any]:
        payload = self._resolve()
        payload.pop("type", None)
        payload.pop("block_id", None)
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TaskCardBlock:
        raise NotImplementedError(
            "TaskCardBlock.from_dict requires nested rich-text parsing, which is not implemented."
        )


class PlanBlock(Block):
    """
    A titled sequence of
    [`TaskCardBlocks`](/slackblocks/latest/reference/blocks/#blocks.TaskCardBlock).

    See: <https://docs.slack.dev/reference/block-kit/blocks/plan-block>.

    Args:
        title: the title of the plan.
        tasks: a list of up to 50 `TaskCardBlock` objects making up the plan
            (required). Each task's `task_id` must be unique within the plan.
        block_id: you can use this field to provide a deterministic identifier for the block.

    Throws:
        InvalidUsageError: if any of the provided arguments fail validation.
    """

    def __init__(
        self,
        title: str,
        tasks: list[TaskCardBlock] | None = None,
        block_id: str | None = None,
    ) -> None:
        super().__init__(BlockType.PLAN, block_id)
        self.title = validate_string_nonnull(title, "title", min_length=1)
        if tasks is None:
            raise MissingRequiredError("PlanBlock requires `tasks`.")
        self.tasks: list[TaskCardBlock] = coerce_to_list_nonnull(
            tasks, TaskCardBlock, max_size=PLAN_TASKS_MAX_ITEMS
        )
        task_ids = [task.task_id for task in self.tasks]
        if len(set(task_ids)) != len(task_ids):
            raise InvalidUsageError("Task IDs must be unique within a PlanBlock.")

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "title": self.title,
                "tasks": [task._resolve_for_plan() for task in self.tasks],
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PlanBlock:
        raise NotImplementedError(
            "PlanBlock.from_dict requires nested task parsing, which is not implemented."
        )


LayoutWidth: TypeAlias = Literal["narrow", "standard", "wide"]
LayoutAlignment: TypeAlias = Literal["start", "center", "end"]
LayoutGridLines: TypeAlias = Literal["none", "rows", "outer"]
LayoutChild: TypeAlias = (
    ActionsBlock
    | AlertBlock
    | CardBlock
    | CarouselBlock
    | ContainerBlock
    | ContextBlock
    | DataTableBlock
    | DataVisualizationBlock
    | DividerBlock
    | FileBlock
    | HeaderBlock
    | ImageBlock
    | InputBlock
    | RichTextBlock
    | SectionBlock
    | TableBlock
    | VideoBlock
)
LayoutFallback: TypeAlias = (
    ContextBlock
    | DividerBlock
    | HeaderBlock
    | ImageBlock
    | RichTextBlock
    | SectionBlock
    | TableBlock
    | VideoBlock
)


class LayoutItem(RenderableMixin):
    """One layout cell containing a supported block.

    Widths are relative weights: narrow 1, standard 2, wide 3. Alignment is
    direction-aware; omit it for fill behavior. The child must also be allowed
    on the enclosing message, modal, or Home surface.

    See: <https://docs.slack.dev/reference/block-kit/blocks/layout-block>.
    """

    _CHILD_TYPES = frozenset(
        {
            "actions",
            "alert",
            "card",
            "carousel",
            "container",
            "context",
            "data_table",
            "data_visualization",
            "divider",
            "file",
            "header",
            "image",
            "input",
            "rich_text",
            "section",
            "table",
            "video",
        }
    )

    def __init__(
        self,
        block: LayoutChild,
        width: LayoutWidth | None = None,
        horizontal_alignment: LayoutAlignment | None = None,
    ) -> None:
        self.block = validate_type(block, Block, "block")
        if self.block.type.value not in self._CHILD_TYPES:
            raise TypeMismatchError("Unsupported layout child block.")
        if width not in (None, "narrow", "standard", "wide"):
            raise TypeMismatchError("Unknown layout item width.")
        if horizontal_alignment not in (None, "start", "center", "end"):
            raise TypeMismatchError("Unknown layout item alignment.")
        self.width = width
        self.horizontal_alignment = horizontal_alignment

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                "block": self.block,
                "width": self.width,
                "horizontal_alignment": self.horizontal_alignment,
            }
        )


class LayoutRow(RenderableMixin):
    """One to three items in source order, with at most one wide-content block.

    A carousel, data table, or data visualization cannot share a row with
    another such block. A data visualization requires more than half the total
    row weight. Alignment belongs to each item, never to the row itself.
    """

    def __init__(self, items: list[LayoutItem]) -> None:
        self.items: list[LayoutItem] = coerce_to_list_nonnull(
            items, LayoutItem, min_size=LAYOUT_ITEMS_MIN_ITEMS, max_size=LAYOUT_ITEMS_MAX_ITEMS
        )
        wide = [
            item
            for item in self.items
            if item.block.type
            in (BlockType.CAROUSEL, BlockType.DATA_TABLE, BlockType.DATA_VISUALIZATION)
        ]
        if len(wide) > 1:
            raise InvalidUsageError("A layout row permits at most one wide-content block.")
        weights = {None: 2, "narrow": 1, "standard": 2, "wide": 3}
        total = sum(weights[item.width] for item in self.items)
        for item in self.items:
            if item.block.type == BlockType.DATA_VISUALIZATION and weights[item.width] * 2 <= total:
                raise InvalidUsageError(
                    "A data visualization requires more than half the row width."
                )

    def _resolve(self) -> dict[str, Any]:
        return resolve({"items": self.items})


class LayoutBlock(Block):
    """A visual grid of one to five rows on messages, modals, and App Home.

    The label is required (1–150 Unicode characters). Slack hides it by default;
    a visible label is bold text without heading semantics. Rows retain source
    order when wrapping, and stack on mobile. Supply stable fallback blocks for
    older clients: Slack never synthesizes them. Omitted optional fields remain
    omitted on input; Slack normalizes an omitted fallback to an empty array.

    See: <https://docs.slack.dev/reference/block-kit/blocks/layout-block>.
    """

    _FALLBACK_TYPES = frozenset(
        {"context", "divider", "header", "image", "rich_text", "section", "table", "video"}
    )

    def __init__(
        self,
        label: str,
        rows: list[LayoutRow],
        *,
        is_label_visible: bool | None = None,
        grid_lines: LayoutGridLines | None = None,
        fallback: list[LayoutFallback] | None = None,
        block_id: str | None = None,
    ) -> None:
        super().__init__(BlockType.LAYOUT, block_id)
        self.label = validate_string_nonnull(
            label, "label", min_length=LAYOUT_LABEL_MIN_LENGTH, max_length=LAYOUT_LABEL_MAX_LENGTH
        )
        self.rows: list[LayoutRow] = coerce_to_list_nonnull(
            rows, LayoutRow, min_size=LAYOUT_ROWS_MIN_ITEMS, max_size=LAYOUT_ROWS_MAX_ITEMS
        )
        self.is_label_visible = validate_type(
            is_label_visible, bool, "is_label_visible", allow_none=True
        )
        if grid_lines not in (None, "none", "rows", "outer"):
            raise TypeMismatchError("Unknown layout grid lines.")
        self.grid_lines = grid_lines
        self.fallback: list[Block] | None = None
        if fallback is not None:
            self.fallback = coerce_to_list_nonnull(list[Block](fallback), Block)
            if any(b.type.value not in self._FALLBACK_TYPES for b in self.fallback):
                raise TypeMismatchError("Unsupported layout fallback block.")
        from ._layout import validate_composite_depth

        validate_composite_depth(self._resolve())

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **self._attributes(),
                "label": self.label,
                "rows": self.rows,
                "is_label_visible": self.is_label_visible,
                "grid_lines": self.grid_lines,
                "fallback": self.fallback,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LayoutBlock:
        raise NotImplementedError(
            "LayoutBlock.from_dict requires nested block parsing, which is not implemented."
        )


AuthProviderFallback: TypeAlias = (
    ContextBlock | DividerBlock | HeaderBlock | ImageBlock | SectionBlock | TableBlock | VideoBlock
)


class AuthProviderBlock(Block):
    """An authentication provider in a modal or App Home tab.

    See: <https://docs.slack.dev/reference/block-kit/blocks/auth-provider-block>.

    Args:
        value: provider identifier, 1–150 characters.
        name: plain-text provider name, 1–75 characters; strings become plain text.
        is_connected: required connection state; explicit False is preserved.
        description: optional plain text, 1–150 characters, shown while disconnected.
        icon_url: optional HTTPS image URL, up to 3000 characters.
        auth_url: optional HTTPS registered-host URL, or development localhost URL.
        disconnect_url: optional URL with the same rules as auth_url.
        connected_identity: connected account name, plain text up to 75 characters.
        connected_context: connected organisation, plain text up to 75 characters.
        accessory: optional overflow; Slack prepends Disconnect and shows four custom options.
        fallback: nonempty stable block list for older clients, or None to omit.
        block_id: stable block identifier, up to 255 characters.

    Slack checks app configuration, registered auth hosts, recipient eligibility and
    delivery-method restrictions. Resend connected identity/context on every view
    update; Slack retains them for at most an hour. Overflow Disconnect interactions
    use the overflow action ID and selected_option.value, without a provider value.
    """

    def __init__(
        self,
        value: str,
        name: TextLike,
        is_connected: bool,
        *,
        description: TextLike | None = None,
        icon_url: str | None = None,
        auth_url: str | None = None,
        disconnect_url: str | None = None,
        connected_identity: TextLike | None = None,
        connected_context: TextLike | None = None,
        accessory: OverflowMenu | None = None,
        fallback: list[
            ContextBlock
            | DividerBlock
            | HeaderBlock
            | ImageBlock
            | SectionBlock
            | TableBlock
            | VideoBlock
        ]
        | None = None,
        block_id: str | None = None,
    ) -> None:
        from slackblocks import _limits as limits
        from slackblocks._auth_provider import plain, url

        super().__init__(BlockType.AUTH_PROVIDER, block_id)
        self.value = validate_string_nonnull(
            validate_type(value, str, "value"),
            "value",
            min_length=limits.AUTH_PROVIDER_VALUE_MIN_LENGTH,
            max_length=limits.AUTH_PROVIDER_VALUE_MAX_LENGTH,
        )
        self.name = plain(name, "name", limits.AUTH_PROVIDER_NAME_MAX_LENGTH)
        self.is_connected = validate_type(is_connected, bool, "is_connected")
        self.description = plain(
            description, "description", limits.AUTH_PROVIDER_DESCRIPTION_MAX_LENGTH, optional=True
        )
        self.icon_url = url(icon_url, "icon_url", localhost=False)
        self.auth_url = url(auth_url, "auth_url", localhost=True)
        self.disconnect_url = url(disconnect_url, "disconnect_url", localhost=True)
        self.connected_identity = plain(
            connected_identity,
            "connected_identity",
            limits.AUTH_PROVIDER_CONNECTED_IDENTITY_MAX_LENGTH,
            optional=True,
        )
        self.connected_context = plain(
            connected_context,
            "connected_context",
            limits.AUTH_PROVIDER_CONNECTED_CONTEXT_MAX_LENGTH,
            optional=True,
        )
        self.accessory = validate_type(accessory, OverflowMenu, "accessory", allow_none=True)
        if self.accessory and self.accessory.action_id in {
            "auth_provider_connect",
            "auth_provider_disconnect",
        }:
            raise InvalidUsageError("Auth provider overflow must use a non-reserved action_id.")
        self.fallback: list[AuthProviderFallback] | None = coerce_to_list(
            fallback,
            (
                ContextBlock,
                DividerBlock,
                HeaderBlock,
                ImageBlock,
                SectionBlock,
                TableBlock,
                VideoBlock,
            ),
            min_size=limits.AUTH_PROVIDER_FALLBACK_MIN_ITEMS,
            allow_none=True,
        )

    def _resolve(self) -> dict[str, Any]:
        # Public Python fields are mutable; validate the current snapshot before sending it.
        checked = AuthProviderBlock(
            self.value,
            self.name,
            self.is_connected,
            description=self.description,
            icon_url=self.icon_url,
            auth_url=self.auth_url,
            disconnect_url=self.disconnect_url,
            connected_identity=self.connected_identity,
            connected_context=self.connected_context,
            accessory=self.accessory,
            fallback=self.fallback,
            block_id=self.block_id,
        )
        return resolve(
            {
                **self._attributes(),
                "value": checked.value,
                "name": checked.name,
                "is_connected": checked.is_connected,
                "description": checked.description,
                "icon_url": checked.icon_url,
                "auth_url": checked.auth_url,
                "disconnect_url": checked.disconnect_url,
                "connected_identity": checked.connected_identity,
                "connected_context": checked.connected_context,
                "accessory": checked.accessory,
                "fallback": checked.fallback,
            }
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AuthProviderBlock:
        """Parse a provider; fallback children use the existing Block.from_dict parsers.

        Those parsers still reject unsupported nested elements and table/rich-text
        inputs explicitly; native construction and serialization support these children.
        """
        _require_block_type(data, "auth_provider")
        for field in ("value", "name", "is_connected"):
            if field not in data:
                raise MissingRequiredError(f"AuthProviderBlock requires {field}.")
        kwargs: dict[str, Any] = {
            key: data[key]
            for key in ("icon_url", "auth_url", "disconnect_url", "block_id")
            if key in data
        }
        for key in ("name", "description", "connected_identity", "connected_context"):
            if key in data:
                kwargs[key] = Text.from_dict(validate_type(data[key], dict, key))
        if "accessory" in data:
            accessory = validate_type(data["accessory"], dict, "accessory")
            if accessory.get("type") != "overflow":
                raise TypeMismatchError("Auth provider accessory must be an overflow menu.")
            if "options" not in accessory:
                raise MissingRequiredError("Overflow requires options.")
            options = validate_type(accessory["options"], list, "accessory.options")
            kwargs["accessory"] = OverflowMenu(
                accessory.get("action_id"),
                [Option.from_dict(validate_type(o, dict, "option")) for o in options],
                ConfirmationDialogue.from_dict(accessory["confirm"])
                if "confirm" in accessory
                else None,
                disabled=accessory.get("disabled"),
                disabled_reason=Text.from_dict(
                    validate_type(accessory["disabled_reason"], dict, "accessory.disabled_reason")
                )
                if accessory.get("disabled_reason") is not None
                else None,
            )
        if "fallback" in data:
            fallback = []
            for child in validate_type(data["fallback"], list, "fallback"):
                child = validate_type(child, dict, "fallback block")
                if child.get("type") not in (
                    "context",
                    "divider",
                    "header",
                    "image",
                    "section",
                    "table",
                    "video",
                ):
                    raise TypeMismatchError("Unsupported auth provider fallback block type.")
                fallback.append(Block.from_dict(child))
            kwargs["fallback"] = fallback
        return cls(value=data["value"], is_connected=data["is_connected"], **kwargs)
