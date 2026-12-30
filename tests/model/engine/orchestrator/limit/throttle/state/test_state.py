from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.throttle.state.exception import (
    SEInvalidThrottleStateException,
    SEThrottleStateInvalidHoldMetBy,
    SEThrottleStateInvalidHoldUntil,
    SEThrottleStateInvalidMaxRunning,
    SEThrottleStateInvalidMaxStarts,
    SEThrottleStateInvalidRunning,
    SEThrottleStateInvalidStarts,
    SEThrottleStateInvalidWaits,
    SEThrottleStateInvalidWarnings,
    SEThrottleStateInvalidWindow,
)
from hscaffold.model.engine.orchestrator.limit.throttle.state.state import ThrottleState
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.limit.throttle.wait.wait import ThrottleWait

HELD_UNTIL = datetime(2026, 5, 1, 12, 5, 9, tzinfo=UTC)
EARLY = datetime(2026, 5, 1, 12, 0, 1, tzinfo=UTC)
LATE = datetime(2026, 5, 1, 12, 0, 30, tzinfo=UTC)
FIRST_LINE = "Agents running: 2 of 4. Starts in the last 60 s: 3 of 10."


def valid_data() -> Dict[str, JsonValue]:
    return {"running": 2, "max-running": 4, "starts": 3, "max-starts": 10, "window-s": 60}


def a_state(**changes: JsonValue) -> ThrottleState:
    data = valid_data()
    data.update(changes)
    return ThrottleState.model_validate(data)


