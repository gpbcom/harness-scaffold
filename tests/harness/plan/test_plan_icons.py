from __future__ import annotations

# Standard library imports
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.rendering.plan_page import PlanPage
from bootstrap_harness.plans.rendering.plan_view import PlanView
from bootstrap_harness.plans.rendering.plan_writer import PlanWriter

REPOSITORY = Path(__file__).resolve().parents[3]
TICKET = "T9.99"
GRAPH: List[JsonTypes.Object] = [
    {
        "id": "K01",
        "title": "Tests of the thing",
        "agent": "test-writer",
        "depends_on": [],
        "files": ["tests/test_thing.py"],
        "brief": "Write the tests.",
        "done_when": "They fail.",
        "wave": 1,
    },
    {
        "id": "K02",
        "title": "Build the thing",
        "agent": "implementer",
        "depends_on": ["K01"],
        "files": ["src/thing.py"],
        "brief": "Write the code.",
        "done_when": "They pass.",
        "wave": 2,
    },
]
ANSWER: JsonTypes.Object = {
    "summary": "What the plan does.",
    "assumptions": ["An assumption of the planner."],
    "tasks": [{**task, "interface": ""} for task in GRAPH],
}
PLAIN = [
    ("## 🌊 Waves", "## Waves"),
    ("## 🕸️ Dependency graph", "## Dependency graph"),
    ("## 🔧 Tasks", "## Tasks"),
]


def an_old_page() -> str:
    """A page whose view was written before the icons: plain headings."""
    text = PlanPage().render(f"# Plan\n\n## Task graph\n\n```json\n{json.dumps(GRAPH)}\n```\n")
    for icon, plain in PLAIN:
        text = text.replace(icon, plain)
    return text


class TestPlanIcons:
    def test_the_view_headings_take_the_icons_of_the_list(self) -> None:
        view = PlanView().render_view(GRAPH)
        assert "## 🌊 Waves\n" in view
        assert "## 🕸️ Dependency graph\n" in view
        assert "## 🔧 Tasks\n" in view

    def test_the_task_headings_are_unchanged(self) -> None:
        view = PlanView().render_view(GRAPH)
        assert '### <a id="k01"></a>K01: Tests of the thing' in view
        assert '### <a id="k02"></a>K02: Build the thing' in view

    @pytest.mark.parametrize("heading", ["## Waves", "## 🌊 Waves"])
    def test_a_waves_section_is_found_with_or_without_an_icon(self, heading: str) -> None:
        text = f"# Plan\n\n{heading}\n\n| a |\n\n## Task graph\n"
        found = PlanPage.OLD_WAVES.search(text)
        assert found is not None
        assert found.group(0).startswith(heading)
        assert "## Task graph" not in found.group(0)

    @pytest.mark.parametrize("heading", ["## Task graph", "## 🕸️ Task graph"])
    def test_the_task_graph_heading_is_found_with_or_without_an_icon(self, heading: str) -> None:
        found = PlanPage.TASK_GRAPH.search(f"# Plan\n\n{heading}\n\n```json\n[]\n```\n")
        assert found is not None
        assert found.start() == len("# Plan\n\n")

    def test_the_writer_headings_and_title_take_the_icons(self) -> None:
        text = PlanWriter().text(TICKET, "A title", ANSWER, ["From the ticket."])
        assert text.startswith(f"# 🎫 {TICKET}: A title\n")
        assert "\n## 📑 Summary\n" in text
        assert "\n## 🧐 Assumptions\n" in text
        assert "\n## 🕸️ Task graph\n" in text
        assert "**Plan:** 🟡 Awaiting approval" in text

    @pytest.mark.parametrize("title_line", [f"# {TICKET}: A title", f"# 🎫 {TICKET}: A title"])
    @pytest.mark.parametrize("assumptions_heading", ["## Assumptions", "## 🧐 Assumptions"])
    def test_the_writer_reads_a_ticket_with_or_without_icons(
        self, tmp_path: Path, title_line: str, assumptions_heading: str
    ) -> None:
        folder = tmp_path / "docs" / "tickets" / TICKET
        folder.mkdir(parents=True)
        ticket_text = f"{title_line}\n\n{assumptions_heading}\n\n- The ticket assumption.\n\n## Other\n\nText.\n"
        (folder / "TICKET.md").write_text(ticket_text, encoding="utf-8")
        PlanWriter().write(tmp_path, TICKET, ANSWER)
        plan = (folder / "PLAN.md").read_text(encoding="utf-8")
        assert plan.splitlines()[0].endswith(f"{TICKET}: A title")
        assert "- The ticket assumption." in plan

    def test_a_page_without_the_icons_is_not_out_of_date(self) -> None:
        old = an_old_page()
        rendered = PlanPage().render(old)
        assert "## Waves" in old
        assert PlanPage().same_view(old, rendered)

    def test_a_page_equal_to_its_rendering_is_not_out_of_date(self) -> None:
        rendered = PlanPage().render(an_old_page())
        assert PlanPage().same_view(rendered, rendered)

    def test_a_page_whose_task_line_differs_is_out_of_date(self) -> None:
        old = an_old_page()
        rendered = PlanPage().render(old)
        changed = old.replace("| 2 | [K02](#k02) Build the thing", "| 2 | [K02](#k02) Build another thing")
        assert changed != old
        assert not PlanPage().same_view(changed, rendered)

    def test_the_check_command_accepts_a_view_written_before_the_icons(self, tmp_path: Path) -> None:
        shutil.copytree(
            REPOSITORY / ".claude" / "scripts",
            tmp_path / ".claude" / "scripts",
            ignore=shutil.ignore_patterns("__pycache__", "tests"),
        )
        folder = tmp_path / "docs" / "tickets" / TICKET
        folder.mkdir(parents=True)
        (folder / "PLAN.md").write_text(an_old_page(), encoding="utf-8")
        script = tmp_path / ".claude" / "scripts" / "tickets" / "plan.py"
        result = subprocess.run(
            [sys.executable, str(script), "check", "--ticket", TICKET],
            capture_output=True,
            text=True,
            check=False,
            cwd=tmp_path,
        )
        assert result.stdout == ""
        assert result.returncode == 0
