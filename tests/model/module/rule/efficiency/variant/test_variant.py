from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.module.rule.efficiency.variant.exception import (
    SEInvalidVariantGroupException,
    SEVariantGroupInvalidContext,
    SEVariantGroupInvalidCost,
    SEVariantGroupInvalidFindings,
    SEVariantGroupInvalidKind,
    SEVariantGroupInvalidRework,
    SEVariantGroupInvalidSteps,
    SEVariantGroupInvalidTimeS,
    SEVariantGroupInvalidTokens,
    SEVariantGroupInvalidValue,
)
from hscaffold.model.module.rule.efficiency.variant.variant import VariantGroup


class TestVariantGroup:
    def test_defaults(self) -> None:
        group = VariantGroup.model_validate({"kind": "agent-pack", "value": "a@1", "context": "c", "steps": 1})

        assert group.kind is ShapingInputKind.AGENT_PACK
        assert group.value == "a@1"
        assert group.context == "c"
        assert group.steps == 1
        assert group.time_s is None
        assert group.tokens is None
        assert group.cost is None
        assert group.rework is None
        assert group.findings is None

    def test_full_valid_construction(self) -> None:
        group = VariantGroup.model_validate(
            {
                "kind": "personal-variant",
                "value": " a.md not known ",
                "context": " catalogue c@1 ",
                "steps": 4,
                "time-s": 90,
                "tokens": 1200,
                "cost": 0.25,
                "rework": 1,
                "findings": 2,
            }
        )

        assert group.kind is ShapingInputKind.PERSONAL_VARIANT
        assert group.value == "a.md not known"
        assert group.context == "catalogue c@1"
        assert group.steps == 4
        assert group.time_s == 90
        assert group.tokens == 1200
        assert group.cost == 0.25
        assert group.rework == 1
        assert group.findings == 2

    @pytest.mark.parametrize("kind", list(ShapingInputKind))
    def test_an_enum_member_is_accepted_as_a_kind(self, kind: ShapingInputKind) -> None:
        group = VariantGroup.model_validate({"kind": kind, "value": "v", "context": "c", "steps": 1})

        assert group.kind is kind

    @pytest.mark.parametrize("field", ["time-s", "tokens", "cost", "rework", "findings"])
    def test_zero_is_a_known_figure(self, field: str) -> None:
        group = VariantGroup.model_validate({"kind": "catalogue", "value": "v", "context": "c", "steps": 1, field: 0})

        assert group.model_dump()[field] == 0

    def test_a_whole_number_is_accepted_as_a_cost(self) -> None:
        group = VariantGroup.model_validate({"kind": "catalogue", "value": "v", "context": "c", "steps": 1, "cost": 3})

        assert group.cost == 3.0

    def test_none_becomes_the_default(self) -> None:
        data: Dict[str, JsonValue] = {"kind": "catalogue", "value": "v", "context": "c", "steps": 1}
        group = VariantGroup.model_validate(
            {**data, "time-s": None, "tokens": None, "cost": None, "rework": None, "findings": None}
        )

        assert group == VariantGroup.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "nope", SEVariantGroupInvalidKind),
            ("kind", "agent_pack", SEVariantGroupInvalidKind),
            ("kind", 5, SEVariantGroupInvalidKind),
            ("kind", None, SEVariantGroupInvalidKind),
            ("value", "", SEVariantGroupInvalidValue),
            ("value", "   ", SEVariantGroupInvalidValue),
            ("value", 5, SEVariantGroupInvalidValue),
            ("value", None, SEVariantGroupInvalidValue),
            ("context", "", SEVariantGroupInvalidContext),
            ("context", "   ", SEVariantGroupInvalidContext),
            ("context", 5, SEVariantGroupInvalidContext),
            ("context", None, SEVariantGroupInvalidContext),
            ("steps", 0, SEVariantGroupInvalidSteps),
            ("steps", -1, SEVariantGroupInvalidSteps),
            ("steps", True, SEVariantGroupInvalidSteps),
            ("steps", "3", SEVariantGroupInvalidSteps),
            ("steps", 1.5, SEVariantGroupInvalidSteps),
            ("steps", None, SEVariantGroupInvalidSteps),
            ("time-s", "3", SEVariantGroupInvalidTimeS),
            ("time-s", 1.5, SEVariantGroupInvalidTimeS),
            ("tokens", "3", SEVariantGroupInvalidTokens),
            ("tokens", 1.5, SEVariantGroupInvalidTokens),
            ("cost", "3", SEVariantGroupInvalidCost),
            ("rework", "3", SEVariantGroupInvalidRework),
            ("rework", 1.5, SEVariantGroupInvalidRework),
            ("findings", "3", SEVariantGroupInvalidFindings),
            ("findings", 1.5, SEVariantGroupInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"kind": "catalogue", "value": "v", "context": "c", "steps": 1}
        data[field] = value

        with pytest.raises(exception):
            VariantGroup.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("time-s", SEVariantGroupInvalidTimeS),
            ("tokens", SEVariantGroupInvalidTokens),
            ("cost", SEVariantGroupInvalidCost),
            ("rework", SEVariantGroupInvalidRework),
            ("findings", SEVariantGroupInvalidFindings),
        ],
    )
    @pytest.mark.parametrize("value", [True, False, -1])
    def test_a_boolean_or_negative_figure_is_refused(
        self, field: str, value: JsonValue, exception: Type[Exception]
    ) -> None:
        with pytest.raises(exception):
            VariantGroup.model_validate({"kind": "catalogue", "value": "v", "context": "c", "steps": 1, field: value})

    @pytest.mark.parametrize(
        "exception",
        [
            SEVariantGroupInvalidContext,
            SEVariantGroupInvalidCost,
            SEVariantGroupInvalidFindings,
            SEVariantGroupInvalidKind,
            SEVariantGroupInvalidRework,
            SEVariantGroupInvalidSteps,
            SEVariantGroupInvalidTimeS,
            SEVariantGroupInvalidTokens,
            SEVariantGroupInvalidValue,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidVariantGroupException)
        assert issubclass(SEInvalidVariantGroupException, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["colour", "time_s"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError):
            VariantGroup.model_validate({"kind": "catalogue", "value": "v", "context": "c", "steps": 1, key: 1})

    def test_the_model_is_frozen(self) -> None:
        group = VariantGroup.model_validate({"kind": "catalogue", "value": "v", "context": "c", "steps": 1})

        with pytest.raises(ValidationError):
            group.steps = 2

    def test_round_trip(self) -> None:
        group = VariantGroup.model_validate(
            {
                "kind": "workflow-pack",
                "value": "v",
                "context": "c",
                "steps": 2,
                "time-s": 90,
                "tokens": 1200,
                "cost": 0.25,
                "rework": 1,
                "findings": 2,
            }
        )

        assert "time-s" in group.model_dump()
        assert VariantGroup.model_validate(group.model_dump()) == group
        assert VariantGroup.model_validate_json(group.model_dump_json()) == group
