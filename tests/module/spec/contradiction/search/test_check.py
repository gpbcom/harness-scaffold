from __future__ import annotations

from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.contradiction.search.helpers import ContradictionProject


class TestCheck:
    def test_by_default_the_contradiction_is_reported_and_the_code_is_success(self, tmp_path: Path) -> None:
        code, output = ContradictionProject(tmp_path).run_check()

        assert code == ExitCode.SUCCESS
        assert "WARN  contradiction" in output

    def test_a_broken_link_fails_as_it_does_alone(self, tmp_path: Path) -> None:
        alone = ContradictionProject(tmp_path / "alone", contradictions=False)
        alone.break_a_link()
        alone_code, _ = alone.run_check()
        project = ContradictionProject(tmp_path / "both")
        project.break_a_link()

        code, output = project.run_check()

        assert alone_code == ExitCode.FAILURE
        assert code == ExitCode.FAILURE
        assert "WARN  contradiction" in output

    def test_no_check_raises_no_question(self, tmp_path: Path) -> None:
        code, output = ContradictionProject(tmp_path).run_check(checks=[])

        assert code == ExitCode.SUCCESS
        assert "contradiction" not in output

    def test_no_page_changes(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()

        project.run_check()

        assert project.snapshot() == before
