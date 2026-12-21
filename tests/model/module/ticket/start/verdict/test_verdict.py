from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.model.module.ticket.start.verdict.exception import (
    SEInvalidStartVerdictException,
    SEStartVerdictInvalidPlace,
    SEStartVerdictInvalidReasons,
    SEStartVerdictInvalidState,
    SEStartVerdictInvalidTicket,
    SEStartVerdictPlaceMismatch,
    SEStartVerdictReasonMissing,
)
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket": "T5.11", "state": "ready"}


class TestStartVerdict:
    def test_defaults(self) -> None:
        verdict = StartVerdict.model_validate(valid_data())

        assert verdict.place is StartPlace.CHECKOUT
        assert verdict.reasons == []
        assert StartVerdict.model_fields["ticket"].is_required()
        assert StartVerdict.model_fields["state"].is_required()

    def test_full_valid_construction(self) -> None:
        verdict = StartVerdict.model_validate(
            {"ticket": " T5.11 ", "state": StartState.READY, "place": StartPlace.WORKTREE, "reasons": [" Shared. "]}
        )

        assert verdict.ticket == "T5.11"
        assert verdict.state is StartState.READY
        assert verdict.place is StartPlace.WORKTREE
        assert verdict.reasons == ["Shared."]

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data.update({"place": None, "reasons": None})

        verdict = StartVerdict.model_validate(data)

        assert verdict.place is StartPlace.CHECKOUT
        assert verdict.reasons == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEStartVerdictInvalidTicket),
            ("ticket", "  ", SEStartVerdictInvalidTicket),
            ("ticket", "T5.1", SEStartVerdictInvalidTicket),
            ("ticket", "5.11", SEStartVerdictInvalidTicket),
            ("ticket", None, SEStartVerdictInvalidTicket),
            ("ticket", 5, SEStartVerdictInvalidTicket),
            ("state", "unknown", SEStartVerdictInvalidState),
            ("state", "READY", SEStartVerdictInvalidState),
            ("state", None, SEStartVerdictInvalidState),
            ("state", True, SEStartVerdictInvalidState),
            ("state", 5, SEStartVerdictInvalidState),
            ("place", "main", SEStartVerdictInvalidPlace),
            ("place", True, SEStartVerdictInvalidPlace),
            ("place", 5, SEStartVerdictInvalidPlace),
            ("reasons", "bad", SEStartVerdictInvalidReasons),
            ("reasons", [5], SEStartVerdictInvalidReasons),
            ("reasons", [""], SEStartVerdictInvalidReasons),
            ("reasons", ["  "], SEStartVerdictInvalidReasons),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            StartVerdict.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            StartVerdict.model_validate(data)

    def test_round_trip(self) -> None:
        verdict = StartVerdict.model_validate(
            {"ticket": "T5.11", "state": "ready", "place": "worktree", "reasons": ["Shares mergeable files."]}
        )

        assert StartVerdict.model_validate(verdict.model_dump()) == verdict
        assert StartVerdict.model_validate_json(verdict.model_dump_json()) == verdict

    @pytest.mark.parametrize("reasons", [None, []])
    def test_a_held_verdict_without_a_reason_is_refused(self, reasons: JsonValue) -> None:
        with pytest.raises(SEStartVerdictReasonMissing):
            StartVerdict.model_validate({"ticket": "T5.11", "state": "held", "reasons": reasons})

    def test_a_held_verdict_with_a_reason_is_accepted(self) -> None:
        verdict = StartVerdict.model_validate({"ticket": "T5.11", "state": "held", "reasons": ["T5.10 is not done."]})

        assert verdict.state is StartState.HELD

    @pytest.mark.parametrize("state", ["done", "held", "review"])
    def test_only_a_ready_verdict_may_start_in_a_worktree(self, state: str) -> None:
        with pytest.raises(SEStartVerdictPlaceMismatch):
            StartVerdict.model_validate({"ticket": "T5.11", "state": state, "place": "worktree", "reasons": ["Held."]})

    def test_a_ready_verdict_may_start_in_a_worktree(self) -> None:
        verdict = StartVerdict.model_validate({"ticket": "T5.11", "state": "ready", "place": "worktree"})

        assert verdict.place is StartPlace.WORKTREE

    @pytest.mark.parametrize(
        "exception",
        [
            SEStartVerdictInvalidPlace,
            SEStartVerdictInvalidReasons,
            SEStartVerdictInvalidState,
            SEStartVerdictInvalidTicket,
            SEStartVerdictPlaceMismatch,
            SEStartVerdictReasonMissing,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidStartVerdictException)
        assert issubclass(SEInvalidStartVerdictException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        verdict = StartVerdict.model_validate(valid_data())

        with pytest.raises(ValidationError):
            verdict.ticket = "T5.12"
