from __future__ import annotations

import ast
import json
import re
import runpy
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
USING_BLOCKS = REPO_ROOT / "docs/docs/usage/using_blocks.mdx"

# Block sections in using_blocks.mdx whose Python snippet cannot be executed
# and compared against one JSON tab by this harness. Higher-level components
# have multiple examples rather than one block plus one JSON tab; other
# implementations exercise their native helpers in their component tests.
EXCLUDED_SECTIONS: set[str] = {"Higher-Level Components"}
# Prose-only guidance is checked separately so adding an executable example
# cannot silently bypass the block-example harness. Layout code lives in the
# Recipe Book and is executed by docs/scripts/check_recipe_examples.py.
NARRATIVE_SECTIONS = {
    "Ownership and edits",
    "Omission and defaults",
    "Layout grids",
    "Choosing a receiving surface",
}

PYTHON_FENCE = re.compile(r"```python\n(.*?)```", re.DOTALL)
JSON_FENCE = re.compile(r"```json\n(.*?)```", re.DOTALL)
HEADING = re.compile(r"^## (.+)$", re.MULTILINE)


def block_sections() -> list[pytest.param]:
    """Extract (python snippet, JSON tab) pairs from every block section."""
    text = USING_BLOCKS.read_text(encoding="utf-8")
    headings = list(HEADING.finditer(text))
    sections = []
    for heading, next_heading in zip(headings, [*headings[1:], None], strict=True):
        title = heading.group(1)
        if title in EXCLUDED_SECTIONS | NARRATIVE_SECTIONS:
            continue
        body = text[heading.end() : next_heading.start() if next_heading else len(text)]
        code = PYTHON_FENCE.search(body)
        expected = JSON_FENCE.search(body)
        if code and expected:
            sections.append(pytest.param(code.group(1), json.loads(expected.group(1)), id=title))
    return sections


def evaluate_snippet(code: str) -> Any:
    """Run a documentation snippet and return the value of its final expression."""
    module = ast.parse(code)
    *statements, last = module.body
    assert isinstance(last, ast.Expr), "snippet must end with a block expression"
    namespace: dict[str, Any] = {}
    exec(compile(ast.Module(body=statements, type_ignores=[]), "<docs>", "exec"), namespace)
    return eval(compile(ast.Expression(body=last.value), "<docs>", "eval"), namespace)


def test_section_hello_example_matches_the_documented_json() -> None:
    namespace = runpy.run_path(REPO_ROOT / "docs/examples/python/section_hello.py")
    expected = json.loads(
        (REPO_ROOT / "docs/examples/section_hello.json").read_text(encoding="utf-8")
    )
    assert namespace["payload"] == expected


def test_every_block_section_is_covered() -> None:
    """Every block section in the guide must be picked up by the harness."""
    titles = HEADING.findall(USING_BLOCKS.read_text(encoding="utf-8"))
    covered = {parameters.id for parameters in block_sections()}
    assert covered == set(titles) - EXCLUDED_SECTIONS - NARRATIVE_SECTIONS


def test_narrative_sections_do_not_hide_executable_examples() -> None:
    text = USING_BLOCKS.read_text(encoding="utf-8")
    headings = list(HEADING.finditer(text))
    for heading, next_heading in zip(headings, [*headings[1:], None], strict=True):
        if heading.group(1) not in NARRATIVE_SECTIONS:
            continue
        body = text[heading.end() : next_heading.start() if next_heading else len(text)]
        assert PYTHON_FENCE.search(body) is None
        assert JSON_FENCE.search(body) is None


@pytest.mark.parametrize(("code", "expected"), block_sections())
def test_block_section_matches_the_documented_json(code: str, expected: Any) -> None:
    block = evaluate_snippet(code)
    assert json.loads(repr(block)) == expected


def test_button_prompt_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/agent-prompts.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<button-prompt-docs>", "exec"), {})
    wire = json.loads(capsys.readouterr().out)
    assert wire["agent_prompt"] == "Summarize this incident."
    assert wire["agent_prompt_display"] == "Incident summary"
    assert wire["action_id"] == "summarize_incident"


def test_channel_tab_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/channel-tabs.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<channel-tab-docs>", "exec"), {})
    assert json.loads(capsys.readouterr().out) == {
        "type": "channel",
        "channel_id": "C0261C65XNY",
        "tab_id": "code",
    }


def test_auth_provider_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/auth-provider.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<auth-provider-docs>", "exec"), {})
    wire = json.loads(capsys.readouterr().out)
    assert wire["type"] == "auth_provider"
    assert wire["is_connected"] is False
    assert wire["name"] == {"type": "plain_text", "text": "GitHub"}


def test_rich_text_style_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/rich-text-styles.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<rich-text-style-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))


def test_rich_text_date_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/rich-text-dates.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<rich-text-style-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))


def test_static_search_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/static-search.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<static-search-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))


def test_task_icons_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/task-icons.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<task-icons-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))


def test_inline_styles_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/inline-styles.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<inline-styles-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))


def test_rich_text_citations_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/rich-text-citations.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<rich-text-citations-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))


def test_disabled_controls_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/disabled-controls.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<disabled-controls-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))


def test_rich_text_references_example(capsys) -> None:
    source = (REPO_ROOT / "docs/docs/usage/rich-text-references.mdx").read_text(encoding="utf-8")
    code = PYTHON_FENCE.search(source)
    assert code is not None
    exec(compile(code.group(1), "<rich-text-style-docs>", "exec"), {})
    expected = re.search(r"```json\n([\s\S]*?)\n```", source)
    assert expected is not None
    assert json.loads(capsys.readouterr().out) == json.loads(expected.group(1))
