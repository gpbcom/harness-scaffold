from __future__ import annotations

from hscaffold.model.module.adoption.step.enums import AdoptStage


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
            ("IMPORTER", "importer"),
        ]

    def test_adopt_stage_values_are_unique(self) -> None:
        assert len({member.value for member in AdoptStage}) == len(list(AdoptStage))

    def test_adopt_stage_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value for member in AdoptStage)
