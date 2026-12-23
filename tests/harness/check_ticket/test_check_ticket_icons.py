from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.ticket_checker import TicketChecker
from tests.harness.check_ticket.helpers import (
    HEADINGS,
    ICONS,
    TICKET_ID,
    add_icons,
    build_root,
    rewrite,
    swap_headings,
)


class TestCheckTicketIcons:
    def check(self, root: Path) -> List[str]:
        return TicketChecker(root).check_ticket(TICKET_ID)

    def test_a_ticket_with_icons_on_its_title_and_headings_passes(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        assert self.check(root) == []

    @pytest.mark.parametrize("status", ["🟡 Planned", "🔵 In progress"])
    def test_a_ticket_without_icons_and_with_an_old_status_passes(self, tmp_path: Path, status: str) -> None:
        root = build_root(tmp_path)
        rewrite(root, "🟡 Planned", status)
        assert self.check(root) == []

    @pytest.mark.parametrize("status", ["📋 Planned", "🔄 In progress", "✅ Done"])
    def test_a_status_of_the_list_passes(self, tmp_path: Path, status: str) -> None:
        root = build_root(tmp_path)
        rewrite(root, "🟡 Planned", status)
        assert self.check(root) == []

    def test_an_unknown_status_is_refused_and_the_list_is_named(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        rewrite(root, "🟡 Planned", "Planned soon")
        problems = self.check(root)
        assert any("Planned soon" in problem and "📋 Planned" in problem for problem in problems)

    def test_a_title_with_an_icon_passes(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        rewrite(root, f"# {TICKET_ID}:", f"# 🎫 {TICKET_ID}:")
        assert self.check(root) == []

    def test_a_first_line_without_the_id_is_refused(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        rewrite(root, f"# {TICKET_ID}:", "# 🎫 Something else:")
        assert any("the first line must be '# " in problem for problem in self.check(root))

    @pytest.mark.parametrize("heading", HEADINGS)
    def test_a_missing_heading_with_icons_is_named_by_its_words(self, tmp_path: Path, heading: str) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(root, f"## {ICONS[heading]} {heading}\n", "")
        problems = self.check(root)
        assert any("missing heading" in problem and heading in problem for problem in problems)

    def test_an_unknown_heading_with_an_icon_is_named_by_its_words(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(root, "## 🚧 Out of scope\n", "## 🚧 Out of scope\n\n- Nothing.\n\n## 🎁 Bonus\n")
        problems = self.check(root)
        assert any("unknown heading" in problem and "Bonus" in problem and "🎁" not in problem for problem in problems)

    def test_headings_out_of_order_with_icons_are_refused(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        swap_headings(
            root, f"{ICONS['Acceptance criteria']} Acceptance criteria", f"{ICONS['Out of scope']} Out of scope"
        )
        problems = self.check(root)
        assert any("out of order" in problem and "Out of scope" in problem for problem in problems)

    def test_a_broken_criterion_under_an_icon_heading_is_reported(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(root, "**Given**", "Given")
        assert any("acceptance criterion 1 lacks" in problem for problem in self.check(root))

    def test_an_empty_budgets_section_under_an_icon_heading_is_reported(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(root, "- [⏱️ Performance](../../specs/05-non-functional/performance.md#measures)\n", "")
        assert any("Budgets touched" in problem and "empty" in problem for problem in self.check(root))

    def test_a_technical_link_elsewhere_under_an_icon_heading_is_reported(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(
            root, "- [📌 REQ-T01-01", "- [⏱️ Speed](../../specs/05-non-functional/performance.md).\n- [📌 REQ-T01-01"
        )
        assert any("technical page link" in problem for problem in self.check(root))

    def test_a_screen_link_elsewhere_under_an_icon_heading_is_reported(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(root, "- [🖥️ S-F6-01: Pipeline]", "- [📝 UC-F6-01: Capture and qualify a lead]")
        rewrite(
            root,
            "screens/01-lead-to-quote/s-f06-01-pipeline.md",
            "use-cases/01-lead-to-quote/uc-f06-01-capture-and-qualify-a-lead.md",
        )
        assert any("screen link" in problem for problem in self.check(root))

    def test_a_missing_roadmap_line_under_an_icon_heading_is_reported(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(root, "- **Phase:**", "- **Stage:**")
        assert any("Phase" in problem for problem in self.check(root))

    def test_every_problem_is_prefixed_with_the_ticket_path(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        add_icons(root)
        rewrite(root, "**Given**", "Given")
        prefix = f"docs/tickets/{TICKET_ID}/TICKET.md: "
        assert all(problem.startswith(prefix) for problem in self.check(root))
