from __future__ import annotations

# Standard library imports
import re
from typing import List

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from hscaffold.module.adoption.screen.spec.page.page import DrawnPage
from tests.module.adoption.screen.spec.drawing.drawing.helpers import SCREENS, DrawingProject, a_body, draw


class TestDrawn:
    def _pages(self, project: DrawingProject) -> List[str]:
        return [path.read_text(encoding="utf-8") for path in project.pages()]

    def test_the_sample_project_passes_the_check_before_the_drawing(self, project: DrawingProject) -> None:
        code, output = project.run()

        assert code == ExitCode.SUCCESS, output

    def test_each_screen_is_written_with_its_page_and_waiting_count(self, project: DrawingProject) -> None:
        drawing, code, _ = draw(project, project.tool([a_body()]))

        assert code == ExitCode.SUCCESS
        assert [result.route for result in drawing.results] == list(SCREENS)
        assert [result.outcome for result in drawing.results] == [DraftOutcome.WRITTEN] * len(SCREENS)
        assert [project.root / str(result.page) for result in drawing.results] == project.pages()
        for result in drawing.results:
            text = (project.root / str(result.page)).read_text(encoding="utf-8")
            assert result.waiting_items == DrawnPage().waiting_count(text)
            assert result.waiting_items > 0

    def test_every_statement_of_a_page_is_marked_and_sourced(self, project: DrawingProject) -> None:
        draw(project, project.tool([a_body()]))

        pages = self._pages(project)

        assert len(pages) == len(SCREENS)
        for text in pages:
            statements = DrawnPage().statement_lines(text)
            assert statements
            assert DrawnPage().waiting_count(text) == len(statements)
            for _, statement in statements:
                assert "(Proposed)" in statement
                assert re.search(DrawnPage.SOURCE_PATTERN, statement)

    def test_the_specifications_folder_passes_the_check_after_the_drawing(self, project: DrawingProject) -> None:
        draw(project, project.tool([a_body()]))

        code, output = project.run()

        assert code == ExitCode.SUCCESS, output

    def test_each_screen_coverage_row_names_its_page(self, project: DrawingProject) -> None:
        drawing, _, _ = draw(project, project.tool([a_body()]))

        cells = project.coverage_cells()

        for result in drawing.results:
            page_id = "-".join((project.root / str(result.page)).name.split("-")[:3]).upper()
            assert page_id in cells[f"{result.route} (Proposed)"]

    def test_no_written_file_holds_a_backslash(self, project: DrawingProject) -> None:
        drawing, _, _ = draw(project, project.tool([a_body()]))

        written = [path for path in (project.root / "docs").rglob("*") if path.is_file() and path.suffix != ".png"]

        assert project.pages()
        for path in written:
            assert "\\" not in path.read_text(encoding="utf-8"), path
        for result in drawing.results:
            assert result.page is not None
            assert "\\" not in result.page
            assert result.page.startswith("docs/specs/")
