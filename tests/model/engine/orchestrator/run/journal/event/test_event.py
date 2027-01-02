from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.event import exception as journal_event_exceptions
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.event import JournalEvent
from hscaffold.model.engine.orchestrator.run.journal.event.exception import (
    SEInvalidJournalEventException,
    SEJournalEventInvalidBy,
    SEJournalEventInvalidKind,
    SEJournalEventInvalidPid,
    SEJournalEventInvalidReason,
    SEJournalEventInvalidTime,
)

TIME = "2026-12-03T09:12:00Z"


def raw(**changes: Union[JsonValue, datetime]) -> Dict[str, Union[JsonValue, datetime]]:
    data: Dict[str, Union[JsonValue, datetime]] = {"time": TIME, "kind": "start"}
    data.update(changes)
    return data


class TestJournalEvent:
    def test_defaults(self) -> None:
        event = JournalEvent.model_validate(raw())

        assert event.by == "engine"
        assert event.reason is None
        assert event.pid is None
        assert event.task is None
        assert event.waited_s is None
        assert JournalEvent.PID_MIN == 1
        assert JournalEvent.WAITED_S_MIN == 0.0

    def test_full_valid_construction(self) -> None:
        event = JournalEvent.model_validate(
            {
                "time": TIME,
                "kind": "stop",
                "by": " person ",
                "reason": " Stopped by hand. ",
                "pid": 1,
                "task": " K01 ",
                "waited-s": 12.5,
            }
        )

        assert event.time == datetime(2026, 12, 3, 9, 12, tzinfo=UTC)
        assert event.kind is JournalEventKind.STOP
        assert event.by == "person"
        assert event.reason == "Stopped by hand."
        assert event.pid == 1
        assert event.task == "K01"
        assert event.waited_s == 12.5

    @pytest.mark.parametrize(
        "value",
        [
            "2026-12-03T11:12:00+02:00",
            datetime(2026, 12, 3, 11, 12, tzinfo=timezone(timedelta(hours=2))),
        ],
    )
    def test_an_aware_time_is_converted_to_utc(self, value: Union[str, datetime]) -> None:
        event = JournalEvent.model_validate(raw(time=value))

        assert event.time == datetime(2026, 12, 3, 9, 12, tzinfo=UTC)
        assert event.time.utcoffset() == timedelta(0)

    @pytest.mark.parametrize("value", [JournalEventKind.LAUNCH, "launch"])
    def test_a_kind_is_accepted_as_a_member_or_as_its_value(self, value: str) -> None:
        assert JournalEvent.model_validate(raw(kind=value)).kind is JournalEventKind.LAUNCH

    def test_none_becomes_the_default(self) -> None:
        event = JournalEvent.model_validate(
            raw(**{"by": None, "reason": None, "pid": None, "task": None, "waited-s": None})
        )

        assert event.by == "engine"
        assert event.reason is None
        assert event.pid is None
        assert event.task is None
        assert event.waited_s is None

    @pytest.mark.parametrize(("value", "expected"), [(0, 0.0), (7, 7.0), (0.25, 0.25)])
    def test_a_waited_time_is_kept_as_a_float(self, value: float, expected: float) -> None:
        event = JournalEvent.model_validate(raw(**{"waited-s": value}))

        assert event.waited_s == expected
        assert isinstance(event.waited_s, float)

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["K01"]])
    def test_a_bad_task_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(journal_event_exceptions.SEJournalEventInvalidTask):
            JournalEvent.model_validate(raw(task=value))

    @pytest.mark.parametrize("value", [True, False, -1, -0.5, "3", "", [1]])
    def test_a_bad_waited_time_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(journal_event_exceptions.SEJournalEventInvalidWaited):
            JournalEvent.model_validate(raw(**{"waited-s": value}))

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("time", None, SEJournalEventInvalidTime),
            ("time", "", SEJournalEventInvalidTime),
            ("time", "yesterday", SEJournalEventInvalidTime),
            ("time", "2026-12-03T09:12:00", SEJournalEventInvalidTime),
            ("time", datetime(2026, 12, 3, 9, 12), SEJournalEventInvalidTime),
            ("time", 5, SEJournalEventInvalidTime),
            ("time", True, SEJournalEventInvalidTime),
            ("kind", None, SEJournalEventInvalidKind),
            ("kind", "", SEJournalEventInvalidKind),
            ("kind", "pause", SEJournalEventInvalidKind),
            ("kind", "START", SEJournalEventInvalidKind),
            ("kind", 5, SEJournalEventInvalidKind),
            ("by", "", SEJournalEventInvalidBy),
            ("by", "   ", SEJournalEventInvalidBy),
            ("by", 5, SEJournalEventInvalidBy),
            ("by", True, SEJournalEventInvalidBy),
            ("reason", "", SEJournalEventInvalidReason),
            ("reason", "   ", SEJournalEventInvalidReason),
            ("reason", 5, SEJournalEventInvalidReason),
            ("reason", True, SEJournalEventInvalidReason),
            ("pid", 0, SEJournalEventInvalidPid),
            ("pid", -1, SEJournalEventInvalidPid),
            ("pid", True, SEJournalEventInvalidPid),
            ("pid", False, SEJournalEventInvalidPid),
            ("pid", "12", SEJournalEventInvalidPid),
            ("pid", 1.5, SEJournalEventInvalidPid),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        value: Union[JsonValue, datetime],
        exception: Type[SEInvalidJournalEventException],
    ) -> None:
        with pytest.raises(exception):
            JournalEvent.model_validate(raw(**{key: value}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            JournalEvent.model_validate(raw(colour="red"))

    def test_the_waited_time_is_not_read_under_its_python_name(self) -> None:
        with pytest.raises(ValidationError):
            JournalEvent.model_validate(raw(waited_s=1.0))

    def test_round_trip(self) -> None:
        data: Dict[str, JsonValue] = {
            "time": TIME,
            "kind": "launch",
            "by": "person",
            "reason": "Relaunched.",
            "pid": 4242,
            "task": "K01",
            "waited-s": 3.5,
        }
        event = JournalEvent.model_validate(data)

        dumped = event.model_dump(mode="json", by_alias=True)

        assert dumped == data
        assert JournalEvent.model_validate(dumped) == event

    def test_an_event_without_a_task_or_a_waited_time_is_written_as_before(self) -> None:
        data: Dict[str, JsonValue] = {
            "time": TIME,
            "kind": "launch",
            "by": "person",
            "reason": "Relaunched.",
            "pid": 4242,
        }
        event = JournalEvent.model_validate(data)

        dumped = event.model_dump(mode="json", by_alias=True, exclude_none=True)

        assert event.task is None
        assert event.waited_s is None
        assert dumped == data
        assert list(dumped) == ["time", "kind", "by", "reason", "pid"]

    def test_the_model_is_frozen(self) -> None:
        event = JournalEvent.model_validate(raw())

        with pytest.raises(ValidationError):
            event.by = "person"
