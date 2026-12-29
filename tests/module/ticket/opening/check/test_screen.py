from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Optional, Tuple

import pytest

from hscaffold.module.ticket.opening.check.check import TicketCheck


class TestTicketCheckScreens:
    PAGE: ClassVar[str] = "02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket.md"
    SCREEN: ClassVar[str] = "02-functional/f06-board/screens/s-f6-01-board.md"
    PROBLEM: ClassVar[str] = (
        "The ticket changes a front end but lists no screen under ## Screens touched and gives no reason."
    )

    def _project(self, tmp_path: Path) -> Tuple[Path, Path]:
        specs = tmp_path / "docs" / "specs"
        for name in (self.PAGE, self.SCREEN):
            (specs / name).parent.mkdir(parents=True)
            (specs / name).write_text("# Page\n", encoding="utf-8")
        folder = tmp_path / "docs" / "tickets" / "T9.55"
        folder.mkdir(parents=True)
        return specs, folder

    def _text(self, where: str, screens: Optional[str] = None, heading: str = "## Screens touched") -> str:
        body = {
            "## Roadmap": f"- Where: {where}",
            "## Specifications": f"[UC-F5-01](../../specs/{self.PAGE})",
        }
        text = "# T9.55\n\n"
        for name in TicketCheck.SECTIONS:
            if name == "## Out of scope" and screens is not None:
                text += f"{heading}\n\n{screens}\n\n"
            text += f"{name}\n\n{body.get(name, 'Text.')}\n\n"
        return text

    @pytest.mark.parametrize("specs_checked", [True, False])
    def test_a_front_end_ticket_with_no_screens_section_is_a_problem(self, tmp_path: Path, specs_checked: bool) -> None:
        specs, folder = self._project(tmp_path)

        problems = TicketCheck(specs).problems(self._text("frontend/app"), folder, specs=specs_checked)

        assert problems == [self.PROBLEM]

    @pytest.mark.parametrize("screens", ["", "   \n\t"])
    def test_an_empty_screens_section_is_a_problem(self, tmp_path: Path, screens: str) -> None:
        specs, folder = self._project(tmp_path)

        problems = TicketCheck(specs).problems(self._text("frontend/app", screens), folder)

        assert problems == [self.PROBLEM]

    def test_an_empty_screens_section_that_ends_the_text_is_a_problem(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text("frontend/app") + "## Screens touched\n"

        assert TicketCheck(specs).problems(text, folder) == [self.PROBLEM]

    @pytest.mark.parametrize("specs_checked", [True, False])
    @pytest.mark.parametrize(
        "screens",
        [f"- [S-F6-01](../../specs/{SCREEN})", "- No screen: the ticket changes no view."],
        ids=["screen-link", "reason"],
    )
    def test_a_screens_section_with_a_link_or_a_reason_is_sound(
        self, tmp_path: Path, specs_checked: bool, screens: str
    ) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text("frontend/app", screens)

        assert TicketCheck(specs).problems(text, folder, specs=specs_checked) == []

    def test_a_screens_heading_with_an_emoji_is_matched(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text("frontend/app", "- No screen: no view changes.", heading="## 🖥️ Screens touched")

        assert TicketCheck(specs).problems(text, folder) == []

    def test_a_ticket_that_names_no_front_end_needs_no_screen(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)

        assert TicketCheck(specs).problems(self._text("src/app"), folder) == []

    def test_the_front_ends_are_the_default_ones_when_none_are_given(self, tmp_path: Path) -> None:
        assert TicketCheck(tmp_path).front_ends == list(TicketCheck.FRONT_ENDS)

    @pytest.mark.parametrize(("where", "expected"), [("web/app", [PROBLEM]), ("frontend/app", [])])
    def test_the_front_ends_given_replace_the_default(
        self, tmp_path: Path, where: str, expected: Tuple[str, ...]
    ) -> None:
        specs, folder = self._project(tmp_path)

        problems = TicketCheck(specs, front_ends=["web/"]).problems(self._text(where), folder)

        assert problems == list(expected)

    def test_the_screens_problem_comes_after_the_order_problems(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text("frontend/app").replace("## Roadmap", "## Swap")
        text = text.replace("## What it delivers", "## Roadmap").replace("## Swap", "## What it delivers")

        problems = TicketCheck(specs).problems(text, folder, specs=False)

        assert problems == ["The section ## What it delivers comes before the section ## Roadmap.", self.PROBLEM]
