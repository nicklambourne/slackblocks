"""
Views are app-customized visual areas within modals and Home tabs.

See: <https://api.slack.com/reference/surfaces/views>.
"""

from __future__ import annotations

from enum import Enum
from json import dumps
from typing import Any

from slackblocks._core import resolve
from slackblocks._layout import descendants
from slackblocks._limits import (
    HOME_DATA_VISUALIZATIONS_MAX_ITEMS,
    MARKDOWN_TOTAL_TEXT_MAX_LENGTH,
    VIEW_BLOCKS_MAX_ITEMS,
    VIEW_CALLBACK_ID_MAX_LENGTH,
    VIEW_CLOSE_MAX_LENGTH,
    VIEW_EXTERNAL_ID_MAX_LENGTH,
    VIEW_PRIVATE_METADATA_MAX_LENGTH,
    VIEW_SUBMIT_MAX_LENGTH,
    VIEW_TITLE_MAX_LENGTH,
)
from slackblocks._surfaces import block_type, validate_surface_blocks
from slackblocks.blocks import Block
from slackblocks.errors import LengthError, MissingRequiredError
from slackblocks.objects import Text, TextLike
from slackblocks.utils import coerce_to_list, validate_string


class ViewType(Enum):
    MODAL = "modal"
    HOME = "home"


