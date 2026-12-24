from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.team.step.exception import (
    SEApprovalStepInvalidKind,
    SEApprovalStepInvalidRoles,
    SEInvalidApprovalStepException,
)
from hscaffold.model.core.config.team.step.step import ApprovalStep


def valid_data() -> Dict[str, JsonValue]:
    return {"kind": "plan", "roles": ["lead"]}


class TestApprovalStep:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ApprovalStep.model_validate({})
        for name in ("kind", "roles"):
            assert ApprovalStep.model_fields[name].is_required(), name

    @pytest.mark.parametrize("kind", ["plan", "push", "release"])
    def test_full_valid_construction(self, kind: str) -> None:
        step = ApprovalStep(kind=f" {kind} ", roles=[" lead ", "developer"])

        assert step.kind == kind
        assert step.roles == ["lead", "developer"]

    @pytest.mark.parametrize(
        ("field", "exception"), [("kind", SEApprovalStepInvalidKind), ("roles", SEApprovalStepInvalidRoles)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ApprovalStep.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "deploy", SEApprovalStepInvalidKind),
            ("kind", "Plan", SEApprovalStepInvalidKind),
            ("kind", "", SEApprovalStepInvalidKind),
            ("kind", 5, SEApprovalStepInvalidKind),
            ("roles", "lead", SEApprovalStepInvalidRoles),
            ("roles", 5, SEApprovalStepInvalidRoles),
            ("roles", [""], SEApprovalStepInvalidRoles),
            ("roles", ["  "], SEApprovalStepInvalidRoles),
            ("roles", [5], SEApprovalStepInvalidRoles),
            ("roles", [True], SEApprovalStepInvalidRoles),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ApprovalStep.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ApprovalStep.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        step = ApprovalStep.model_validate(valid_data())

        assert ApprovalStep.model_validate(step.model_dump()) == step
        assert ApprovalStep.model_validate_json(step.model_dump_json()) == step

    def test_the_model_is_frozen(self) -> None:
        step = ApprovalStep.model_validate(valid_data())

        with pytest.raises(ValidationError):
            step.kind = "push"

    @pytest.mark.parametrize("exception", [SEApprovalStepInvalidKind, SEApprovalStepInvalidRoles])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidApprovalStepException)
        assert issubclass(SEInvalidApprovalStepException, SEInvalidModelException)
