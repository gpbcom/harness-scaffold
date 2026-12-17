from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.module.ticket.done.check.check import DoneCheck
from tests.module.ticket.done.check.project.helpers import (
    TICKET,
    a_done_project,
    isolate,
    plant_error,
    require_typescript_tools,
    verdict_named,
)


class TestTypeScriptDoneCheck:
    STEPS = ("install", "lint", "typecheck", "test")

    @pytest.mark.timeout(3600)
    def test_a_valid_project_passes_and_keeps_the_evidence_of_each_step(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        require_typescript_tools()
        isolate(monkeypatch)
        project = a_done_project(tmp_path, "typescript")

        report = asyncio.run(DoneCheck(project.root).check(TICKET))

        assert report.passed
        for step in self.STEPS:
            verdict = verdict_named(report, f"typescript-{step}")
            assert verdict is not None, step
            assert verdict.status == DoneStatus.PASSED
            assert verdict.evidence
            assert (
                project.root / "docs" / "tickets" / TICKET / "tests-evidences" / f"{verdict.evidence}.txt"
            ).is_file()

    @pytest.mark.timeout(3600)
    def test_a_planted_lint_error_fails_the_report_with_its_file_and_line(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        require_typescript_tools()
        isolate(monkeypatch)
        project = a_done_project(tmp_path, "typescript")
        plant_error(project)

        report = asyncio.run(DoneCheck(project.root).check(TICKET))

        assert not report.passed
        lint = verdict_named(report, "typescript-lint")
        assert lint is not None
        assert lint.status == DoneStatus.FAILED
        assert any(failure.file == project.source and failure.line == project.planted_line for failure in lint.failures)
