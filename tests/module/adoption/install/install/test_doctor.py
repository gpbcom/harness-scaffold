from __future__ import annotations

import asyncio
from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.install.report.report import AdoptionReportFile
from tests.module.adoption.install.install.helpers import (
    FAILING_FIX,
    FAILING_SUBJECT,
    StandInDoctor,
    a_state,
    an_install,
)


class TestInstallDoctor:
    def test_a_passing_doctor_keeps_the_outcome_installed_and_returns_zero(self, project: Path, home: Path) -> None:
        doctor = StandInDoctor(project, home)
        install, _ = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True), doctor=doctor)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert doctor.calls == 1
        assert install.report is not None
        assert install.report.outcome is ReportOutcome.INSTALLED
        assert install.report.doctor is not None
        assert install.report.doctor.passed
        assert install.report.doctor.failing == []

    def test_a_failing_doctor_keeps_the_installation_and_reports_what_to_do(self, project: Path, home: Path) -> None:
        doctor = StandInDoctor(project, home, failing=True)
        install, probe = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True), doctor=doctor)
        assert asyncio.run(install.install()) == ExitCode.FAILURE
        assert (project / "harness.yaml").is_file()
        assert (project / ".claude" / "agents" / "planner.md").is_file()
        report = AdoptionReportFile(project).read()
        assert report is not None
        assert report.outcome is ReportOutcome.PARTIAL
        assert report.doctor is not None
        assert not report.doctor.passed
        assert report.doctor.problems == 1
        assert report.doctor.warnings == 1
        assert len(report.doctor.failing) == 1
        assert FAILING_SUBJECT in report.doctor.failing[0]
        assert FAILING_FIX in report.doctor.failing[0]
        assert "checks failed" in probe.output.getvalue()

    def test_the_doctor_of_the_project_runs_when_none_is_given(self, project: Path, home: Path) -> None:
        overrides = project / ".hscaffold" / "overrides"
        overrides.mkdir(parents=True)
        (overrides / "nowhere.md").write_text("Text of no managed file.\n", encoding="utf-8")
        install, _ = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True), real_doctor=True)
        assert asyncio.run(install.install()) == ExitCode.FAILURE
        assert (project / "harness.yaml").is_file()
        assert install.report is not None
        assert install.report.outcome is ReportOutcome.PARTIAL
        assert install.report.doctor is not None
        assert any("nowhere.md" in line for line in install.report.doctor.failing)
