from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.pending.exception import (
    SEInvalidPendingMoveException,
    SEPendingMoveInvalidRoadmapId,
    SEPendingMoveInvalidState,
)
from hscaffold.model.module.board.cache.pending.pending import PendingMove

VALID = {"roadmap-id": "T6.01", "state": "running"}


class TestPendingMove:
    def test_defaults(self) -> None:
        move = PendingMove.model_validate(VALID)
        assert move.roadmap_id == "T6.01"
        assert move.state is TicketState.RUNNING

    def test_full_valid_construction(self) -> None:
        move = PendingMove(roadmap_id=" T6.01 ", state=TicketState.DONE)
        assert move.roadmap_id == "T6.01"
        assert move.state is TicketState.DONE

    @pytest.mark.parametrize("field", ["roadmap-id", "state"])
    def test_none_becomes_the_default(self, field: str) -> None:
        """Neither field has a default, so ``None`` is refused."""
        with pytest.raises((SEInvalidPendingMoveException, ValidationError)):
            PendingMove.model_validate({**VALID, field: None})

    @pytest.mark.parametrize("field", ["roadmap-id", "state"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises((SEInvalidPendingMoveException, ValidationError)):
            PendingMove.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("roadmap-id", "", SEPendingMoveInvalidRoadmapId),
            ("roadmap-id", "X1", SEPendingMoveInvalidRoadmapId),
            ("roadmap-id", 3, SEPendingMoveInvalidRoadmapId),
            ("state", "", SEPendingMoveInvalidState),
            ("state", "nowhere", SEPendingMoveInvalidState),
            ("state", 3, SEPendingMoveInvalidState),
            ("state", True, SEPendingMoveInvalidState),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            PendingMove.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidPendingMoveException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidPendingMoveException, ValidationError)):
            PendingMove.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        move = PendingMove.model_validate(VALID)
        dumped = move.model_dump(mode="json", by_alias=True)
        assert dumped == VALID
        assert PendingMove.model_validate(dumped) == move
        assert PendingMove.model_validate_json(move.model_dump_json(by_alias=True)) == move

    def test_the_model_is_frozen(self) -> None:
        move = PendingMove.model_validate(VALID)
        with pytest.raises(ValidationError):
            move.state = TicketState.DONE  # type: ignore[misc]
