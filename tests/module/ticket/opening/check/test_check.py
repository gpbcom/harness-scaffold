from __future__ import annotations

from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.module.ticket.opening.check.check import TicketCheck


class TestCheck:
    PAGE = "02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket.md"
    ROADMAP = "00-vision/roadmap/phases/p5.md"

    def _project(self, tmp_path: Path) -> Tuple[Path, Path]:
        specs = tmp_path / "docs" / "specs"
        for name in (self.PAGE, self.ROADMAP):
            path = specs / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Page\n", encoding="utf-8")
        folder = tmp_path / "docs" / "tickets" / "T5.06"
        folder.mkdir(parents=True)
        return specs, folder

    def _text(self, roadmap: str = "", spec: str = "", extra: str = "", headings: Tuple[str, ...] = ()) -> str:
        sections = headings or TicketCheck.SECTIONS
        roadmap = roadmap or f"[P5](../../specs/{self.ROADMAP})"
        spec = spec or f"[UC-F5-01](../../specs/{self.PAGE})"
        body = {"## Roadmap": roadmap, "## Specifications": f"{spec} {extra}"}
        return "# T5.06\n\n" + "".join(f"{name}\n\n{body.get(name, 'Text.')}\n\n" for name in sections)

    def test_a_sound_text_gives_no_problem(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        assert TicketCheck(specs).problems(self._text(), folder) == []

    @pytest.mark.parametrize("heading", ["## Roadmap", "## What it delivers", "## Out of scope"])
    def test_a_missing_section_heading_is_one_problem_that_names_it(self, tmp_path: Path, heading: str) -> None:
        specs, folder = self._project(tmp_path)
        headings = tuple(name for name in TicketCheck.SECTIONS if name != heading)
        problems = TicketCheck(specs).problems(self._text(headings=headings), folder)
        assert len(problems) == 1
        assert heading in problems[0]

    def test_a_relative_link_to_nothing_is_one_problem_that_names_it(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(extra="[gone](../../specs/02-functional/nothing.md)")
        problems = TicketCheck(specs).problems(text, folder)
        assert len(problems) == 1
        assert "nothing.md" in problems[0]

    def test_an_id_no_page_holds_is_one_problem_that_names_it(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        problems = TicketCheck(specs).problems(self._text(extra="UC-F9-99"), folder)
        assert len(problems) == 1
        assert "UC-F9-99" in problems[0]

    def test_no_link_to_a_specification_page_outside_the_roadmap_is_one_problem(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(spec="UC-F5-01 is cited without a link.")
        problems = TicketCheck(specs).problems(text, folder)
        assert len(problems) == 1
        assert "specification" in problems[0].lower()

    @pytest.mark.parametrize("link", ["https://example.org/x", "http://example.org/x", "#acceptance-criteria"])
    def test_web_links_and_anchors_are_not_followed(self, tmp_path: Path, link: str) -> None:
        specs, folder = self._project(tmp_path)
        assert TicketCheck(specs).problems(self._text(extra=f"[x]({link})"), folder) == []

    def test_the_anchor_of_a_relative_link_is_dropped(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(extra=f"[x](../../specs/{self.PAGE}#steps)")
        assert TicketCheck(specs).problems(text, folder) == []

    def test_without_specs_an_unknown_id_is_not_checked(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        assert TicketCheck(specs).problems(self._text(extra="UC-F9-99"), folder, specs=False) == []

    def test_without_specs_a_missing_link_target_is_still_a_problem(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(extra="[gone](../../specs/nothing.md)")
        assert len(TicketCheck(specs).problems(text, folder, specs=False)) == 1

    def test_without_specs_a_missing_section_is_still_a_problem(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        headings = TicketCheck.SECTIONS[1:]
        assert len(TicketCheck(specs).problems(self._text(headings=headings), folder, specs=False)) == 1

    def test_without_specs_no_link_to_a_page_is_not_a_problem(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(spec="Nothing linked.")
        assert TicketCheck(specs).problems(text, folder, specs=False) == []
