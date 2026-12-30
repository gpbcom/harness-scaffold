from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from hscaffold.model.engine.orchestrator.run.progress.run.status.exception import (
    SEInvalidRunStatusException,
    SERunStatusInvalidReason,
    SERunStatusInvalidSilent,
    SERunStatusInvalidState,
    SERunStatusInvalidStopped,
    SERunStatusInvalidTicketId,
)
from hscaffold.model.engine.orchestrator.run.progress.run.status.status import RunStatus


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket_id": "T9.54", "state": "live"}


class TestRunStatus:
    def test_defaults(self) -> None:
        status = RunStatus.model_validate(valid_data())

        assert status.state is RunWatchState.LIVE
        assert status.stopped_s == 0.0
        assert status.silent_s is None
        assert status.reason is None

    def test_full_valid_construction(self) -> None:
        status = RunStatus.model_validate(
            {
                "ticket_id": " T9.54 ",
                "state": RunWatchState.STALLED,
                "stopped_s": 12.5,
                "silent_s": 600.5,
                "reason": " The run wrote nothing. ",
            }
        )

        assert status.ticket_id == "T9.54"
        assert status.state is RunWatchState.STALLED
        assert status.stopped_s == 12.5
        assert status.silent_s == 600.5
        assert status.reason == "The run wrote nothing."

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["stopped_s"] = None
        data["silent_s"] = None
        data["reason"] = None

        status = RunStatus.model_validate(data)

        assert status.stopped_s == 0.0
        assert status.silent_s is None
        assert status.reason is None

    @pytest.mark.parametrize("field", ["stopped_s", "silent_s"])
    @pytest.mark.parametrize("value", [0, 90])
    def test_a_whole_duration_is_returned_as_a_float(self, field: str, value: int) -> None:
        data = valid_data()
        data[field] = value

        duration_s = getattr(RunStatus.model_validate(data), field)

        assert isinstance(duration_s, float)
        assert duration_s == float(value)

    @pytest.mark.parametrize(
        ("state", "over"),
        [
            (RunWatchState.ENDED, True),
            (RunWatchState.FAILED, True),
            (RunWatchState.LIVE, False),
            (RunWatchState.MERGED, True),
            (RunWatchState.STALLED, False),
            (RunWatchState.STOPPED, True),
        ],
    )
    def test_a_run_is_over_once_ended_failed_merged_or_stopped(self, state: RunWatchState, over: bool) -> None:
        data = valid_data()
        data["state"] = state.value

        assert RunStatus.model_validate(data).is_over() is over

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket_id", "", SERunStatusInvalidTicketId),
            ("ticket_id", "   ", SERunStatusInvalidTicketId),
            ("ticket_id", 5, SERunStatusInvalidTicketId),
            ("ticket_id", None, SERunStatusInvalidTicketId),
            ("state", "paused", SERunStatusInvalidState),
            ("state", 1, SERunStatusInvalidState),
            ("state", None, SERunStatusInvalidState),
            ("stopped_s", True, SERunStatusInvalidStopped),
            ("stopped_s", -1, SERunStatusInvalidStopped),
            ("stopped_s", -0.5, SERunStatusInvalidStopped),
            ("stopped_s", "soon", SERunStatusInvalidStopped),
            ("silent_s", False, SERunStatusInvalidSilent),
            ("silent_s", -1, SERunStatusInvalidSilent),
            ("silent_s", -0.5, SERunStatusInvalidSilent),
            ("silent_s", "soon", SERunStatusInvalidSilent),
            ("reason", "", SERunStatusInvalidReason),
            ("reason", "  ", SERunStatusInvalidReason),
            ("reason", 5, SERunStatusInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            RunStatus.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERunStatusInvalidReason,
            SERunStatusInvalidSilent,
            SERunStatusInvalidState,
            SERunStatusInvalidStopped,
            SERunStatusInvalidTicketId,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRunStatusException)
        assert issubclass(SEInvalidRunStatusException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RunStatus.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        status = RunStatus.model_validate(valid_data())

        with pytest.raises(ValidationError):
            status.reason = "Something else."

    def test_round_trip(self) -> None:
        data = valid_data()
        data["state"] = "failed"
        data["stopped_s"] = 30.0
        data["silent_s"] = 45.0
        data["reason"] = "A task failed."
        status = RunStatus.model_validate(data)

        assert RunStatus.model_validate(status.model_dump(mode="json")) == status
