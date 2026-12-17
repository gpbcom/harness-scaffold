from __future__ import annotations

from pathlib import Path

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory
from tests.module.setup.scripted.run import ScriptedStepRun
from tests.module.setup.scripted_runner import ScriptedStepRunner


class TestStepRunFactory:
    def test_it_is_an_abstract_runnable_factory_with_for_step(self) -> None:
        assert issubclass(StepRunFactory, RunnableFactory)
        assert StepRunFactory.__abstractmethods__ == frozenset({"create", "for_step"})

    def test_a_factory_bound_by_for_step_creates_the_run_of_that_step(self, tmp_path: Path) -> None:
        step = SetupStep.model_validate(
            {"id": "verify", "title": "Verify", "order": 1, "state": "pending", "files": []}
        )
        factory: StepRunFactory = ScriptedStepRunner()
        run = factory.for_step(step, tmp_path).create()
        assert isinstance(run, ScriptedStepRun)
        assert (run.step, run.project_root) == (step, tmp_path)
