from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.install.report.report import AdoptionReportFile
from tests.module.adoption.install.install.helpers import a_state, an_install, files_of


class TestInstallFailure:
    def _corrupting_copier(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Make every copy into the backups differ from its original, the other copies untouched."""
        real = shutil.copyfile

        def copy(source: Path, target: Path) -> Path:
            real(source, target)
            if "backups" in Path(target).parts:
                Path(target).write_bytes(b"not the original\n")
            return target

        monkeypatch.setattr(shutil, "copyfile", copy)

    def _blocked_project(self, project: Path) -> None:
        """Hold a file where the harness needs a folder, after two files it replaces."""
        (project / ".claude" / "agents").mkdir(parents=True)
        (project / ".claude" / "agents" / "planner.md").write_bytes(b"# My planner\n")
        (project / ".claude" / "settings.json").write_bytes(b"{}\n")
        (project / ".claude" / "skills").write_bytes(b"not a folder\n")

    def test_a_backup_that_differs_replaces_no_file(
        self, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        install, probe = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True))
        before = files_of(project)
        self._corrupting_copier(monkeypatch)
        assert asyncio.run(install.install()) == ExitCode.FAILURE
        assert files_of(project) == before
        assert install.report is not None
        assert install.report.outcome is ReportOutcome.FAILED
        assert "CLAUDE.md" in str(install.report.failure)
        assert "Installation failed" in probe.output.getvalue()
        assert AdoptionReportFile(project).read() == install.report

    def test_a_write_that_fails_midway_restores_the_replaced_files_and_removes_the_created_ones(
        self, project: Path, home: Path
    ) -> None:
        self._blocked_project(project)
        install, probe = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True))
        before = files_of(project)
        assert asyncio.run(install.install()) == ExitCode.FAILURE
        assert files_of(project) == before
        assert not (project / "harness.yaml").exists()
        assert install.report is not None
        assert install.report.outcome is ReportOutcome.FAILED
        failure = str(install.report.failure)
        assert ".claude/agents/planner.md" in failure
        assert ".claude/agents/doc-writer.md" in failure
        assert "Installation failed" in probe.output.getvalue()
