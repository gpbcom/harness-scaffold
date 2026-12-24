from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from tests.module.adoption.screen.spec.drawing.drawing.helpers import (
    ONE_SCREEN,
    RETRO,
    SCREENS,
    STATEMENT,
    DrawingProject,
    a_body,
    draw,
    flat,
)


class TestAgain:
    def test_a_second_run_on_the_same_input_changes_no_file(self, project: DrawingProject) -> None:
        tool = project.tool([a_body()])
        first, _, _ = draw(project, tool)
        before = project.stamps()

        second, code, _ = draw(project, tool)

        assert code == ExitCode.SUCCESS
        assert [result.outcome for result in second.results] == [DraftOutcome.UNCHANGED] * len(SCREENS)
        assert [result.page for result in second.results] == [result.page for result in first.results]
        assert [result.waiting_items for result in second.results] == [result.waiting_items for result in first.results]
        assert tool.calls() == len(SCREENS)
        assert project.stamps() == before

    def test_a_confirmed_statement_is_kept_and_the_new_draft_is_a_proposal(self, tmp_path: Path) -> None:
        project = DrawingProject(tmp_path, screens=ONE_SCREEN)
        draw(project, project.tool([a_body()]))
        page = project.pages()[0]
        confirmed = STATEMENT.replace(" (Proposed)", "")
        page.write_text(page.read_text(encoding="utf-8").replace(STATEMENT, confirmed, 1), encoding="utf-8")
        kept = page.read_bytes()
        project.write_routes("ROUTES = ['/', '/users/', '/new/']\n")
        fresh = "The list is now grouped (Proposed). Source: `src/routes.py#L1`"

        drawing, code, output = draw(project, project.tool([a_body(extra=fresh)]))

        assert code == ExitCode.SUCCESS
        assert [result.outcome for result in drawing.results] == [DraftOutcome.PROPOSAL]
        assert page.read_bytes() == kept
        assert confirmed in page.read_text(encoding="utf-8")
        proposal = project.root / RETRO / "screen-proposals" / f"{page.stem}.proposal.md"
        assert fresh in proposal.read_text(encoding="utf-8")
        assert flat(proposal.relative_to(project.root).as_posix()) in flat(output)
        assert project.run()[0] == ExitCode.SUCCESS

    def test_an_interface_without_a_screens_owner_gets_no_page(self, tmp_path: Path) -> None:
        project = DrawingProject(tmp_path, owner=None)
        before = project.specs_bytes()

        drawing, code, _ = draw(project, project.tool([a_body()]))

        assert code == ExitCode.SUCCESS
        assert [result.outcome for result in drawing.results] == [DraftOutcome.UNOWNED] * len(SCREENS)
        assert [result.page for result in drawing.results] == [None] * len(SCREENS)
        assert project.specs_bytes() == before
