from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.model.module.rule.efficiency.step.exception import (
    SEInvalidStepFiguresException,
    SEStepFiguresInvalidCost,
    SEStepFiguresInvalidFindings,
    SEStepFiguresInvalidRework,
    SEStepFiguresInvalidShaping,
    SEStepFiguresInvalidTask,
    SEStepFiguresInvalidTicket,
    SEStepFiguresInvalidTimeS,
    SEStepFiguresInvalidTokens,
)
from hscaffold.model.module.rule.efficiency.step.step import StepFigures


class TestStepFigures:
    def test_defaults(self) -> None:
        figures = StepFigures.model_validate({"ticket": "T9.46", "task": "K07"})

        assert figures.ticket == "T9.46"
        assert figures.task == "K07"
        assert figures.shaping is None
        assert figures.time_s is None
        assert figures.tokens is None
        assert figures.cost is None
        assert figures.rework is None
        assert figures.findings is None

    def test_full_valid_construction(self) -> None:
        figures = StepFigures.model_validate(
            {
                "ticket": " T9.46 ",
                "task": " K07 ",
                "shaping": {"company-source": "acme", "company-version": "1.2.0"},
                "time-s": 90,
                "tokens": 1200,
                "cost": 0.25,
                "rework": 1,
                "findings": 2,
            }
        )

        assert figures.ticket == "T9.46"
        assert figures.task == "K07"
        assert figures.shaping == StepShaping.model_validate({"company-source": "acme", "company-version": "1.2.0"})
        assert figures.time_s == 90
        assert figures.tokens == 1200
        assert figures.cost == 0.25
        assert figures.rework == 1
        assert figures.findings == 2

    def test_a_shaping_model_is_accepted_as_it_is(self) -> None:
        shaping = StepShaping.model_validate({"company-version": "2"})

        figures = StepFigures.model_validate({"ticket": "T9.46", "task": "K07", "shaping": shaping})

        assert figures.shaping == shaping

    def test_a_step_recorded_without_shaping_is_valid(self) -> None:
        figures = StepFigures.model_validate({"ticket": "T9.46", "task": "K07", "shaping": None, "tokens": 5})

        assert figures.shaping is None
        assert figures.tokens == 5

    @pytest.mark.parametrize("field", ["time-s", "tokens", "cost", "rework", "findings"])
    def test_zero_is_a_known_figure(self, field: str) -> None:
        figures = StepFigures.model_validate({"ticket": "T9.46", "task": "K07", field: 0})

        assert figures.model_dump()[field] == 0

    def test_a_whole_number_is_accepted_as_a_cost(self) -> None:
        figures = StepFigures.model_validate({"ticket": "T9.46", "task": "K07", "cost": 3})

        assert figures.cost == 3.0

    def test_none_becomes_the_default(self) -> None:
        figures = StepFigures.model_validate(
            {
                "ticket": "T9.46",
                "task": "K07",
                "shaping": None,
                "time-s": None,
                "tokens": None,
                "cost": None,
                "rework": None,
                "findings": None,
            }
        )

        assert figures == StepFigures.model_validate({"ticket": "T9.46", "task": "K07"})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEStepFiguresInvalidTicket),
            ("ticket", "   ", SEStepFiguresInvalidTicket),
            ("ticket", 5, SEStepFiguresInvalidTicket),
            ("ticket", None, SEStepFiguresInvalidTicket),
            ("task", "", SEStepFiguresInvalidTask),
            ("task", "   ", SEStepFiguresInvalidTask),
            ("task", 5, SEStepFiguresInvalidTask),
            ("task", None, SEStepFiguresInvalidTask),
            ("shaping", "shaping", SEStepFiguresInvalidShaping),
            ("shaping", 5, SEStepFiguresInvalidShaping),
            ("shaping", {"colour": "red"}, SEStepFiguresInvalidShaping),
            ("time-s", "3", SEStepFiguresInvalidTimeS),
            ("time-s", 1.5, SEStepFiguresInvalidTimeS),
            ("tokens", "3", SEStepFiguresInvalidTokens),
            ("tokens", 1.5, SEStepFiguresInvalidTokens),
            ("cost", "3", SEStepFiguresInvalidCost),
            ("rework", "3", SEStepFiguresInvalidRework),
            ("rework", 1.5, SEStepFiguresInvalidRework),
            ("findings", "3", SEStepFiguresInvalidFindings),
            ("findings", 1.5, SEStepFiguresInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"ticket": "T9.46", "task": "K07"}
        data[field] = value

        with pytest.raises(exception):
            StepFigures.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("time-s", SEStepFiguresInvalidTimeS),
            ("tokens", SEStepFiguresInvalidTokens),
            ("cost", SEStepFiguresInvalidCost),
            ("rework", SEStepFiguresInvalidRework),
            ("findings", SEStepFiguresInvalidFindings),
        ],
    )
    @pytest.mark.parametrize("value", [True, False, -1])
    def test_a_boolean_or_negative_number_is_refused(
        self, field: str, value: JsonValue, exception: Type[Exception]
    ) -> None:
        with pytest.raises(exception):
            StepFigures.model_validate({"ticket": "T9.46", "task": "K07", field: value})

    @pytest.mark.parametrize(
        "exception",
        [
            SEStepFiguresInvalidCost,
            SEStepFiguresInvalidFindings,
            SEStepFiguresInvalidRework,
            SEStepFiguresInvalidShaping,
            SEStepFiguresInvalidTask,
            SEStepFiguresInvalidTicket,
            SEStepFiguresInvalidTimeS,
            SEStepFiguresInvalidTokens,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidStepFiguresException)
        assert issubclass(SEInvalidStepFiguresException, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["colour", "time_s"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError):
            StepFigures.model_validate({"ticket": "T9.46", "task": "K07", key: 1})

    def test_the_model_is_frozen(self) -> None:
        figures = StepFigures.model_validate({"ticket": "T9.46", "task": "K07"})

        with pytest.raises(ValidationError):
            figures.tokens = 2

    def test_round_trip(self) -> None:
        figures = StepFigures.model_validate(
            {
                "ticket": "T9.46",
                "task": "K07",
                "shaping": {"company-version": "2"},
                "time-s": 90,
                "tokens": 1200,
                "cost": 0.25,
                "rework": 1,
                "findings": 2,
            }
        )

        assert "time-s" in figures.model_dump()
        assert StepFigures.model_validate(figures.model_dump()) == figures
        assert StepFigures.model_validate_json(figures.model_dump_json()) == figures
