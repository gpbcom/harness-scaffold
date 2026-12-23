from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_page import PlanPage
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from bootstrap_harness.plans.rendering.plan_view import PlanView

SCRIPT = Path(__file__).resolve().parents[3] / ".claude" / "scripts" / "tickets" / "plan.py"
TASKS: List[JsonTypes.Object] = [
    {
        "id": "K01",
        "title": "Tests of the <thing>",
        "agent": "test-writer",
        "depends_on": [],
        "files": ["tests/test_thing.py"],
        "brief": "Write one ```json block <ID>.",
        "done_when": "The tests fail.",
        "wave": 1,
    },
    {
        "id": "K02",
        "title": "The thing | done",
        "agent": "implementer",
        "depends_on": ["K01"],
        "files": ["src/thing.py"],
        "brief": "```\ncode\n```",
        "done_when": "The tests pass.",
        "wave": 2,
    },
]


def a_plan() -> str:
    return f"# Plan\n\n**Plan:** 🟡 Awaiting approval\n\n## Task graph\n\n```json\n{json.dumps(TASKS)}\n```\n"


class TestPlanPage:
    def test_render_writes_the_view_and_folds_the_block(self) -> None:
        rendered = PlanPage().render(a_plan())
        assert PlanView.START in rendered
        assert PlanView.END in rendered
        assert "<details>\n<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>" in rendered
        assert "| 2 | [K02](#k02) | 1 of 1 |" in rendered
        assert "  K01 --> K02" in rendered
        assert "Write one &#96;&#96;&#96;json block &lt;ID>." in rendered
        assert "~~~~text\n```\ncode\n```\n~~~~" in rendered

    def test_render_keeps_the_task_graph(self) -> None:
        rendered = PlanPage().render(a_plan())
        assert PlanReader().read_graph(rendered)[1] == TASKS

    def test_render_again_changes_nothing(self) -> None:
        rendered = PlanPage().render(a_plan())
        assert PlanPage().render(rendered) == rendered

    @pytest.mark.parametrize("line", ["# comment", "   ## comment", "######", "#"])
    def test_a_text_with_a_heading_like_line_is_fenced(self, line: str) -> None:
        text = f"Interface:\n{line}\nend"
        assert PlanView()._prose(text) == f"~~~~text\n{text}\n~~~~"

    @pytest.mark.parametrize("line", ["#comment", "    # indented code", "a # b", "####### seven"])
    def test_a_text_without_a_heading_line_is_not_fenced(self, line: str) -> None:
        assert "~~~~" not in PlanView()._prose(f"Interface:\n{line}\nend")

    @pytest.mark.parametrize(
        "text",
        [
            "# Plan\n",
            f"```json\n{json.dumps(TASKS)}\n```\n\n```json\n[]\n```\n",
            "```json\n[1, 2\n```\n",
            '```json\n[{"id": "K01"}]\n```\n',
        ],
    )
    def test_a_plan_whose_block_cannot_be_read_is_refused(self, text: str) -> None:
        with pytest.raises(SEPlanError):
            PlanPage().render(text)

    def test_a_bad_ticket_is_refused_by_the_command(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "check", "--ticket", "X1"], capture_output=True, text=True, check=False
        )
        assert result.returncode == 2
        assert "Invalid ticket: 'X1'. Must look like T1.07." in result.stderr
