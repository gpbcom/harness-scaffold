from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.throttle.slot.exception import (
    SEInvalidThrottleSlotException,
    SEThrottleSlotInvalidForced,
    SEThrottleSlotInvalidRepository,
    SEThrottleSlotInvalidRun,
    SEThrottleSlotInvalidSlotId,
    SEThrottleSlotInvalidTakenAt,
    SEThrottleSlotInvalidTask,
    SEThrottleSlotInvalidWarning,
)
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot

TAKEN = datetime(2026, 5, 1, 12, 0, 0, tzinfo=UTC)
SLOT_ID = "0123456789abcdef0123456789abcdef"
WARNING = "The throttle waited too long, so the agent starts without a slot."


def valid_data() -> Dict[str, JsonValue]:
    return {"repository": "harness-scaffold", "task": "K02", "taken-at": TAKEN.isoformat()}


def a_slot(**changes: JsonValue) -> ThrottleSlot:
    data = valid_data()
    data.update(changes)
    return ThrottleSlot.model_validate(data)


class TestThrottleSlot:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("repository", SEThrottleSlotInvalidRepository),
            ("task", SEThrottleSlotInvalidTask),
            ("taken-at", SEThrottleSlotInvalidTakenAt),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        slot = a_slot()
        assert slot.slot_id is None
        assert slot.run is None
        assert slot.forced is False
        assert slot.warning is None
        data = valid_data()
        del data[field]
        with pytest.raises(exception):
            ThrottleSlot.model_validate(data)

    def test_full_valid_construction(self) -> None:
        slot = ThrottleSlot(
            slot_id=SLOT_ID,
            repository="harness-scaffold",
            run="T9.53",
            task="K02",
            taken_at=TAKEN,
            forced=True,
            warning=WARNING,
        )
        assert slot.slot_id == SLOT_ID
        assert slot.repository == "harness-scaffold"
        assert slot.run == "T9.53"
        assert slot.task == "K02"
        assert slot.taken_at == TAKEN
        assert slot.forced is True
        assert slot.warning == WARNING

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("repository", SEThrottleSlotInvalidRepository),
            ("task", SEThrottleSlotInvalidTask),
            ("taken-at", SEThrottleSlotInvalidTakenAt),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_slot(**{field: None})

    def test_none_for_the_optional_keys_becomes_their_default(self) -> None:
        slot = a_slot(**{"slot-id": None, "run": None, "forced": None, "warning": None})
        assert slot.slot_id is None
        assert slot.run is None
        assert slot.forced is False
        assert slot.warning is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("slot-id", "", SEThrottleSlotInvalidSlotId),
            ("slot-id", 5, SEThrottleSlotInvalidSlotId),
            ("repository", "", SEThrottleSlotInvalidRepository),
            ("repository", "   ", SEThrottleSlotInvalidRepository),
            ("repository", 5, SEThrottleSlotInvalidRepository),
            ("run", "   ", SEThrottleSlotInvalidRun),
            ("run", True, SEThrottleSlotInvalidRun),
            ("task", "", SEThrottleSlotInvalidTask),
            ("task", 5, SEThrottleSlotInvalidTask),
            ("taken-at", "2026-05-01T12:00:00", SEThrottleSlotInvalidTakenAt),
            ("taken-at", datetime(2026, 5, 1, 12, 0, 0), SEThrottleSlotInvalidTakenAt),
            ("taken-at", "yesterday", SEThrottleSlotInvalidTakenAt),
            ("taken-at", 12, SEThrottleSlotInvalidTakenAt),
            ("forced", "yes", SEThrottleSlotInvalidForced),
            ("forced", 1, SEThrottleSlotInvalidForced),
            ("warning", "   ", SEThrottleSlotInvalidWarning),
            ("warning", 5, SEThrottleSlotInvalidWarning),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_slot(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_slot(colour="red")

    def test_round_trip(self) -> None:
        changes: Dict[str, JsonValue] = {"slot-id": SLOT_ID, "run": "T9.53", "forced": True, "warning": WARNING}
        slot = a_slot(**changes)
        assert ThrottleSlot.model_validate(slot.model_dump()) == slot
        assert ThrottleSlot.model_validate_json(slot.model_dump_json()) == slot

    def test_the_keys_are_kebab_case_in_the_json(self) -> None:
        dumped = a_slot().model_dump_json()
        assert '"slot-id"' in dumped
        assert '"taken-at"' in dumped

    def test_the_text_keys_are_stripped(self) -> None:
        slot = a_slot(repository=" repo ", run=" T9.53 ", task=" K02 ", forced=True, warning=f" {WARNING} ")
        assert (slot.repository, slot.run, slot.task, slot.warning) == ("repo", "T9.53", "K02", WARNING)

    def test_a_forced_slot_without_a_warning_is_refused(self) -> None:
        with pytest.raises(SEThrottleSlotInvalidWarning):
            a_slot(forced=True)

    def test_a_slot_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_slot().task = "K03"

    @pytest.mark.parametrize(
        "exception",
        [
            SEThrottleSlotInvalidForced,
            SEThrottleSlotInvalidRepository,
            SEThrottleSlotInvalidRun,
            SEThrottleSlotInvalidSlotId,
            SEThrottleSlotInvalidTakenAt,
            SEThrottleSlotInvalidTask,
            SEThrottleSlotInvalidWarning,
        ],
    )
    def test_every_exception_is_an_invalid_slot_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidThrottleSlotException)
        assert issubclass(SEInvalidThrottleSlotException, SEInvalidModelException)
