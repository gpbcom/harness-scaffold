from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

import pytest

from hscaffold.module.setup.generation.step.file.exception import SEStepWriterUnmanagedFile
from hscaffold.module.setup.generation.step.run.performed.performed import PerformedStep
from hscaffold.module.setup.generation.step.run.run import StepRun
from tests.module.setup.generation.step.run.performed.helpers import a_performer, a_step

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")


class TestPerformedStep:
    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        folder = tmp_path / "project"
        folder.mkdir()
        return folder

    def test_it_is_a_step_run(self, tmp_path: Path) -> None:
        assert issubclass(PerformedStep, StepRun)

    def test_a_skipped_step_gives_its_reason_and_the_performer_keeps_it(self, tmp_path: Path, project: Path) -> None:
        performer = a_performer(tmp_path)
        run = PerformedStep(performer, a_step("module:tickets", "Add the tickets module"), project)
        asyncio.run(run.execute())
        assert run.reason == "module not available yet"
        assert performer.skipped == [("Add the tickets module", "module not available yet")]

    @needs_git
    def test_the_git_init_step_creates_the_repository_with_no_reason(self, tmp_path: Path, project: Path) -> None:
        run = PerformedStep(a_performer(tmp_path), a_step("git-init", "Initialise Git"), project)
        asyncio.run(run.execute())
        assert run.reason is None
        assert (project / ".git").is_dir()

    def test_the_runs_of_one_performer_share_its_count_of_files(self, tmp_path: Path, project: Path) -> None:
        performer = a_performer(tmp_path)
        asyncio.run(PerformedStep(performer, a_step("harness:claude-code:project"), project).execute())
        assert performer.written >= 1
        assert (project / "CLAUDE.md").is_file()

    def test_a_failed_step_raises_its_error(self, tmp_path: Path, project: Path) -> None:
        (project / "CLAUDE.md").write_bytes(b"mine\n")
        run = PerformedStep(a_performer(tmp_path), a_step("harness:claude-code:project"), project)
        with pytest.raises(SEStepWriterUnmanagedFile):
            asyncio.run(run.execute())
        assert run.reason is None
