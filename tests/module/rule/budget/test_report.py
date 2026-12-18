from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.budget.budget import RuleBudget
from hscaffold.module.rule.exception import SERuleModuleOffError
from tests.module.rule.budget.helpers import console, lines, loaded, project


class TestReport:
    def test_a_project_within_the_budget_succeeds_and_prints_the_header_and_done(self, tmp_path: Path) -> None:
        project(tmp_path)
        loaded(tmp_path)
        out, stream = console()
        assert RuleBudget(tmp_path, console=out).report() == ExitCode.SUCCESS
        printed = lines(stream)
        assert printed[0] == "rule budget: project: demo"
        assert printed[-1] == "What every session loads is within the budget."

    def test_a_project_over_the_budget_fails_and_prints_the_count(self, tmp_path: Path) -> None:
        project(tmp_path)
        loaded(tmp_path, 12001)
        out, stream = console()
        assert RuleBudget(tmp_path, console=out).report() == ExitCode.FAILURE
        assert lines(stream)[-1] == "1 finding in the budget. Exit code 1."

    def test_several_findings_are_counted_in_the_plural(self, tmp_path: Path) -> None:
        project(tmp_path)
        loaded(tmp_path, 12001)
        (tmp_path / "CLAUDE.md").unlink()
        out, stream = console()
        assert RuleBudget(tmp_path, console=out).report() == ExitCode.FAILURE
        assert lines(stream)[-1] == "2 findings in the budget. Exit code 1."

    def test_the_rules_module_being_off_is_refused(self, tmp_path: Path) -> None:
        project(tmp_path, rules_module=False)
        out, _ = console()
        with pytest.raises(SERuleModuleOffError):
            RuleBudget(tmp_path, console=out).report()
