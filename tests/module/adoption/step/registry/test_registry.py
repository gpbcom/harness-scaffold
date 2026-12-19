from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.exception import SEAdoptionDuplicateStepError, SEAdoptionMissingStepError
from hscaffold.module.adoption.scan.step.step import ScanStep
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from hscaffold.module.adoption.step.step import AdoptStep
from tests.module.adoption.step.registry.late_step import LateStep
from tests.module.adoption.step.registry.stage.found.instruction import FoundStep


class TestAdoptStepRegistry:
    STAGE_MODULE = "tests.module.adoption.step.registry.stage.{folder}.{{stage}}"

    def _look_in(self, monkeypatch: pytest.MonkeyPatch, folder: str) -> None:
        monkeypatch.setattr(AdoptStepRegistry, "MODULE", self.STAGE_MODULE.format(folder=folder))

    def test_the_default_finds_the_scan_step_first(self) -> None:
        assert AdoptStepRegistry().steps()[0] is ScanStep

    def test_every_step_found_lives_in_the_module_of_its_stage(self) -> None:
        for step_class in AdoptStepRegistry().steps():
            assert step_class.__module__ == AdoptStepRegistry.MODULE.format(stage=step_class.STAGE.value)

    def test_a_step_in_the_module_of_its_stage_is_found_and_a_stage_with_no_module_is_left_out(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._look_in(monkeypatch, "found")
        assert AdoptStepRegistry().steps() == [FoundStep]

    def test_a_module_with_no_step_of_its_stage_is_refused_and_names_the_stage(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._look_in(monkeypatch, "empty")
        with pytest.raises(SEAdoptionMissingStepError) as raised:
            AdoptStepRegistry()
        assert AdoptStage.LINTER.value in raised.value.cause

    def test_a_step_module_that_imports_a_missing_module_is_not_taken_for_a_missing_stage(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._look_in(monkeypatch, "broken")
        with pytest.raises(ModuleNotFoundError):
            AdoptStepRegistry()

    def test_a_step_registered_later_comes_after_the_scan(self) -> None:
        registry = AdoptStepRegistry([ScanStep])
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
        registry = AdoptStepRegistry([ScanStep])
        with pytest.raises(SEAdoptionDuplicateStepError):
            registry.register(ScanStep)
        assert registry.steps() == [ScanStep]

    def test_two_registries_share_nothing(self) -> None:
        first = AdoptStepRegistry([ScanStep])
        second = AdoptStepRegistry([ScanStep])
        first.register(LateStep)
        assert second.steps() == [ScanStep]
        assert AdoptStage.INSTRUCTION not in [step.STAGE for step in second.steps()]
