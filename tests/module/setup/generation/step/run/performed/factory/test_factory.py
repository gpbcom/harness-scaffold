from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.setup.exception import SESetupStepUnboundError
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory
from hscaffold.module.setup.generation.step.run.performed.factory.factory import PerformedStepFactory
from hscaffold.module.setup.generation.step.run.performed.performed import PerformedStep
from tests.module.setup.generation.step.run.performed.helpers import a_performer, a_step


class TestPerformedStepFactory:
    def test_it_is_a_step_run_factory(self, tmp_path: Path) -> None:
        assert isinstance(PerformedStepFactory(a_performer(tmp_path)), StepRunFactory)

    def test_an_unbound_factory_refuses_to_create(self, tmp_path: Path) -> None:
        with pytest.raises(SESetupStepUnboundError):
            PerformedStepFactory(a_performer(tmp_path)).create()

    def test_for_step_gives_a_new_bound_factory_with_the_same_performer(self, tmp_path: Path) -> None:
        performer = a_performer(tmp_path)
        factory = PerformedStepFactory(performer)
        step = a_step("verify")
        bound = factory.for_step(step, tmp_path)
        assert bound is not factory
        assert (bound.performer, bound.step, bound.project_root) == (performer, step, tmp_path)
        assert (factory.step, factory.project_root) == (None, None)

    def test_a_bound_factory_creates_a_new_run_of_its_step_each_time(self, tmp_path: Path) -> None:
        performer = a_performer(tmp_path)
        step = a_step("verify")
        bound = PerformedStepFactory(performer).for_step(step, tmp_path)
        first = bound.create()
        second = bound.create()
        assert isinstance(first, PerformedStep)
        assert first is not second
        assert (first.performer, first.step, first.project_root, first.reason) == (performer, step, tmp_path, None)
