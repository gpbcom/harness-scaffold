from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.helpers import a_plan


class TestPlanIcons:
    def _changed(self) -> DocumentIconCatalog:
        return DocumentIconCatalog.model_validate(
            {
                "icons": [
                    {
                        "name": "awaiting",
                        "group": "state",
                        "icon": "⏳",
                        "words": ["Awaiting approval", "Awaiting code review"],
                    },
                    {"name": "approved", "group": "state", "icon": "✅", "words": ["Approved", "ready"]},
                    {"name": "ticket", "group": "kind", "icon": "🏷️", "words": ["ticket"]},
                    {"name": "wave", "group": "section", "icon": "🌀", "words": ["wave"]},
                    {"name": "dependency-graph", "group": "section", "icon": "🧭", "words": ["dependency graph"]},
                    {"name": "task", "group": "section", "icon": "🛠️", "words": ["task"]},
                ]
            }
        )

    def test_the_two_status_lines_keep_their_text(self, tmp_path: Path) -> None:
        plan = TicketPlanFile(tmp_path)
        assert plan.awaiting_line() == "**Plan:** 🟡 Awaiting approval"
        assert plan.approved_line() == "**Plan:** 🟢 Approved"

    def test_write_puts_the_awaiting_line_first_and_the_ticket_title(self, tmp_path: Path) -> None:
        plan = TicketPlanFile(tmp_path)
        plan.write("A title", a_plan())
        lines = plan.path.read_text(encoding="utf-8").splitlines()
        assert lines[0] == plan.awaiting_line()
        assert f"# 🎫 Plan of {tmp_path.name}: A title" in lines

    def test_render_writes_the_icons_of_its_sections_and_its_task_headings(self, tmp_path: Path) -> None:
        tasks = a_plan()
        page = TicketPlanFile(tmp_path).render([tasks[:2], tasks[2:4], tasks[4:]])
        assert "## 🌊 Waves" in page
        assert "## 🕸️ Dependency graph" in page
        assert "## 🔧 Tasks" in page
        for task in tasks:
            assert f"### 🔧 {task.id}: {task.title}" in page

    def test_approved_is_true_only_when_the_first_line_is_the_approved_line(self, tmp_path: Path) -> None:
        plan = TicketPlanFile(tmp_path)
        plan.write("A title", a_plan())
        assert not plan.approved()
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        assert plan.approved()

    @pytest.mark.parametrize("first", ["**Plan:** 🟢 approved", "**Plan:** Approved", "**Plan:**  🟢 Approved", ""])
    def test_a_first_line_that_is_not_exactly_the_approved_line_is_not_approval(
        self, tmp_path: Path, first: str
    ) -> None:
        plan = TicketPlanFile(tmp_path)
        plan.write("A title", a_plan())
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), first, 1), encoding="utf-8")
        assert not plan.approved()

    def test_void_writes_the_awaiting_line(self, tmp_path: Path) -> None:
        plan = TicketPlanFile(tmp_path)
        plan.write("A title", a_plan())
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        plan.void()
        assert plan.path.read_text(encoding="utf-8").splitlines()[0] == plan.awaiting_line()

    def test_a_changed_catalog_writes_the_new_icons(self, tmp_path: Path) -> None:
        plan = TicketPlanFile(tmp_path, icons=DocumentIcons(catalog=self._changed()))
        plan.write("A title", a_plan())
        text = plan.path.read_text(encoding="utf-8")
        assert plan.awaiting_line() == "**Plan:** ⏳ Awaiting approval"
        assert plan.approved_line() == "**Plan:** ✅ Approved"
        assert text.splitlines()[0] == "**Plan:** ⏳ Awaiting approval"
        assert f"# 🏷️ Plan of {tmp_path.name}: A title" in text
        assert "## 🌀 Waves" in text
        assert "## 🧭 Dependency graph" in text
        assert "## 🛠️ Tasks" in text
        assert "### 🛠️ K01: Task K01" in text

    @pytest.mark.parametrize("name", ["AWAITING", "APPROVED"])
    def test_the_status_constants_that_held_icons_no_longer_exist(self, name: str) -> None:
        assert not hasattr(TicketPlanFile, name)
