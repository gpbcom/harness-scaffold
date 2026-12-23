from __future__ import annotations

# Standard library imports
from datetime import date, datetime
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome
from hscaffold.model.module.qa.bug.replay.exception import (
    SEBugReplayFailedThenMismatch,
    SEBugReplayInvalidBuild,
    SEBugReplayInvalidDate,
    SEBugReplayInvalidDegraded,
    SEBugReplayInvalidEvidence,
    SEBugReplayInvalidFailedThen,
    SEBugReplayInvalidOutcome,
    SEInvalidBugReplayException,
)
from hscaffold.model.module.qa.bug.replay.replay import BugReplay


class TestBugReplay:
    @staticmethod
    def _data(**changes: Union[JsonValue, date]) -> Dict[str, Union[JsonValue, date]]:
        data: Dict[str, Union[JsonValue, date]] = {
            "date": "2026-12-23",
            "build": "build-9",
            "outcome": "reproduced",
            "failed-then": 2,
        }
        data.update(changes)
        return data

    def test_defaults(self) -> None:
        replay = BugReplay.model_validate({"date": "2026-12-23", "build": "build-9", "outcome": "not-reproduced"})

        assert replay.degraded is False
        assert replay.failed_then is None
        assert replay.evidence == []

    def test_full_valid_construction(self) -> None:
        replay = BugReplay(
            date=date(2026, 12, 23),
            build="build-9",
            outcome=ReplayOutcome.REPRODUCED,
            degraded=True,
            failed_then=3,
            evidence=["evidence/replay/trace.json", "evidence/replay/screen.png"],
        )

        assert replay.date == date(2026, 12, 23)
        assert replay.build == "build-9"
        assert replay.outcome is ReplayOutcome.REPRODUCED
        assert replay.degraded is True
        assert replay.failed_then == 3
        assert replay.evidence == ["evidence/replay/trace.json", "evidence/replay/screen.png"]

    def test_a_date_and_an_outcome_are_read_from_their_text(self) -> None:
        replay = BugReplay.model_validate(self._data())

        assert replay.date == date(2026, 12, 23)
        assert replay.outcome is ReplayOutcome.REPRODUCED
        assert replay.failed_then == 2

    def test_a_count_of_zero_is_accepted(self) -> None:
        assert BugReplay.model_validate(self._data(**{"failed-then": 0})).failed_then == 0

    @pytest.mark.parametrize(
        ("field", "outcome", "default"),
        [
            ("degraded", "reproduced", False),
            ("failed-then", "not-reproduced", None),
            ("evidence", "reproduced", []),
        ],
    )
    def test_none_becomes_the_default(self, field: str, outcome: str, default: JsonValue) -> None:
        data = self._data(outcome=outcome, **({"failed-then": None} if outcome == "not-reproduced" else {}))
        data[field] = None

        replay = BugReplay.model_validate(data)

        assert getattr(replay, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("date", "", SEBugReplayInvalidDate),
            ("date", "23/12/2026", SEBugReplayInvalidDate),
            ("date", "2026-13-40", SEBugReplayInvalidDate),
            ("date", "2026-12-23T10:00:00", SEBugReplayInvalidDate),
            ("date", datetime(2026, 12, 23, 10, 0), SEBugReplayInvalidDate),
            ("date", 20261223, SEBugReplayInvalidDate),
            ("date", None, SEBugReplayInvalidDate),
            ("build", "", SEBugReplayInvalidBuild),
            ("build", "two words", SEBugReplayInvalidBuild),
            ("build", 9, SEBugReplayInvalidBuild),
            ("build", None, SEBugReplayInvalidBuild),
            ("outcome", "passed", SEBugReplayInvalidOutcome),
            ("outcome", 1, SEBugReplayInvalidOutcome),
            ("outcome", None, SEBugReplayInvalidOutcome),
            ("degraded", "yes", SEBugReplayInvalidDegraded),
            ("degraded", 1, SEBugReplayInvalidDegraded),
            ("degraded", 0, SEBugReplayInvalidDegraded),
            ("failed-then", -1, SEBugReplayInvalidFailedThen),
            ("failed-then", True, SEBugReplayInvalidFailedThen),
            ("failed-then", False, SEBugReplayInvalidFailedThen),
            ("failed-then", "2", SEBugReplayInvalidFailedThen),
            ("failed-then", 1.5, SEBugReplayInvalidFailedThen),
            ("evidence", "evidence/trace.json", SEBugReplayInvalidEvidence),
            ("evidence", [""], SEBugReplayInvalidEvidence),
            ("evidence", [3], SEBugReplayInvalidEvidence),
            ("evidence", ["/evidence/trace.json"], SEBugReplayInvalidEvidence),
            ("evidence", ["../evidence/trace.json"], SEBugReplayInvalidEvidence),
            ("evidence", ["evidence\\trace.json"], SEBugReplayInvalidEvidence),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, bad: Union[JsonValue, date], exception: Type[SEInvalidModelException]
    ) -> None:
        data = self._data()
        data[field] = bad

        with pytest.raises(exception):
            BugReplay.model_validate(data)

    @pytest.mark.parametrize(
        ("outcome", "failed_then"),
        [("reproduced", None), ("not-reproduced", 0), ("not-reproduced", 2)],
    )
    def test_a_failed_then_that_does_not_match_the_outcome_is_refused(
        self, outcome: str, failed_then: JsonValue
    ) -> None:
        with pytest.raises(SEBugReplayFailedThenMismatch):
            BugReplay.model_validate(self._data(outcome=outcome, **{"failed-then": failed_then}))

    @pytest.mark.parametrize("key", ["date", "build", "outcome"])
    def test_a_missing_required_key_is_located_at_its_key(self, key: str) -> None:
        data = self._data()
        del data[key]

        with pytest.raises(ValidationError) as caught:
            BugReplay.model_validate(data)

        assert caught.value.errors()[0]["loc"] == (key,)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BugReplay.model_validate(self._data(colour="red"))

    def test_the_model_is_frozen(self) -> None:
        replay = BugReplay.model_validate(self._data())

        with pytest.raises(ValidationError):
            replay.build = "build-10"

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        bases: List[type] = [
            SEBugReplayFailedThenMismatch,
            SEBugReplayInvalidBuild,
            SEBugReplayInvalidDate,
            SEBugReplayInvalidDegraded,
            SEBugReplayInvalidEvidence,
            SEBugReplayInvalidFailedThen,
            SEBugReplayInvalidOutcome,
        ]

        for exception in bases:
            assert issubclass(exception, SEInvalidBugReplayException)
        assert issubclass(SEInvalidBugReplayException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        replay = BugReplay.model_validate(self._data(degraded=True, evidence=["evidence/trace.json"]))

        dumped = replay.model_dump(mode="json", by_alias=True)

        assert dumped == {
            "date": "2026-12-23",
            "build": "build-9",
            "outcome": "reproduced",
            "degraded": True,
            "failed-then": 2,
            "evidence": ["evidence/trace.json"],
        }
        assert BugReplay.model_validate(dumped) == replay
        assert BugReplay.model_validate_json(replay.model_dump_json(by_alias=True)) == replay
