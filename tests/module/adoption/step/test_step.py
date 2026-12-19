from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Awaitable, Callable, Dict, Type, Union

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.step import AdoptStep
from tests.module.adoption.step.recording_step import RecordingStep


class TestAdoptStep:
    def a_step(self, step_class: Type[AdoptStep], tmp_path: Path) -> AdoptStep:
        return step_class(AdoptState(root=tmp_path), TerminalConsole(), Registry())

    def test_execute_runs_perform_once(self, tmp_path: Path) -> None:
        step = self.a_step(RecordingStep, tmp_path)
        asyncio.run(step.execute())
        assert isinstance(step, RecordingStep)
        assert step.performed_count == 1

    def test_the_exit_code_starts_at_success(self, tmp_path: Path) -> None:
        step = self.a_step(RecordingStep, tmp_path)
        assert step.exit_code == ExitCode.SUCCESS
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.SUCCESS

    def test_close_is_safe_without_initialize(self, tmp_path: Path) -> None:
        step = self.a_step(RecordingStep, tmp_path)
        asyncio.run(step.close())

    def test_an_error_of_perform_passes_through(self, tmp_path: Path) -> None:
        async def perform(self: AdoptStep) -> None:
            raise RuntimeError("perform failed")

        members: Dict[str, Union[AdoptStage, Callable[[AdoptStep], Awaitable[None]]]] = {
            "STAGE": AdoptStage.SCAN,
            "perform": perform,
        }
        failing = type("FailingStep", (AdoptStep,), members)
        step = self.a_step(failing, tmp_path)
        with pytest.raises(RuntimeError):
            asyncio.run(step.execute())

    def test_a_step_without_perform_cannot_be_created(self, tmp_path: Path) -> None:
        incomplete = type("IncompleteStep", (AdoptStep,), {"STAGE": AdoptStage.SCAN})
        with pytest.raises(TypeError):
            self.a_step(incomplete, tmp_path)
