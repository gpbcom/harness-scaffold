from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.exception import (
    SEDriftFindingInvalidDetail,
    SEDriftFindingInvalidPath,
    SEDriftFindingInvalidState,
    SEInvalidDriftFindingException,
)
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding


class TestDriftFinding:
    def test_defaults(self) -> None:
        finding = DriftFinding(path="a/b.md", state=DriftState.DRIFTED)

        assert finding.path == "a/b.md"
        assert finding.state is DriftState.DRIFTED
        assert finding.detail is None

    def test_full_valid_construction(self) -> None:
        finding = DriftFinding(path="  .claude/x.md\n", state=DriftState.UNREADABLE, detail="  Permission denied. ")

        assert finding.path == ".claude/x.md"
        assert finding.state is DriftState.UNREADABLE
        assert finding.detail == "Permission denied."

    def test_none_becomes_the_default(self) -> None:
        finding = DriftFinding.model_validate({"path": "a", "state": "missing", "detail": None})

        assert finding.detail is None

    def test_a_state_given_as_its_value_becomes_the_member(self) -> None:
        assert DriftFinding.model_validate({"path": "a", "state": "missing"}).state is DriftState.MISSING

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEDriftFindingInvalidPath),
            ("path", "   ", SEDriftFindingInvalidPath),
            ("path", 5, SEDriftFindingInvalidPath),
            ("path", None, SEDriftFindingInvalidPath),
            ("path", ["a"], SEDriftFindingInvalidPath),
            ("state", "clean", SEDriftFindingInvalidState),
            ("state", "", SEDriftFindingInvalidState),
            ("state", 5, SEDriftFindingInvalidState),
            ("state", None, SEDriftFindingInvalidState),
            ("detail", "", SEDriftFindingInvalidDetail),
            ("detail", "  ", SEDriftFindingInvalidDetail),
            ("detail", 5, SEDriftFindingInvalidDetail),
            ("detail", ["a"], SEDriftFindingInvalidDetail),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"path": "a", "state": "drifted"}
        data[field] = value

        with pytest.raises(exception):
            DriftFinding.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidDriftFindingException)
        assert issubclass(SEInvalidDriftFindingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DriftFinding.model_validate({"path": "a", "state": "drifted", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        finding = DriftFinding(path="a", state=DriftState.DRIFTED)

        with pytest.raises(ValidationError):
            finding.path = "b"

    def test_round_trip(self) -> None:
        finding = DriftFinding(path="a/b", state=DriftState.UNREADABLE, detail="No access.")

        assert DriftFinding.model_validate(finding.model_dump()) == finding
        assert DriftFinding.model_validate(finding.model_dump(mode="json")) == finding
        assert finding.model_dump(mode="json")["state"] == "unreadable"
