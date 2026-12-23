from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, Dict

import pytest

from bootstrap_harness.tickets.icons.icon_check import IconCheck
from bootstrap_harness.tickets.icons.icon_list import IconList

ROOT = Path(__file__).resolve().parents[3]
TEMPLATES = ROOT / ".claude" / "skills" / "ticket" / "templates"
WRITER = ROOT / ".claude" / "agents" / "ticket-writer.md"
NAMES = ["TICKET.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md"]


class TestTicketTemplates:
    MEANINGS: ClassVar[Dict[str, str]] = {
        "📝": "Assumptions",
        "🔗": "Evidence",
        "⚙️": "How it works",
        "🧱": "Files and lines changed",
    }

    def text_of(self, name: str) -> str:
        return re.sub(r"<!--.*?-->", "", (TEMPLATES / name).read_text(encoding="utf-8"), flags=re.DOTALL)

    @pytest.mark.parametrize("name", NAMES)
    def test_a_template_has_no_icon_problem(self, name: str) -> None:
        check = IconCheck(IconList(ROOT))
        assert check.problems(self.text_of(name), "ticket") == []

    def test_the_ticket_template_status_line_is_planned(self) -> None:
        lines = self.text_of("TICKET.md").splitlines()
        assert "**Status:** 📋 Planned" in lines

    @pytest.mark.parametrize("name", NAMES)
    def test_no_heading_starts_with_an_icon_that_means_something_else(self, name: str) -> None:
        headings = [line[3:] for line in self.text_of(name).splitlines() if line.startswith("## ")]
        for heading in headings:
            for icon, meaning in self.MEANINGS.items():
                if heading.startswith(icon + " "):
                    assert heading[len(icon) + 1 :].startswith(meaning), heading
        assert not [heading for heading in headings if heading.startswith("📝 Events")]

    def test_the_ticket_writer_creates_progress_with_the_new_icons(self) -> None:
        text = " ".join(WRITER.read_text(encoding="utf-8").split())
        assert "📝 Events" not in text
        for expected in ("`# 🎫 <ID>: Progress`", "`**Status:** 📋 Planned`", "`## 📆 Events`"):
            assert expected in text