class TestThrottleState:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("running", SEThrottleStateInvalidRunning),
            ("max-running", SEThrottleStateInvalidMaxRunning),
            ("starts", SEThrottleStateInvalidStarts),
            ("max-starts", SEThrottleStateInvalidMaxStarts),
            ("window-s", SEThrottleStateInvalidWindow),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        state = a_state()
        assert state.hold_until is None
        assert state.hold_met_by is None
        assert state.waits == []
        assert state.warnings == []
        data = valid_data()
        del data[field]
        with pytest.raises(exception):
            ThrottleState.model_validate(data)

    def test_full_valid_construction(self) -> None:
        wait = ThrottleWait(task="K02", reason=ThrottleWaitReason.RUNNING_FULL, since=EARLY)
        state = ThrottleState(
            running=4,
            max_running=4,
            starts=1,
            max_starts=10,
            window_s=60,
            hold_until=HELD_UNTIL,
            hold_met_by="K01",
            waits=[wait],
            warnings=["A slot file could not be read."],
        )
        assert (state.running, state.max_running, state.starts, state.max_starts, state.window_s) == (4, 4, 1, 10, 60)
        assert state.hold_until == HELD_UNTIL
        assert state.hold_met_by == "K01"
        assert state.waits == [wait]
        assert state.warnings == ["A slot file could not be read."]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("running", SEThrottleStateInvalidRunning),
            ("max-running", SEThrottleStateInvalidMaxRunning),
            ("starts", SEThrottleStateInvalidStarts),
            ("max-starts", SEThrottleStateInvalidMaxStarts),
            ("window-s", SEThrottleStateInvalidWindow),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_state(**{field: None})

    def test_none_for_the_optional_keys_becomes_their_default(self) -> None:
        state = a_state(**{"hold-until": None, "hold-met-by": None, "waits": None, "warnings": None})
        assert state.hold_until is None
        assert state.hold_met_by is None
        assert state.waits == []
        assert state.warnings == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("running", -1, SEThrottleStateInvalidRunning),
            ("running", True, SEThrottleStateInvalidRunning),
            ("running", "2", SEThrottleStateInvalidRunning),
            ("max-running", -1, SEThrottleStateInvalidMaxRunning),
            ("max-running", 1.5, SEThrottleStateInvalidMaxRunning),
            ("starts", -1, SEThrottleStateInvalidStarts),
            ("starts", False, SEThrottleStateInvalidStarts),
            ("max-starts", -1, SEThrottleStateInvalidMaxStarts),
            ("max-starts", "10", SEThrottleStateInvalidMaxStarts),
            ("window-s", 0, SEThrottleStateInvalidWindow),
            ("window-s", True, SEThrottleStateInvalidWindow),
            ("hold-until", "2026-05-01T12:00:00", SEThrottleStateInvalidHoldUntil),
            ("hold-until", datetime(2026, 5, 1, 12, 0, 0), SEThrottleStateInvalidHoldUntil),
            ("hold-until", 12, SEThrottleStateInvalidHoldUntil),
            ("hold-met-by", "   ", SEThrottleStateInvalidHoldMetBy),
            ("hold-met-by", 5, SEThrottleStateInvalidHoldMetBy),
            ("waits", "K02", SEThrottleStateInvalidWaits),
            ("waits", [5], SEThrottleStateInvalidWaits),
            ("warnings", "A warning.", SEThrottleStateInvalidWarnings),
            ("warnings", [5], SEThrottleStateInvalidWarnings),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_state(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_state(colour="red")

    def test_round_trip(self) -> None:
        changes: Dict[str, JsonValue] = {
            "hold-until": HELD_UNTIL.isoformat(),
            "hold-met-by": "K01",
            "waits": [{"task": "K02", "reason": "starts-spent", "since": EARLY.isoformat()}],
            "warnings": ["A slot file could not be read."],
        }
        state = a_state(**changes)
        assert ThrottleState.model_validate(state.model_dump()) == state
        assert ThrottleState.model_validate_json(state.model_dump_json()) == state

    def test_the_keys_are_kebab_case_in_the_json(self) -> None:
        dumped = a_state().model_dump_json()
        for key in ("max-running", "max-starts", "window-s", "hold-until", "hold-met-by"):
            assert f'"{key}"' in dumped

    def test_the_lines_open_with_the_running_and_the_starts_figures(self) -> None:
        assert a_state().lines() == [FIRST_LINE]

    def test_a_cap_of_zero_reads_as_no_cap(self) -> None:
        state = a_state(**{"max-running": 0, "max-starts": 0})
        assert state.lines() == ["Agents running: 2 of no cap. Starts in the last 60 s: 3 of no cap."]

    @pytest.mark.parametrize(("met_by", "who"), [("K01", "K01"), (None, "an agent")])
    def test_a_hold_line_says_who_met_the_rate_limit(self, met_by: str, who: str) -> None:
        state = a_state(**{"hold-until": HELD_UNTIL.isoformat(), "hold-met-by": met_by})
        assert state.lines() == [FIRST_LINE, f"Held until 12:05:09 UTC after a rate limit met by {who}."]

    def test_the_lines_hold_the_hold_then_the_waits_by_since_then_the_warnings(self) -> None:
        later = ThrottleWait(task="K03", reason=ThrottleWaitReason.STARTS_SPENT, since=LATE)
        earlier = ThrottleWait(task="K02", reason=ThrottleWaitReason.RUNNING_FULL, since=EARLY)
        state = ThrottleState(
            running=2,
            max_running=4,
            starts=3,
            max_starts=10,
            window_s=60,
            hold_until=HELD_UNTIL,
            hold_met_by="K01",
            waits=[later, earlier],
            warnings=["The first warning.", "The second warning."],
        )
        assert state.lines() == [
            FIRST_LINE,
            "Held until 12:05:09 UTC after a rate limit met by K01.",
            earlier.summary,
            later.summary,
            "The first warning.",
            "The second warning.",
        ]

    @pytest.mark.parametrize(
        "exception",
        [
            SEThrottleStateInvalidHoldMetBy,
            SEThrottleStateInvalidHoldUntil,
            SEThrottleStateInvalidMaxRunning,
            SEThrottleStateInvalidMaxStarts,
            SEThrottleStateInvalidRunning,
            SEThrottleStateInvalidStarts,
            SEThrottleStateInvalidWaits,
            SEThrottleStateInvalidWarnings,
            SEThrottleStateInvalidWindow,
        ],
    )
    def test_every_exception_is_an_invalid_state_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidThrottleStateException)
        assert issubclass(SEInvalidThrottleStateException, SEInvalidModelException)
