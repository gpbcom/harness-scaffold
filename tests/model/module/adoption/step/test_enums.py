from __future__ import annotations

from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry


class TestEnums:
    def test_adopt_stage_members_and_values_follow_the_order_of_the_flow(self) -> None:
        assert [(member.name, member.value) for member in AdoptStage] == [
            ("SCAN", "scan"),
            ("INSTRUCTION", "instruction"),
            ("LINTER", "linter"),
            ("PIPELINE", "pipeline"),
            ("INFERENCE", "inference"),
            ("MERGE", "merge"),
            ("REVIEW", "review"),
            ("INSTALL", "install"),
            ("SCREEN", "screen"),
            ("CAPTURE", "capture"),
            ("DRAW", "draw"),
            ("IMPORTER", "importer"),
        ]

    def test_the_screen_stage_finds_the_screens_of_an_application(self) -> None:
        assert AdoptStage.SCREEN == "screen"

    def test_the_capture_stage_comes_directly_after_the_screen_stage(self) -> None:
        stages = list(AdoptStage)
        assert AdoptStage.CAPTURE == "capture"
        assert stages.index(AdoptStage.CAPTURE) == stages.index(AdoptStage.SCREEN) + 1

    def test_the_registry_finds_the_capture_step_in_the_module_of_its_stage(self) -> None:
        step_class = AdoptStepRegistry().by_stage[AdoptStage.CAPTURE]
        assert step_class.__name__ == "AdoptCaptureStep"
        assert step_class.__module__ == "hscaffold.module.adoption.capture.step.step"

    def test_the_draw_stage_comes_between_the_capture_stage_and_the_importer_stage(self) -> None:
        stages = list(AdoptStage)
        assert AdoptStage.DRAW == "draw"
        assert stages.index(AdoptStage.DRAW) == stages.index(AdoptStage.CAPTURE) + 1
        assert stages.index(AdoptStage.IMPORTER) == stages.index(AdoptStage.DRAW) + 1

    def test_the_registry_finds_the_draw_step_in_the_module_of_its_stage(self) -> None:
        step_class = AdoptStepRegistry().by_stage[AdoptStage.DRAW]
        assert step_class.__name__ == "AdoptDrawStep"
        assert step_class.__module__ == "hscaffold.module.adoption.draw.step.step"

    def test_adopt_stage_values_are_unique(self) -> None:
        assert len({member.value for member in AdoptStage}) == len(list(AdoptStage))

    def test_adopt_stage_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value for member in AdoptStage)
