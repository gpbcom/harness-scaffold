from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.exception import SEAdoptionDuplicateStepError
from hscaffold.module.adoption.scan.step.step import ScanStep
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from hscaffold.module.adoption.step.step import AdoptStep
from tests.module.adoption.step.registry.late_step import LateStep


class TestAdoptStepRegistry:
    def test_the_default_holds_the_scan_step_only(self) -> None:
        assert list(AdoptStepRegistry.STEPS) == [ScanStep]
        assert AdoptStepRegistry().steps() == [ScanStep]

    def test_a_step_registered_later_comes_after_the_scan(self) -> None:
        registry = AdoptStepRegistry()
        registry.register(LateStep)
        assert registry.steps() == [ScanStep, LateStep]

    @pytest.mark.parametrize("given", [[LateStep, ScanStep], [ScanStep, LateStep]])
    def test_the_order_of_the_stages_wins_over_the_order_of_registration(self, given: List[Type[AdoptStep]]) -> None:
        assert AdoptStepRegistry(given).steps() == [ScanStep, LateStep]

    def test_registering_first_then_the_scan_keeps_the_scan_first(self) -> None:
        registry = AdoptStepRegistry([])
        registry.register(LateStep)
        registry.register(ScanStep)
        assert registry.steps() == [ScanStep, LateStep]

    def test_an_empty_list_of_steps_is_not_the_default(self) -> None:
        assert AdoptStepRegistry([]).steps() == []

    @pytest.mark.parametrize("step_class", [ScanStep, LateStep])
    def test_a_second_step_for_one_stage_is_refused_and_names_the_stage(self, step_class: Type[AdoptStep]) -> None:
        registry = AdoptStepRegistry([ScanStep, LateStep])
        with pytest.raises(SEAdoptionDuplicateStepError) as raised:
            registry.register(step_class)
        assert step_class.STAGE.value in raised.value.cause

    def test_a_refused_step_leaves_the_registry_as_it_was(self) -> None:
        registry = AdoptStepRegistry()
        with pytest.raises(SEAdoptionDuplicateStepError):
            registry.register(ScanStep)
        assert registry.steps() == [ScanStep]

    def test_two_registries_share_nothing(self) -> None:
        first = AdoptStepRegistry()
        second = AdoptStepRegistry()
        first.register(LateStep)
        assert second.steps() == [ScanStep]
        assert list(AdoptStepRegistry.STEPS) == [ScanStep]
        assert AdoptStage.INSTRUCTION not in [step.STAGE for step in second.steps()]
