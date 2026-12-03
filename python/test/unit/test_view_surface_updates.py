import pytest

from slackblocks import HomeTabView, LengthError, MarkdownBlock, Modal, TypeMismatchError
from slackblocks.blocks import FileBlock


@pytest.mark.parametrize("factory", [HomeTabView, lambda blocks: Modal("Review", blocks)])
def test_view_revalidates_markdown_after_editing_a_child(factory):
    first = MarkdownBlock("😀" * 6000)
    second = MarkdownBlock("😀" * 6000)
    view = factory([first, second])
    assert len(view.to_dict()["blocks"]) == 2
    second.text += "😀"
    with pytest.raises(LengthError):
        view.to_dict()
    with pytest.raises(LengthError):
        repr(view)
    second.text = "Updated"
    assert view.to_dict()["blocks"][1]["text"] == "Updated"


@pytest.mark.parametrize("factory", [HomeTabView, lambda blocks: Modal("Review", blocks)])
def test_view_revalidates_replaced_block_collection(factory):
    view = factory([MarkdownBlock("Allowed")])
    view.blocks.append(FileBlock(external_id="synthetic"))
    with pytest.raises(TypeMismatchError):
        view.to_dict()
