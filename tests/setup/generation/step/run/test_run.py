from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.setup.step.step import SetupStep
from hscaffold.module.setup.generation.state.atomic.exception import SEAtomicWriteUnwritable
from hscaffold.module.setup.generation.step.run.run import StepRun
from hscaffold.runnable.async_runnable import AsyncRunnable
from tests.setup.scripted.run import ScriptedStepRun


def a_step() -> SetupStep:
    return SetupStep.model_validate({"id": "verify", "title": "Verify", "order": 1, "state": "pending", "files": []})


class TestStepRun:
    def test_it_is_an_abstract_async_runnable(self) -> None:
        assert issubclass(StepRun, AsyncRunnable)
        assert StepRun.__abstractmethods__ == frozenset({"_perform"})

    def test_a_run_keeps_its_step_and_folder_and_has_no_reason_yet(self, tmp_path: Path) -> None:
        step = a_step()
        run = ScriptedStepRun(lambda _step, _root: "skipped", step, tmp_path)
        assert (run.step, run.project_root, run.reason) == (step, tmp_path, None)

    def test_the_reason_is_read_once_the_run_is_executed(self, tmp_path: Path) -> None:
        run = ScriptedStepRun(lambda _step, _root: "not needed", a_step(), tmp_path)
        asyncio.run(run.execute())
        assert run.reason == "not needed"

    def test_a_new_execution_forgets_the_reason_of_the_last_one(self, tmp_path: Path) -> None:
        reasons = iter(["not needed", None])
        run = ScriptedStepRun(lambda _step, _root: next(reasons), a_step(), tmp_path)
        asyncio.run(run.execute())
        asyncio.run(run.execute())
        assert run.reason is None

    def test_a_failure_of_the_work_is_raised_and_leaves_no_reason(self, tmp_path: Path) -> None:
        def fail(_step: SetupStep, _root: Path) -> Optional[str]:
            raise SEAtomicWriteUnwritable("Cannot write a file.", "Fix it.")

        run = ScriptedStepRun(fail, a_step(), tmp_path)
        with pytest.raises(SEAtomicWriteUnwritable):
            asyncio.run(run.execute())
        assert run.reason is None

    def test_close_before_initialize_is_safe(self, tmp_path: Path) -> None:
        asyncio.run(ScriptedStepRun(lambda _step, _root: None, a_step(), tmp_path).close())
