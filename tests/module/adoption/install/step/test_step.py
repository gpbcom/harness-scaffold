from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.install.step.step import InstallStep
from hscaffold.module.adoption.step.factory.factory import AdoptStepFactory
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from hscaffold.module.adoption.step.step import AdoptStep
from tests.module.adoption.install.install.helpers import a_project, a_state, folder_hash
from tests.module.lifecycle.tty import TtyProbe


class TestInstallStep:
    @pytest.fixture(autouse=True)
    def _a_person_at_the_keyboard(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.setenv("USERPROFILE", str(tmp_path / "home"))

    def _step(self, root: Path, options: AdoptOptions) -> Tuple[AdoptStep, TtyProbe]:
        state = a_state(root)
        probe = TtyProbe(interactive=False)
        factory = AdoptStepFactory(InstallStep, state, TerminalConsole(probe=probe), Registry(), options=options)
        return factory.create(), probe

    def test_it_is_the_step_of_the_install_stage(self) -> None:
        assert InstallStep.STAGE == AdoptStage.INSTALL

    def test_the_registry_finds_it(self) -> None:
        assert AdoptStepRegistry().by_stage[AdoptStage.INSTALL] is InstallStep

    def test_the_factory_passes_the_options_on(self, tmp_path: Path) -> None:
        step, _ = self._step(a_project(tmp_path / "demo"), AdoptOptions(dry_run=True))
        assert isinstance(step, InstallStep)
        assert step.options == AdoptOptions(dry_run=True)

    def test_a_dry_run_ends_with_zero_and_writes_nothing(self, tmp_path: Path) -> None:
        root = a_project(tmp_path / "demo")
        step, probe = self._step(root, AdoptOptions(dry_run=True))
        before = folder_hash(root)
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.SUCCESS
        assert folder_hash(root) == before
        assert "CLAUDE.md" in probe.output.getvalue()

    def test_no_terminal_and_no_yes_ends_with_the_exit_code_of_the_installation(self, tmp_path: Path) -> None:
        root = a_project(tmp_path / "demo")
        step, _ = self._step(root, AdoptOptions())
        before = folder_hash(root)
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.FAILURE
        assert folder_hash(root) == before

    def test_an_installation_whose_doctor_fails_gives_its_exit_code_to_the_step(self, tmp_path: Path) -> None:
        root = a_project(tmp_path / "demo")
        overrides = root / ".hscaffold" / "overrides"
        overrides.mkdir(parents=True)
        (overrides / "nowhere.md").write_text("Text of no managed file.\n", encoding="utf-8")
        step, _ = self._step(root, AdoptOptions(assume_yes=True))
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.FAILURE
        assert (root / "harness.yaml").is_file()
