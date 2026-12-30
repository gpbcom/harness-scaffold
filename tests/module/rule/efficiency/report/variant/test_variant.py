from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.model.module.rule.efficiency.step.step import StepFigures
from hscaffold.model.module.rule.efficiency.variant.variant import VariantGroup
from hscaffold.module.rule.efficiency.report.variant.variant import VariantComparison

PACK_HASH = "sha256:" + "a" * 64
FIRST_HASH = "sha256:" + "b" * 64
SECOND_HASH = "sha256:" + "c" * 64


class TestVariantComparison:
    def _pack(self, name: str = "zeta-flow", version: Optional[str] = "1.2.0") -> Dict[str, JsonValue]:
        return {"kind": "workflow-pack", "name": name, "version": version, "hash": PACK_HASH}

    def _override(self, path: str, digest: Optional[str] = FIRST_HASH) -> Dict[str, JsonValue]:
        return {"kind": "override", "path": path, "hash": digest}

    def _step(
        self,
        task: str,
        inputs: Optional[List[Dict[str, JsonValue]]],
        company: Optional[str] = None,
        figures: Optional[Dict[str, JsonValue]] = None,
    ) -> StepFigures:
        data: Dict[str, JsonValue] = {"ticket": "T9.99", "task": task, **(figures or {})}
        shaping = None
        if inputs is not None:
            record: Dict[str, JsonValue] = {"inputs": list(inputs)}
            if company is not None:
                record["company-version"] = company
            shaping = StepShaping.model_validate(record)
        return StepFigures.model_validate({**data, "shaping": shaping})

    @pytest.mark.parametrize(
        ("inputs", "expected"),
        [
            (None, "not known"),
            ([], "none"),
            (
                [{"kind": "override", "path": "o/b.yaml", "hash": SECOND_HASH}],
                f"o/b.yaml {SECOND_HASH}",
            ),
            (
                [
                    {"kind": "override", "path": "o/b.yaml", "hash": SECOND_HASH},
                    {"kind": "override", "path": "o/a.yaml"},
                ],
                f"o/a.yaml not known, o/b.yaml {SECOND_HASH}",
            ),
        ],
    )
    def test_the_value_of_a_step_is_its_sorted_inputs_of_the_kind(
        self, inputs: Optional[List[Dict[str, JsonValue]]], expected: str
    ) -> None:
        step = self._step("K01", inputs)

        assert VariantComparison().value_of(step, ShapingInputKind.OVERRIDE) == expected

    def test_the_context_of_a_step_is_its_other_inputs_then_the_company(self) -> None:
        step = self._step("K01", [self._pack(), self._override("o/a.yaml")], company="3")

        context = VariantComparison().context_of(step, ShapingInputKind.OVERRIDE)

        assert context == f"zeta-flow@1.2.0 {PACK_HASH}, company 3"

    def test_the_context_leaves_out_the_kind_compared_and_sorts_the_others(self) -> None:
        step = self._step("K01", [self._pack("zeta-flow"), self._pack("alpha-flow"), self._override("o/a.yaml")])

        context = VariantComparison().context_of(step, ShapingInputKind.OVERRIDE)

        assert context == f"alpha-flow@1.2.0 {PACK_HASH}, zeta-flow@1.2.0 {PACK_HASH}"

    @pytest.mark.parametrize(
        ("inputs", "expected"),
        [(None, "not known"), ([], "none"), ([{"kind": "override", "path": "o/a.yaml"}], "none")],
    )
    def test_a_step_without_other_inputs_has_no_context_to_name(
        self, inputs: Optional[List[Dict[str, JsonValue]]], expected: str
    ) -> None:
        step = self._step("K01", inputs)

        assert VariantComparison().context_of(step, ShapingInputKind.OVERRIDE) == expected

    def test_a_context_with_one_value_only_is_left_out(self) -> None:
        steps = [
            self._step("K01", [self._pack(), self._override("o/a.yaml")]),
            self._step("K02", [self._pack(), self._override("o/a.yaml")]),
            self._step("K03", [self._pack(version="2.0.0"), self._override("o/b.yaml")]),
        ]

        assert VariantComparison().groups(steps, ShapingInputKind.OVERRIDE) == []

    def test_the_known_figures_of_a_group_are_summed_and_the_groups_sorted(self) -> None:
        pack = self._pack()
        first = self._override("o/a.yaml")
        second = self._override("o/b.yaml", SECOND_HASH)
        steps = [
            self._step("K01", [pack, second], figures={"time-s": 5, "tokens": 10, "cost": 0.5}),
            self._step("K02", [pack, first], figures={"time-s": 10, "rework": 1, "findings": 0}),
            self._step("K03", [pack, first], figures={"time-s": 20, "rework": 2}),
        ]

        groups = VariantComparison().groups(steps, ShapingInputKind.OVERRIDE)

        context = f"zeta-flow@1.2.0 {PACK_HASH}"
        assert groups == [
            VariantGroup.model_validate(
                {
                    "kind": "override",
                    "value": f"o/a.yaml {FIRST_HASH}",
                    "context": context,
                    "steps": 2,
                    "time-s": 30,
                    "rework": 3,
                    "findings": 0,
                }
            ),
            VariantGroup.model_validate(
                {
                    "kind": "override",
                    "value": f"o/b.yaml {SECOND_HASH}",
                    "context": context,
                    "steps": 1,
                    "time-s": 5,
                    "tokens": 10,
                    "cost": 0.5,
                }
            ),
        ]

    def test_a_step_without_the_input_is_compared_as_none(self) -> None:
        steps = [
            self._step("K01", [self._pack()]),
            self._step("K02", [self._pack(), self._override("o/a.yaml")]),
        ]

        groups = VariantComparison().groups(steps, ShapingInputKind.OVERRIDE)

        assert [group.value for group in groups] == ["none", f"o/a.yaml {FIRST_HASH}"]

    def test_steps_recorded_before_the_record_fall_under_not_known(self) -> None:
        comparison = VariantComparison()
        old = [self._step("K01", None, figures={"time-s": 7}), self._step("K02", None)]
        new = [self._step("K03", []), self._step("K04", [self._override("o/a.yaml")])]

        groups = comparison.groups([*old, *new], ShapingInputKind.OVERRIDE)

        assert comparison.value_of(old[0], ShapingInputKind.OVERRIDE) == VariantComparison.NOT_KNOWN
        assert comparison.context_of(old[0], ShapingInputKind.OVERRIDE) == VariantComparison.NOT_KNOWN
        assert comparison.groups(old, ShapingInputKind.OVERRIDE) == []
        assert [(group.context, group.steps) for group in groups] == [("none", 1), ("none", 1)]

    def test_the_section_writes_the_header_and_one_row_per_group(self) -> None:
        groups = [
            VariantGroup.model_validate(
                {
                    "kind": "override",
                    "value": "a",
                    "context": "none",
                    "steps": 2,
                    "time-s": 30,
                    "tokens": 100,
                    "cost": 0.25,
                    "rework": 0,
                    "findings": 4,
                }
            ),
            VariantGroup.model_validate({"kind": "override", "value": "b", "context": "none", "steps": 1}),
        ]

        text = VariantComparison().section(groups)

        assert text == (
            "## Variants\n"
            "\n"
            "| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| override | a | none | 2 | 30 | 100 | 0.25 | 0 | 4 |\n"
            "| override | b | none | 1 | not known | not known | not known | not known | not known |\n"
        )

    def test_the_section_without_a_group_says_there_is_no_variant(self) -> None:
        text = VariantComparison().section([])

        assert text == "## Variants\n\nNo variant to compare: no input changed alone.\n"
