from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.exception import SEBugReportInvalidReplays, SEInvalidBugReportException
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome
from hscaffold.model.module.qa.bug.replay.exception import SEBugReplayInvalidDate
from hscaffold.model.module.qa.bug.replay.replay import BugReplay
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.contract.contract import FleetContract


class TestBugReportReplays:
    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        data = dict(FleetContract(ContractName.BUG_REPORT).example())
        data.pop("replays", None)
        return data

    @staticmethod
    def _replays() -> List[JsonValue]:
        return [
            {"date": "2026-12-22", "build": "build-8", "outcome": "reproduced", "failed-then": 1},
            {
                "date": "2026-12-23",
                "build": "build-9",
                "outcome": "not-reproduced",
                "degraded": True,
                "evidence": ["evidence/replay/trace.json"],
            },
        ]

    def test_a_report_without_replays_has_an_empty_list(self) -> None:
        assert BugReport.model_validate(self._data()).replays == []

    def test_none_becomes_an_empty_list(self) -> None:
        assert BugReport.model_validate({**self._data(), "replays": None}).replays == []

    def test_mappings_come_back_as_replays_in_their_order(self) -> None:
        report = BugReport.model_validate({**self._data(), "replays": self._replays()})

        assert all(isinstance(replay, BugReplay) for replay in report.replays)
        assert [replay.date for replay in report.replays] == [date(2026, 12, 22), date(2026, 12, 23)]
        assert [replay.outcome for replay in report.replays] == [
            ReplayOutcome.REPRODUCED,
            ReplayOutcome.NOT_REPRODUCED,
        ]

    def test_replay_instances_are_kept(self) -> None:
        replay = BugReplay(date=date(2026, 12, 23), build="build-9", outcome=ReplayOutcome.NOT_REPRODUCED)
        assert BugReport.model_validate({**self._data(), "replays": [replay]}).replays == [replay]

    @pytest.mark.parametrize(
        "bad",
        [
            "2026-12-23",
            3,
            True,
            {"date": "2026-12-23", "build": "build-9", "outcome": "not-reproduced"},
            [3],
            [None],
            [{}],
            [{"date": "2026-12-23", "build": "build-9", "outcome": "reproduced"}],
            [{"date": "2026-12-23", "build": "build-9", "outcome": "not-reproduced", "colour": "red"}],
            [
                {"date": "2026-12-23", "build": "build-9", "outcome": "not-reproduced"},
                {"date": "2026-12-23", "build": "two words", "outcome": "not-reproduced"},
            ],
        ],
    )
    def test_a_bad_list_or_one_invalid_item_is_refused(self, bad: JsonValue) -> None:
        with pytest.raises(SEBugReportInvalidReplays):
            BugReport.model_validate({**self._data(), "replays": bad})

    def test_the_cause_of_an_invalid_item_is_kept(self) -> None:
        bad: List[JsonValue] = [{"date": "yesterday", "build": "build-9", "outcome": "not-reproduced"}]

        with pytest.raises(SEBugReportInvalidReplays) as caught:
            BugReport.model_validate({**self._data(), "replays": bad})

        assert isinstance(caught.value.__cause__, SEBugReplayInvalidDate)
        assert issubclass(SEBugReportInvalidReplays, SEInvalidBugReportException)

    def test_a_report_with_replays_round_trips(self) -> None:
        report = BugReport.model_validate({**self._data(), "replays": self._replays()})

        dumped = report.model_dump(mode="json", by_alias=True)

        assert dumped["replays"] == [
            {
                "date": "2026-12-22",
                "build": "build-8",
                "outcome": "reproduced",
                "degraded": False,
                "failed-then": 1,
                "evidence": [],
            },
            {
                "date": "2026-12-23",
                "build": "build-9",
                "outcome": "not-reproduced",
                "degraded": True,
                "failed-then": None,
                "evidence": ["evidence/replay/trace.json"],
            },
        ]
        assert BugReport.model_validate(dumped) == report

    def test_every_other_field_stays_the_same(self) -> None:
        without = BugReport.model_validate(self._data())
        with_replays = BugReport.model_validate({**self._data(), "replays": self._replays()})

        assert with_replays.model_dump(exclude={"replays"}) == without.model_dump(exclude={"replays"})
