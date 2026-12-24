from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.pack.exception import (
    SEDonePackInvalidPack,
    SEDonePackInvalidSteps,
    SEDonePackStepMismatch,
    SEInvalidDonePackException,
)
from hscaffold.model.module.ticket.done.pack.pack import DonePack
from hscaffold.model.module.ticket.done.step.step import DoneStep


def step_data(pack: str = "python") -> Dict[str, JsonValue]:
    return {"pack": pack, "command": {"name": "lint", "arguments": ["ruff", "check"]}}


def valid_data() -> Dict[str, JsonValue]:
    return {"pack": "python", "steps": [step_data()]}


class TestDonePack:
    def test_defaults(self) -> None:
        item = DonePack.model_validate({"pack": "python"})

        assert item.steps == []
        assert DonePack.model_fields["pack"].is_required()

    def test_full_valid_construction(self) -> None:
        step = DoneStep.model_validate(step_data())

        item = DonePack(pack=" python ", steps=[step])

        assert item.pack == "python"
        assert item.steps == [step]

    def test_none_becomes_the_default(self) -> None:
        assert DonePack.model_validate({"pack": "python", "steps": None}).steps == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pack", "", SEDonePackInvalidPack),
            ("pack", "  ", SEDonePackInvalidPack),
            ("pack", None, SEDonePackInvalidPack),
            ("pack", 5, SEDonePackInvalidPack),
            ("steps", "lint", SEDonePackInvalidSteps),
            ("steps", 5, SEDonePackInvalidSteps),
            ("steps", ["lint"], SEDonePackInvalidSteps),
            ("steps", [5], SEDonePackInvalidSteps),
            ("steps", [None], SEDonePackInvalidSteps),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            DonePack.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            DonePack.model_validate(data)

    def test_round_trip(self) -> None:
        item = DonePack.model_validate(valid_data())

        assert DonePack.model_validate(item.model_dump()) == item
        assert DonePack.model_validate_json(item.model_dump_json()) == item

    def test_a_step_of_another_pack_is_refused(self) -> None:
        with pytest.raises(SEDonePackStepMismatch):
            DonePack.model_validate({"pack": "python", "steps": [step_data(), step_data("typescript")]})

    @pytest.mark.parametrize("exception", [SEDonePackInvalidPack, SEDonePackInvalidSteps, SEDonePackStepMismatch])
    def test_every_exception_is_an_invalid_done_pack_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidDonePackException)
        assert issubclass(SEInvalidDonePackException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        item = DonePack.model_validate(valid_data())

        with pytest.raises(ValidationError):
            item.pack = "other"
