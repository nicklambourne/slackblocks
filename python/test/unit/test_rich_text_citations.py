import json

import pytest

from slackblocks import (
    MessageCitationDetails,
    RichTextCitation,
    RichTextCodeBlock,
    RichTextList,
    RichTextQuote,
    RichTextSection,
    WebCitationDetails,
)
from slackblocks.errors import TypeMismatchError


def test_citation_placement_and_timestamp():
    value = RichTextCitation(
        "https://example.com", "Source", MessageCitationDetails("C123", "1701000042.010000")
    )
    section = RichTextSection(value)
    for parent in [section, RichTextQuote(value)]:
        assert json.loads(str(parent))["elements"][0]["details"] == {
            "citation_type": "message",
            "channel": "C123",
            "message_ts": "1701000042.010000",
        }
    listing = RichTextList(style="bullet", elements=[section])
    assert "index" not in json.loads(str(listing))["elements"][0]["elements"][0]
    with pytest.raises(TypeMismatchError):
        RichTextCodeBlock(value)


@pytest.mark.parametrize("index", [True, "1", float("nan"), float("inf"), float("-inf")])
def test_citation_revalidates_index(index):
    value = RichTextCitation("https://example.com", "Source", WebCitationDetails("Slack"))
    value.index = index
    with pytest.raises(TypeMismatchError):
        str(value)
