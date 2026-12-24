from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from tests.module.adoption.screen.spec.drawing.drawing.helpers import (
    ABSENT_SOURCE,
    ONE_SCREEN,
    UNSOURCED,
    DrawingProject,
    a_body,
    draw,
    flat,
)


class TestRefusal:
    @pytest.mark.parametrize("statement", [UNSOURCED, ABSENT_SOURCE])
    def test_a_bad_draft_is_retried_once_then_refused_and_named(self, tmp_path: Path, statement: str) -> None:
        project = DrawingProject(tmp_path, screens=ONE_SCREEN)
        tool = project.tool([a_body(extra=statement)])

        drawing, code, output = draw(project, tool)

        assert code == ExitCode.FAILURE
        assert tool.calls() == 2
        assert [result.outcome for result in drawing.results] == [DraftOutcome.REFUSED]
        assert project.pages() == []
        finding = drawing.results[0].findings[0]
        assert finding.statement == statement
        assert flat(f"line {finding.line}: {statement}") in flat(output)

    def test_a_bad_draft_then_a_good_one_is_written(self, tmp_path: Path) -> None:
        project = DrawingProject(tmp_path, screens=ONE_SCREEN)
        tool = project.tool([a_body(extra=UNSOURCED), a_body()])

        drawing, code, _ = draw(project, tool)

        assert code == ExitCode.SUCCESS
        assert tool.calls() == 2
        assert [result.outcome for result in drawing.results] == [DraftOutcome.WRITTEN]
        assert UNSOURCED not in project.pages()[0].read_text(encoding="utf-8")

    def test_a_failing_agent_refuses_the_screen(self, tmp_path: Path) -> None:
        project = DrawingProject(tmp_path, screens=ONE_SCREEN)

        drawing, code, _ = draw(project, project.tool([]))

        assert code == ExitCode.FAILURE
        assert [result.outcome for result in drawing.results] == [DraftOutcome.REFUSED]
        assert project.pages() == []

    def test_an_agent_that_writes_outside_the_specifications_changes_nothing_there(
        self, project: DrawingProject
    ) -> None:
        before = project.specs_bytes()

        _, code, output = draw(project, project.tool([a_body()], extra="src/injected.py"))

        assert code == ExitCode.FAILURE
        assert project.specs_bytes() == before
        assert "src/injected.py" in flat(output)

    @pytest.mark.parametrize(
        ("inventory", "shots", "named"),
        [(False, True, "hscaffoldadopt"), (True, False, "capture")],
    )
    def test_a_missing_input_is_a_usage_error_that_names_the_step_to_run_first(
        self, tmp_path: Path, inventory: bool, shots: bool, named: str
    ) -> None:
        project = DrawingProject(tmp_path, inventory=inventory, shots=shots)
        before = project.specs_bytes()

        drawing, code, output = draw(project, project.tool([a_body()]))

        assert code == ExitCode.USAGE
        assert int(code) == 2
        assert named in flat(output).lower()
        assert drawing.results == []
        assert project.specs_bytes() == before

    def test_without_a_graphical_interface_nothing_is_written(self, tmp_path: Path) -> None:
        project = DrawingProject(tmp_path, gui=False)
        before = project.stamps()

        drawing, code, _ = draw(project, project.tool([a_body()]))

        assert code == ExitCode.SUCCESS
        assert drawing.results == []
        assert project.stamps() == before
