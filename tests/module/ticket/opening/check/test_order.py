from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, Sequence, Tuple

import pytest

from hscaffold.module.ticket.opening.check.check import TicketCheck


class TestTicketCheckOrder:
    PAGE: ClassVar[str] = "02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket.md"
    ROADMAP: ClassVar[str] = "## Roadmap"
    DELIVERS: ClassVar[str] = "## What it delivers"
    SPECIFICATIONS: ClassVar[str] = "## Specifications"
    CRITERIA: ClassVar[str] = "## Acceptance criteria"
    SCOPE: ClassVar[str] = "## Out of scope"
    ICONS: ClassVar[Dict[str, str]] = {
        "## Roadmap": "🛣️",
        "## What it delivers": "🔭",
        "## Specifications": "📚",
        "## Acceptance criteria": "☑️",
        "## Out of scope": "🚫",
    }

    def _project(self, tmp_path: Path) -> Tuple[Path, Path]:
        specs = tmp_path / "docs" / "specs"
        (specs / self.PAGE).parent.mkdir(parents=True)
        (specs / self.PAGE).write_text("# Page\n", encoding="utf-8")
        folder = tmp_path / "docs" / "tickets" / "T9.55"
        folder.mkdir(parents=True)
        return specs, folder

    def _text(self, headings: Sequence[str], icons: bool = False, extra: str = "") -> str:
        body = {self.SPECIFICATIONS: f"[UC-F5-01](../../specs/{self.PAGE}) {extra}"}
        text = "# T9.55\n\n"
        for name in headings:
            heading = name.replace("## ", f"## {self.ICONS[name]} ") if icons else name
            text += f"{heading}\n\n{body.get(name, 'Text.')}\n\n"
        return text

    def _swapped(self, first: str, second: str) -> List[str]:
        other = {first: second, second: first}
        return [other.get(name, name) for name in TicketCheck.SECTIONS]

    def _sentences(self, pairs: Sequence[Tuple[str, str]]) -> List[str]:
        return [f"The section {later} comes before the section {earlier}." for later, earlier in pairs]

    @pytest.mark.parametrize("specs_checked", [True, False])
    def test_a_sound_text_gives_no_order_problem(self, tmp_path: Path, specs_checked: bool) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(TicketCheck.SECTIONS)

        assert TicketCheck(specs).problems(text, folder, specs=specs_checked) == []

    @pytest.mark.parametrize("specs_checked", [True, False])
    @pytest.mark.parametrize(
        ("first", "second", "pairs"),
        [
            (ROADMAP, DELIVERS, [(DELIVERS, ROADMAP)]),
            (CRITERIA, SCOPE, [(SCOPE, CRITERIA)]),
            (ROADMAP, SPECIFICATIONS, [(DELIVERS, ROADMAP), (SPECIFICATIONS, ROADMAP), (SPECIFICATIONS, DELIVERS)]),
            (
                ROADMAP,
                SCOPE,
                [
                    (DELIVERS, ROADMAP),
                    (SPECIFICATIONS, ROADMAP),
                    (CRITERIA, ROADMAP),
                    (SCOPE, ROADMAP),
                    (SCOPE, DELIVERS),
                    (SCOPE, SPECIFICATIONS),
                    (SCOPE, CRITERIA),
                ],
            ),
        ],
    )
    def test_swapped_sections_give_one_sentence_per_pair_out_of_order(
        self, tmp_path: Path, specs_checked: bool, first: str, second: str, pairs: List[Tuple[str, str]]
    ) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(self._swapped(first, second))

        assert TicketCheck(specs).problems(text, folder, specs=specs_checked) == self._sentences(pairs)

    def test_headings_with_an_emoji_are_matched_and_named_without_it(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(self._swapped(self.ROADMAP, self.DELIVERS), icons=True)

        assert TicketCheck(specs).problems(text, folder) == self._sentences([(self.DELIVERS, self.ROADMAP)])

    @pytest.mark.parametrize("missing", [ROADMAP, DELIVERS, SPECIFICATIONS, CRITERIA, SCOPE])
    def test_a_missing_section_gives_only_the_missing_problem(self, tmp_path: Path, missing: str) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text([name for name in TicketCheck.SECTIONS if name != missing])

        problems = TicketCheck(specs).problems(text, folder, specs=False)

        assert problems == [f"The section {missing} is missing."]

    def test_the_order_problems_come_after_the_link_problems(self, tmp_path: Path) -> None:
        specs, folder = self._project(tmp_path)
        text = self._text(self._swapped(self.ROADMAP, self.DELIVERS), extra="[gone](../../specs/nothing.md)")

        problems = TicketCheck(specs).problems(text, folder, specs=False)

        assert len(problems) == 2
        assert "nothing.md" in problems[0]
        assert problems[1:] == self._sentences([(self.DELIVERS, self.ROADMAP)])
