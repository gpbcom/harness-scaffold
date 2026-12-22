from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.importer.step.step import ImporterStep
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from tests.module.adoption.importer.importer.helpers import ImportProject


class TestImporterStep:
    def _run(self, project: ImportProject, import_from: Optional[ImportSource], answers: str = "") -> ImporterStep:
        console = project.terminal(answers)
        step = ImporterStep(AdoptState(root=project.root, import_from=import_from), console, Registry())
        asyncio.run(step.execute())
        return step

    def test_the_step_runs_at_the_importer_stage(self) -> None:
        assert ImporterStep.STAGE == AdoptStage.IMPORTER

    def test_the_registry_ends_with_the_importer_step(self) -> None:
        assert AdoptStepRegistry().steps()[-1] is ImporterStep

    def test_criterion_5_with_no_source_the_step_writes_nothing_and_succeeds(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        project.bmad_sample()
        before = project.snapshot()

        step = self._run(project, None)

        assert step.exit_code == ExitCode.SUCCESS
        assert project.snapshot() == before
        assert project.output() == ""

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_with_a_source_the_step_imports_it_into_a_managed_project(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: ImportSource
    ) -> None:
        monkeypatch.setenv("HOME", str(tmp_path / "home-of-the-person"))
        project = ImportProject(tmp_path)
        project.sample(source)
        before = project.source_bytes()

        step = self._run(project, source, answers="y\n")

        assert step.exit_code == ExitCode.SUCCESS
        assert (project.root / ".hscaffold" / "imports" / f"{source.value}.json").is_file()
        assert project.page_of(source, "FR1" if source == ImportSource.BMAD else "auth/User login")[0] == "BR-F4-03"
        assert project.source_bytes() == before

    def test_with_a_source_and_no_terminal_the_step_fails_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HOME", str(tmp_path / "home-of-the-person"))
        project = ImportProject(tmp_path)
        project.bmad_sample()
        before = project.snapshot()
        console = project.terminal("", interactive=False)
        step = ImporterStep(AdoptState(root=project.root, import_from=ImportSource.BMAD), console, Registry())

        asyncio.run(step.execute())

        assert step.exit_code == ExitCode.FAILURE
        assert project.snapshot() == before
