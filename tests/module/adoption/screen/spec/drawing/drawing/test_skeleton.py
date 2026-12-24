from __future__ import annotations

# Standard library imports
import re

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from hscaffold.module.adoption.screen.spec.page.page import DrawnPage
from hscaffold.module.document.heading.heading import DocumentHeading
from tests.module.adoption.screen.spec.drawing.drawing.helpers import (
    ROUTES,
    SCREENS,
    DrawingProject,
    draw,
    flat,
    headings,
)


class TestSkeleton:
    def test_without_an_ai_tool_each_screen_gets_a_skeleton_page(self, project: DrawingProject) -> None:
        drawing, code, _ = draw(project, None)

        assert code == ExitCode.SUCCESS
        assert [result.outcome for result in drawing.results] == [DraftOutcome.SKELETON] * len(SCREENS)
        assert len(project.pages()) == len(SCREENS)

    def test_the_console_says_an_ai_coding_tool_is_needed(self, project: DrawingProject) -> None:
        _, _, output = draw(project, None)

        assert flat("An AI coding tool is needed to draw the rest of each page.") in flat(output)

    def test_a_skeleton_holds_every_section_drawn_from_the_inventory_only(self, project: DrawingProject) -> None:
        draw(project, None)

        allowed = {ROUTES, *project.shot_paths()}
        words = DocumentHeading().words
        for path in project.pages():
            text = path.read_text(encoding="utf-8")
            assert [words(line) for line in text.splitlines() if line.startswith("## ")] == [
                words(line) for line in headings()
            ]
            statements = DrawnPage().statement_lines(text)
            assert statements
            for _, statement in statements:
                assert "(Proposed)" in statement
                found = re.search(DrawnPage.SOURCE_PATTERN, statement)
                assert found is not None, statement
                assert found["path"] in allowed

    def test_the_specifications_folder_passes_the_check_with_skeletons(self, project: DrawingProject) -> None:
        draw(project, None)

        code, output = project.run()

        assert code == ExitCode.SUCCESS, output
