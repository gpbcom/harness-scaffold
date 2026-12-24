from __future__ import annotations

# Standard library imports
from typing import List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.state.exception import (
    SEInvalidLinearStateException,
    SELinearStateInvalidId,
    SELinearStateInvalidName,
    SELinearStateInvalidType,
)
from hscaffold.model.extension.adapter.pm.linear.state.state import LinearState


class TestLinearState:
    VALID = {
        "id": "s-1",
        "name": "In Progress",
        "type": "started",
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in LinearState.model_fields.values())
        with pytest.raises(ValidationError):
            LinearState.model_validate({})

    def test_full_valid_construction(self) -> None:
        state = LinearState.model_validate(self.VALID)
        assert state.id == "s-1"
        assert state.name == "In Progress"
        assert state.type == "started"
        assert LinearState(id="s-1", name="In Progress", type="started") == state
        assert LinearState.model_validate({"id": "  s-1  ", "name": "  In Progress  ", "type": "  started  "}) == state

    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("id", "id", SELinearStateInvalidId),
            ("name", "name", SELinearStateInvalidName),
            ("type", "type", SELinearStateInvalidType),
        ],
    )
    def test_none_becomes_the_default(
        self, key: str, label: str, exception: Type[SEInvalidLinearStateException]
    ) -> None:
        with pytest.raises(exception):
            LinearState.model_validate({**self.VALID, key: None})

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["x"]])
    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("id", "id", SELinearStateInvalidId),
            ("name", "name", SELinearStateInvalidName),
            ("type", "type", SELinearStateInvalidType),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        label: str,
        exception: Type[SEInvalidLinearStateException],
        value: Union[str, int, bool, List[str]],
    ) -> None:
        with pytest.raises(exception) as caught:
            LinearState.model_validate({**self.VALID, key: value})
        assert caught.value.cause == f"Invalid {label}: {value!r}."
        assert caught.value.action.startswith("Must be ")
        assert isinstance(caught.value, SEInvalidLinearStateException)
        assert isinstance(caught.value, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["colour", "token"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises((SEInvalidLinearStateException, ValidationError)):
            LinearState.model_validate({**self.VALID, key: "value"})

    def test_round_trip(self) -> None:
        state = LinearState.model_validate(self.VALID)
        dumped = state.model_dump()
        assert set(dumped) == {"id", "name", "type"}
        assert LinearState.model_validate(dumped) == state
        assert LinearState.model_validate_json(state.model_dump_json()) == state

    def test_the_model_is_frozen(self) -> None:
        state = LinearState.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            state.id = "other"
