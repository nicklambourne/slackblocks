from __future__ import annotations

import pytest

from slackblocks import (
    AreaChart,
    AxisConfig,
    BarChart,
    ChartSegment,
    ContainerBlock,
    DataPoint,
    DataSeries,
    DataVisualizationBlock,
    HomeTabView,
    LayoutBlock,
    LayoutItem,
    LayoutRow,
    LineChart,
    Modal,
    PieChart,
)
from slackblocks.blocks import DividerBlock, SectionBlock
from slackblocks.errors import LengthError

from .utils import fetch_sample


def test_modal_with_blocks() -> None:
    modal = Modal(
        title="Hello, world!",
        close="Close button",
        submit="Submit button",
        blocks=[
            SectionBlock(text="first section block", block_id="1"),
            DividerBlock(block_id="2"),
            SectionBlock(text="second section block", block_id="3"),
        ],
    )
    assert fetch_sample("views/modal_with_blocks.json") == repr(modal)


def test_hometab_view() -> None:
    view = HomeTabView(blocks=[SectionBlock(text="Example Block", block_id="fake_id")])
    assert fetch_sample("views/hometab_view.json") == repr(view)


def test_to_dict() -> None:
    modal = Modal(
        title="Hello, world!",
        close="Close button",
        submit="Submit button",
        blocks=[SectionBlock(text="first section block", block_id="1")],
    )
    assert modal.to_dict() == {
        "type": "modal",
        "title": {"type": "plain_text", "text": "Hello, world!"},
        "close": {"type": "plain_text", "text": "Close button"},
        "submit": {"type": "plain_text", "text": "Submit button"},
        "blocks": [
            {
                "type": "section",
                "block_id": "1",
                "text": {
                    "type": "mrkdwn",
                    "text": "first section block",
                },
            }
        ],
    }


def test_hometab_view_accepts_no_blocks() -> None:
    assert HomeTabView(blocks=[])._resolve()["blocks"] == []


def test_home_chart_limit_is_separate_from_the_top_level_limit() -> None:
    charts = [
        DataVisualizationBlock("Chart", PieChart([ChartSegment("A", 1)]), block_id=f"chart_{i}")
        for i in range(7)
    ]
    dividers = [DividerBlock(block_id=f"d_{i}") for i in range(95)]
    view = HomeTabView(blocks=[*charts[:6], *dividers[:94]])
    assert len(view.to_dict()["blocks"]) == 100
    with pytest.raises(LengthError):
        HomeTabView(blocks=[*charts[:6], *dividers])
    view.blocks[6] = charts[6]
    with pytest.raises(LengthError, match="six"):
        view.to_dict()


def test_home_accepts_six_charts_of_mixed_kinds() -> None:
    def series() -> list[DataSeries]:
        return [DataSeries("Work", [DataPoint("Mon", 1), DataPoint("Tue", 2)])]

    axis = AxisConfig(["Mon", "Tue"])
    charts = [
        PieChart([ChartSegment("Work", 1)]),
        LineChart(series(), axis),
        BarChart(series(), axis),
        AreaChart(series(), axis),
        PieChart([ChartSegment("Review", 2)]),
        PieChart([ChartSegment("Shipped", 3)]),
    ]
    blocks = [
        DataVisualizationBlock(f"Report {i}", chart, block_id=f"chart_{i}")
        for i, chart in enumerate(charts)
    ]
    assert len(HomeTabView(blocks=blocks).to_dict()["blocks"]) == 6


def test_home_counts_charts_inside_container_layouts() -> None:
    chart = DataVisualizationBlock("Chart", PieChart([ChartSegment("A", 1)]))
    layout = LayoutBlock("Grid", [LayoutRow([LayoutItem(chart)])])
    nested = ContainerBlock(title="Report", child_blocks=[layout])
    view = HomeTabView(blocks=[chart] * 5 + [nested])
    assert len(view.to_dict()["blocks"]) == 6
    with pytest.raises(LengthError, match="six"):
        HomeTabView(blocks=[chart] * 6 + [nested])
