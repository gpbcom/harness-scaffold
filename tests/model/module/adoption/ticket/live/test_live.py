from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.ticket.enums import CarrySource
from hscaffold.model.module.adoption.ticket.live.exception import (
    SEInvalidLiveRunException,
    SELiveRunInvalidChanged,
    SELiveRunInvalidRun,
    SELiveRunInvalidSource,
    SELiveRunInvalidTicket,
)
from hscaffold.model.module.adoption.ticket.live.live import LiveRun


def a_data(**changes: Union[JsonValue, datetime]) -> Dict[str, Union[JsonValue, datetime]]:
    data: Dict[str, Union[JsonValue, datetime]] = {
        "ticket": "T1.01",
        "source": "bootstrap",
        "run": ".git/hscaffold/run-1",
        "changed": "2026-12-03T10:15:02Z",
    }
    data.update(changes)
    return data


def a_run(**changes: Union[JsonValue, datetime]) -> LiveRun:
    return LiveRun.model_validate(a_data(**changes))


class TestLiveRun:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as caught:
            LiveRun.model_validate({})
        assert {error["loc"][0] for error in caught.value.errors()} == {"ticket", "source", "run", "changed"}

    def test_full_valid_construction(self) -> None:
        run = LiveRun(
            ticket=" T12.34 ",
            source=CarrySource.ERP,
            run="  .git/erp/run-2  ",
            changed=datetime(2026, 12, 3, 10, 15, 2, tzinfo=UTC),
        )
        assert run.ticket == "T12.34"
        assert run.source is CarrySource.ERP
        assert run.run == ".git/erp/run-2"
        assert run.changed == datetime(2026, 12, 3, 10, 15, 2, tzinfo=UTC)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("ticket", SELiveRunInvalidTicket),
            ("source", SELiveRunInvalidSource),
            ("run", SELiveRunInvalidRun),
            ("changed", SELiveRunInvalidChanged),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_run(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("ticket", "", SELiveRunInvalidTicket),
            ("ticket", "T1.1", SELiveRunInvalidTicket),
            ("ticket", "t1.01", SELiveRunInvalidTicket),
            ("ticket", 3, SELiveRunInvalidTicket),
            ("source", "", SELiveRunInvalidSource),
            ("source", "other", SELiveRunInvalidSource),
            ("source", True, SELiveRunInvalidSource),
            ("run", "", SELiveRunInvalidRun),
            ("run", "   ", SELiveRunInvalidRun),
            ("run", 3, SELiveRunInvalidRun),
            ("changed", "", SELiveRunInvalidChanged),
            ("changed", "yesterday", SELiveRunInvalidChanged),
            ("changed", True, SELiveRunInvalidChanged),
            ("changed", "2026-12-03T10:15:02", SELiveRunInvalidChanged),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as caught:
            a_run(**{field: bad})
        assert isinstance(caught.value, SEInvalidLiveRunException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_run(colour="red")

    def test_round_trip(self) -> None:
        run = a_run()
        assert LiveRun.model_validate(run.model_dump(mode="json")) == run

    def test_a_naive_datetime_is_refused(self) -> None:
        with pytest.raises(SELiveRunInvalidChanged):
            a_run(changed=datetime(2026, 12, 3, 10, 15, 2))

    def test_an_aware_time_is_converted_to_utc(self) -> None:
        run = a_run(changed=datetime(2026, 12, 3, 12, 15, 2, tzinfo=timezone(timedelta(hours=2))))
        assert run.changed.utcoffset() == timedelta(0)
        assert run.changed.hour == 10

    def test_the_model_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidLiveRunException, SEInvalidModelException)
