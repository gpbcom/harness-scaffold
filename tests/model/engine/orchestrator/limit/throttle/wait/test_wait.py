from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.limit.throttle.wait.exception import (
    SEInvalidThrottleWaitException,
    SEThrottleWaitInvalidReason,
    SEThrottleWaitInvalidSince,
    SEThrottleWaitInvalidTask,
    SEThrottleWaitInvalidUntil,
)
from hscaffold.model.engine.orchestrator.limit.throttle.wait.wait import ThrottleWait

SINCE = datetime(2026, 5, 1, 12, 0, 5, tzinfo=UTC)
UNTIL = datetime(2026, 5, 1, 12, 5, 9, tzinfo=UTC)


def valid_data() -> Dict[str, JsonValue]:
    return {"task": "K02", "reason": "running-full", "since": SINCE.isoformat()}


def a_wait(**changes: JsonValue) -> ThrottleWait:
    data = valid_data()
    data.update(changes)
    return ThrottleWait.model_validate(data)


class TestThrottleWait:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("task", SEThrottleWaitInvalidTask),
            ("reason", SEThrottleWaitInvalidReason),
            ("since", SEThrottleWaitInvalidSince),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        assert a_wait().until is None
        data = valid_data()
        del data[field]
        with pytest.raises(exception):
            ThrottleWait.model_validate(data)

    def test_full_valid_construction(self) -> None:
        wait = ThrottleWait(task="K02", reason=ThrottleWaitReason.RATE_LIMITED, since=SINCE, until=UNTIL)
        assert wait.task == "K02"
        assert wait.reason is ThrottleWaitReason.RATE_LIMITED
        assert wait.since == SINCE
        assert wait.until == UNTIL

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("task", SEThrottleWaitInvalidTask),
            ("reason", SEThrottleWaitInvalidReason),
            ("since", SEThrottleWaitInvalidSince),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_wait(**{field: None})

    def test_none_for_until_stays_none(self) -> None:
        assert a_wait(until=None).until is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("task", "", SEThrottleWaitInvalidTask),
            ("task", "   ", SEThrottleWaitInvalidTask),
            ("task", 5, SEThrottleWaitInvalidTask),
            ("reason", "sleeping", SEThrottleWaitInvalidReason),
            ("reason", "running_full", SEThrottleWaitInvalidReason),
            ("reason", 5, SEThrottleWaitInvalidReason),
            ("since", "2026-05-01T12:00:00", SEThrottleWaitInvalidSince),
            ("since", datetime(2026, 5, 1, 12, 0, 0), SEThrottleWaitInvalidSince),
            ("since", "yesterday", SEThrottleWaitInvalidSince),
            ("since", 12, SEThrottleWaitInvalidSince),
            ("until", "2026-05-01T12:00:00", SEThrottleWaitInvalidUntil),
            ("until", datetime(2026, 5, 1, 12, 0, 0), SEThrottleWaitInvalidUntil),
            ("until", "tomorrow", SEThrottleWaitInvalidUntil),
            ("until", True, SEThrottleWaitInvalidUntil),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_wait(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_wait(colour="red")

    def test_round_trip(self) -> None:
        wait = a_wait(reason="rate-limited", until=UNTIL.isoformat())
        assert ThrottleWait.model_validate(wait.model_dump()) == wait
        assert ThrottleWait.model_validate_json(wait.model_dump_json()) == wait

    def test_the_task_is_stripped(self) -> None:
        assert a_wait(task=" K02 ").task == "K02"

    @pytest.mark.parametrize(
        ("reason", "until", "why"),
        [
            ("running-full", None, "the agents running are at their cap"),
            ("starts-spent", None, "the starts of the window are spent"),
            ("rate-limited", UNTIL.isoformat(), "rate limited until 12:05:09"),
        ],
    )
    def test_the_summary_names_the_task_the_time_and_why(self, reason: str, until: Optional[str], why: str) -> None:
        assert a_wait(reason=reason, until=until).summary == f"K02 waits since 12:00:05: {why}."

    @pytest.mark.parametrize(
        "exception",
        [
            SEThrottleWaitInvalidReason,
            SEThrottleWaitInvalidSince,
            SEThrottleWaitInvalidTask,
            SEThrottleWaitInvalidUntil,
        ],
    )
    def test_every_exception_is_an_invalid_wait_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidThrottleWaitException)
        assert issubclass(SEInvalidThrottleWaitException, SEInvalidModelException)
