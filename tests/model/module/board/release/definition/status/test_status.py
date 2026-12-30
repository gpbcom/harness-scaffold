from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState
from hscaffold.model.module.board.release.definition.status.exception import (
    SEInvalidReleaseStatusException,
    SEReleaseStatusInvalidDefinition,
    SEReleaseStatusInvalidLeft,
    SEReleaseStatusInvalidState,
    SEReleaseStatusLeftMismatch,
)
from hscaffold.model.module.board.release.definition.status.status import ReleaseStatus

DEFINITION: Dict[str, JsonValue] = {
    "version": "1.0.0",
    "name": "First release",
    "step_kind": "phase",
    "step": ["P1"],
    "line": 4,
}


def a_status(**changes: JsonValue) -> ReleaseStatus:
    data: Dict[str, JsonValue] = {"definition": DEFINITION, "state": "pending"}
    data.update(changes)
    return ReleaseStatus.model_validate(data)


class TestReleaseStatus:
    def test_defaults(self) -> None:
        assert a_status().left == []

    @pytest.mark.parametrize("field", ["definition", "state"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"definition": DEFINITION, "state": "pending"}
        del data[field]
        with pytest.raises((SEInvalidReleaseStatusException, ValidationError)):
            ReleaseStatus.model_validate(data)

    def test_full_valid_construction(self) -> None:
        definition = ReleaseDefinition.model_validate(DEFINITION)
        status = ReleaseStatus(definition=definition, state=ReleaseDefinitionState.PENDING, left=["T2.01"])
        assert status.definition == definition
        assert status.state is ReleaseDefinitionState.PENDING
        assert status.left == ["T2.01"]

    def test_a_definition_is_accepted_as_its_mapping(self) -> None:
        assert a_status().definition == ReleaseDefinition.model_validate(DEFINITION)

    def test_none_becomes_the_default(self) -> None:
        assert a_status(left=None).left == []

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("definition", SEReleaseStatusInvalidDefinition), ("state", SEReleaseStatusInvalidState)],
    )
    def test_a_required_field_set_to_none_is_refused(
        self, field: str, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            a_status(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("definition", "1.0.0", SEReleaseStatusInvalidDefinition),
            ("definition", 3, SEReleaseStatusInvalidDefinition),
            ("definition", [], SEReleaseStatusInvalidDefinition),
            ("state", "done", SEReleaseStatusInvalidState),
            ("state", "", SEReleaseStatusInvalidState),
            ("state", True, SEReleaseStatusInvalidState),
            ("left", "T2.01", SEReleaseStatusInvalidLeft),
            ("left", [""], SEReleaseStatusInvalidLeft),
            ("left", ["P1"], SEReleaseStatusInvalidLeft),
            ("left", ["E1.1"], SEReleaseStatusInvalidLeft),
            ("left", ["T1.1"], SEReleaseStatusInvalidLeft),
            ("left", [3], SEReleaseStatusInvalidLeft),
            ("left", [True], SEReleaseStatusInvalidLeft),
            ("left", ["T2.01", "T2.01"], SEReleaseStatusInvalidLeft),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_status(**{field: bad})

    def test_the_tickets_left_are_sorted_by_phase_then_ticket_number(self) -> None:
        assert a_status(left=["T10.01", "T2.01"]).left == ["T2.01", "T10.01"]
        assert a_status(left=["T2.10", "T10.02", "T2.02"]).left == ["T2.02", "T2.10", "T10.02"]

    @pytest.mark.parametrize("state", ["reached", "released"])
    def test_only_a_pending_release_lists_tickets_left(self, state: str) -> None:
        with pytest.raises(SEReleaseStatusLeftMismatch):
            a_status(state=state, left=["T2.01"])

    @pytest.mark.parametrize("state", ["pending", "reached", "released"])
    def test_every_state_accepts_no_ticket_left(self, state: str) -> None:
        status = a_status(state=state, left=[])
        assert status.state is ReleaseDefinitionState(state)
        assert status.left == []

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_status(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_status().state = ReleaseDefinitionState.REACHED

    @pytest.mark.parametrize(
        "exception",
        [
            SEReleaseStatusInvalidDefinition,
            SEReleaseStatusInvalidLeft,
            SEReleaseStatusInvalidState,
            SEReleaseStatusLeftMismatch,
        ],
    )
    def test_each_status_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidReleaseStatusException)
        assert issubclass(SEInvalidReleaseStatusException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        status = a_status(left=["T2.01"])
        assert ReleaseStatus.model_validate(status.model_dump(mode="json")) == status
        assert ReleaseStatus.model_validate_json(status.model_dump_json()) == status