class View:
    """
    Base class for Slack app surfaces -- the visual areas an app can populate
    with blocks. Concrete subclasses are
    [`ModalView`](/slackblocks/latest/reference/views/#views.ModalView) (for
    pop-up modals) and
    [`HomeTabView`](/slackblocks/latest/reference/views/#views.HomeTabView)
    (for the per-user App Home tab).

    See: <https://api.slack.com/reference/surfaces/views>.

    Args:
        type: one of the `ViewType` enum members. Concrete subclasses set
            this for you; in practice you should construct `ModalView` or
            `HomeTabView` rather than `View` directly.
        blocks: up to 100 blocks that make up the contents of the view.
        private_metadata: a string (max 3000 characters) that will be sent
            back to your app in any view-related interaction payloads.
            Useful for stashing per-view server-side context.
        callback_id: an identifier (max 255 characters) for distinguishing
            this view's submissions from other views your app exposes.
        external_id: a custom identifier that is unique within the views of
            a given Slack team (max 255 characters). Slack uses it to find
            views your app has previously published.

    Throws:
        InvalidUsageError: if any of the validation checks fail.
    """

    def __init__(
        self,
        type: ViewType,
        blocks: Block | list[Block],
        private_metadata: str | None = None,
        callback_id: str | None = None,
        external_id: str | None = None,
    ) -> None:
        self.type_ = type.value
        blocks_list = coerce_to_list(blocks, class_=Block, max_size=VIEW_BLOCKS_MAX_ITEMS)
        assert blocks_list is not None
        self.blocks = blocks_list
        self._validate_blocks()
        self.private_metadata = validate_string(
            private_metadata,
            field_name="private_metadata",
            max_length=VIEW_PRIVATE_METADATA_MAX_LENGTH,
            allow_none=True,
        )
        self.callback_id = validate_string(
            callback_id,
            field_name="callback_id",
            max_length=VIEW_CALLBACK_ID_MAX_LENGTH,
            allow_none=True,
        )
        self.external_id = validate_string(
            external_id,
            field_name="external_id",
            max_length=VIEW_EXTERNAL_ID_MAX_LENGTH,
            allow_none=True,
        )

    def _validate_blocks(self) -> list[dict[str, Any]]:
        blocks: list[Block] | None = coerce_to_list(
            self.blocks, class_=Block, max_size=VIEW_BLOCKS_MAX_ITEMS
        )
        assert blocks is not None
        rendered = [resolve(block) for block in blocks]
        validate_surface_blocks(rendered, ViewType(self.type_).value)
        if self.type_ == ViewType.HOME.value:
            charts = sum(
                block.get("type") == "data_visualization" for block in descendants(rendered)
            )
            if charts > HOME_DATA_VISUALIZATIONS_MAX_ITEMS:
                raise LengthError("A Home tab may contain at most six data visualization blocks.")
        markdown = sum(
            len(block["text"]) for block in descendants(rendered) if block.get("type") == "markdown"
        )
        if markdown > MARKDOWN_TOTAL_TEXT_MAX_LENGTH:
            raise LengthError("Markdown text exceeds the view-wide 12,000-character limit.")
        return rendered

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                "type": self.type_,
                "blocks": self._validate_blocks(),
                "private_metadata": self.private_metadata if self.private_metadata else None,
                "callback_id": self.callback_id if self.callback_id else None,
                "external_id": self.external_id if self.external_id else None,
            }
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a fresh Slack-shaped dictionary, validating the resolved payload."""
        return self._resolve()

    def __repr__(self) -> str:
        return dumps(self._resolve(), indent=4)


class ModalView(View):
    """
    Modal views are used with the `views.open`, `views.update` and `views.push`
        Slack Web API methods.

    See: <https://api.slack.com/reference/surfaces/views#modal>

    Args:
        title: heading that appears at the top left of the view.
        blocks: a list of blocks (max 100) that define the content of the view.
        close: the text of the close button (max 24 chars) in the view.
            Must be `Text.PLAINTEXT`.
        submit: the text of the submit button (max 24 chars) in the view.
            Must be `Text.PLAINTEXT`.
        private_metadata: a string (max 3000 chars) that will be sent to your app
            in `view_submission`.
        callback_id: A string that will identify submissions of this view.
        clear_on_close: when `True` all views in the model will be cleared when
            it is closed.
        notify_on_close: when `True` a `view_closed` event will be sent when the
            modal is closed.
        external_id: A custom identifier that is unique within the views of a
            given Slack team.
        submit_disabled: disables submission until inputs are completed in workflow
            configuration modals only. Omit for ordinary `views.open`/`views.push`
            modals; even an explicit false wire field is not supported there.
            See [configuration modals](https://docs.slack.dev/reference/views/modal-views/).
            This general value cannot infer its receiving workflow context.
    """

    def __init__(
        self,
        title: TextLike,
        blocks: Block | list[Block],
        close: TextLike | None = None,
        submit: TextLike | None = None,
        private_metadata: str | None = None,
        callback_id: str | None = None,
        clear_on_close: bool | None = False,
        notify_on_close: bool | None = False,
        external_id: str | None = None,
        submit_disabled: bool | None = False,
    ) -> None:
        super().__init__(
            type=ViewType.MODAL,
            blocks=blocks,
            private_metadata=private_metadata,
            callback_id=callback_id,
            external_id=external_id,
        )
        self.title = Text.to_text_nonnull(
            title, force_plaintext=True, max_length=VIEW_TITLE_MAX_LENGTH
        )
        self.close = Text.to_text(
            close, force_plaintext=True, max_length=VIEW_CLOSE_MAX_LENGTH, allow_none=True
        )
        self.submit = Text.to_text(
            submit, force_plaintext=True, max_length=VIEW_SUBMIT_MAX_LENGTH, allow_none=True
        )
        if self.submit is None and any(
            block_type(block) == "input" for block in descendants([resolve(b) for b in self.blocks])
        ):
            raise MissingRequiredError("submit is required when a modal contains an input block")
        self.clear_on_close = clear_on_close
        self.notify_on_close = notify_on_close
        self.submit_disabled = submit_disabled

    def _resolve(self) -> dict[str, Any]:
        return resolve(
            {
                **super()._resolve(),
                "title": self.title,
                "close": self.close if self.close else None,
                "submit": self.submit if self.submit else None,
                "clear_on_close": self.clear_on_close if self.clear_on_close else None,
                "notify_on_close": self.notify_on_close if self.notify_on_close else None,
                "submit_disabled": self.submit_disabled if self.submit_disabled else None,
            }
        )


class HomeTabView(View):
    """
    `HomeTabViews` are used with the `views.publish` Web API method.

    See: <https://api.slack.com/reference/surfaces/views#home>.

    Args:
        blocks: A list of blocks that defines the content of the view (max 100).
        private_metadata: a string (max 3000 chars) that will be sent to your app
            in `view_submission`.
        callback_id: A string that will identify submissions of this view.
        external_id: A custom identifier that is unique within the views of a
            given Slack team.
    """

    def __init__(
        self,
        blocks: Block | list[Block],
        private_metadata: str | None = None,
        callback_id: str | None = None,
        external_id: str | None = None,
    ) -> None:
        super().__init__(
            type=ViewType.HOME,
            blocks=blocks,
            private_metadata=private_metadata,
            callback_id=callback_id,
            external_id=external_id,
        )
