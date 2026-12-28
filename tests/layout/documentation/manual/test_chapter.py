from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.convention.scanner.prose.british_spelling import BritishSpellingScanner
from tests.layout.documentation.manual.page.page import ManualPage


class TestManualChapters:
    SPECIFICATIONS: ClassVar[Dict[str, str]] = {
        "index.md": "docs/specs/03-technical/t11-documentation/README.md",
        "install.md": "docs/specs/06-decisions/distribution/d17-install-channels.md",
        "f01-project-setup.md": "docs/specs/02-functional/f01-project-setup/README.md",
        "f02-project-adoption.md": "docs/specs/02-functional/f02-project-adoption/README.md",
        "f03-harness-lifecycle.md": "docs/specs/02-functional/f03-harness-lifecycle/README.md",
        "f04-specifications.md": "docs/specs/02-functional/f04-specifications/README.md",
        "f05-tickets.md": "docs/specs/02-functional/f05-tickets/README.md",
        "f06-board-gitflow-and-release.md": "docs/specs/02-functional/f06-board-gitflow-and-release/README.md",
        "f07-rules-and-enforcement.md": "docs/specs/02-functional/f07-rules-and-enforcement/README.md",
        "f08-qa-persona-fleet.md": "docs/specs/02-functional/f08-qa-persona-fleet/README.md",
        "f09-team-collaboration.md": "docs/specs/02-functional/f09-team-collaboration/README.md",
        "f10-ui-mock-ups-and-screenshots.md": "docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md",
        "f11-requirements-interview.md": "docs/specs/02-functional/f11-requirements-interview/README.md",
    }
    EM_DASH: ClassVar[str] = "\u2014"
    ESCAPE: ClassVar[str] = "\x1b"
    COMMAND: ClassVar[re.Pattern[str]] = re.compile(r"\$ hscaffold(\s|$)")
    TERMINAL: ClassVar[str] = "> **In a terminal:**"

    def _spelling(self) -> re.Pattern[str]:
        stems = "|".join(f"{stem}\\w*" for stem in BritishSpellingScanner.STEMS)
        words = "|".join(BritishSpellingScanner.WORDS)
        return re.compile(rf"(?<![\w/._-])({stems}|{words})(?![\w/._(-])", re.IGNORECASE)

    def _shows_output(self, block: str) -> bool:
        commanded = False
        for line in block.splitlines():
            if line.startswith("$ "):
                commanded = bool(self.COMMAND.match(line))
            elif commanded and line.strip():
                return True
        return False

    def _numbered(self, page: ManualPage) -> List[Tuple[int, str]]:
        return list(enumerate(page.lines, start=1))

    def test_the_manual_holds_exactly_the_planned_pages(self) -> None:
        assert [page.name for page in ManualPage.every()] == sorted(self.SPECIFICATIONS)

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_each_page_starts_with_a_title(self, page: ManualPage) -> None:
        assert page.title().strip()

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_each_page_links_its_specification(self, page: ManualPage) -> None:
        expected = self.SPECIFICATIONS[page.name]
        assert expected in page.spec_paths(), f"{page.name}: no link to {ManualPage.REPOSITORY_URL}{expected}"

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_every_link_of_a_page_has_a_target(self, page: ManualPage) -> None:
        assert page.missing_targets() == [], f"{page.name}: links without a target"

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_no_page_holds_an_em_dash(self, page: ManualPage) -> None:
        breaches = [f"{page.name}:{number}" for number, line in self._numbered(page) if self.EM_DASH in line]
        assert breaches == []

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_the_prose_is_in_british_english(self, page: ManualPage) -> None:
        pattern = self._spelling()
        breaches = [
            f"{page.name}:{page.lines.index(line) + 1} writes the American {match.group(1)!r}"
            for line in page.prose()
            for match in pattern.finditer(BritishSpellingScanner.CODE.sub("", line))
        ]
        assert breaches == []

    @pytest.mark.parametrize(
        "page",
        [page for page in ManualPage.every() if page.path.stem.startswith("f")],
        ids=lambda page: page.path.stem,
    )
    def test_each_chapter_shows_a_command_and_what_it_prints(self, page: ManualPage) -> None:
        assert any(self._shows_output(block) for block in page.blocks("console")), (
            f"{page.name}: no 'console' block with a '$ hscaffold' line followed by its output"
        )

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_a_page_with_a_transcript_describes_the_rich_form(self, page: ManualPage) -> None:
        if page.blocks("console"):
            assert any(line.startswith(self.TERMINAL) for line in page.prose()), (
                f"{page.name}: no '{self.TERMINAL}' line"
            )

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_no_transcript_holds_an_escape_character(self, page: ManualPage) -> None:
        breaches = [block for block in page.blocks("console") if self.ESCAPE in block]
        assert breaches == [], f"{page.name}: a transcript holds an escape character"
