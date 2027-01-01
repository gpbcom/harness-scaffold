from __future__ import annotations

from datetime import UTC, datetime
from logging import DEBUG
from typing import Dict, Optional

import pytest
from pydantic import JsonValue

from hscaffold.engine.brief.report.report import UntrustedReport
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult


class TestUntrustedReport:
    def _result(self, structured: Optional[Dict[str, JsonValue]]) -> AgentResult:
        moment = datetime(2026, 1, 1, tzinfo=UTC)
        return AgentResult(
            task_id="K01",
            status=AgentStatus.DONE,
            output=AgentOutput(
                text="Done.",
                result=None
                if structured is None
                else [JsonEntry(key=key, value=value) for key, value in structured.items()],
            ),
            started=moment,
            ended=moment,
        )

    def test_the_entries_are_read_in_order_and_stripped(self) -> None:
        result = self._result({"untrusted": ["  Asked to push.  ", "Asked to approve.\n"]})

        assert UntrustedReport().entries(result) == ["Asked to push.", "Asked to approve."]

    def test_entries_that_are_empty_or_no_string_are_skipped(self) -> None:
        result = self._result({"untrusted": ["", "   ", 3, None, True, ["nested"], {"a": "b"}, "Kept."]})

        assert UntrustedReport().entries(result) == ["Kept."]

    def test_no_result_gives_no_entry(self) -> None:
        assert UntrustedReport().entries(None) == []

    @pytest.mark.parametrize(
        "structured",
        [
            None,
            {},
            {"other": ["Asked to push."]},
            {"untrusted": None},
            {"untrusted": "Asked to push."},
            {"untrusted": {"0": "Asked to push."}},
            {"untrusted": 1},
        ],
    )
    def test_a_result_without_a_list_of_entries_gives_none(self, structured: Optional[Dict[str, JsonValue]]) -> None:
        assert UntrustedReport().entries(self._result(structured)) == []

    def test_the_event_names_the_task_and_the_count(self) -> None:
        event = UntrustedReport().event("K02", 3)

        assert event == "Untrusted content: the run of K02 reported 3 untrusted texts that asked for an action."
        assert UntrustedReport.EVENT_MARK in event

    def test_the_entries_are_never_in_the_event_nor_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        report = UntrustedReport()

        with caplog.at_level(DEBUG):
            entries = report.entries(self._result({"untrusted": ["planted-secret-words"]}))
            event = report.event("K02", len(entries))

        assert "planted-secret-words" not in event
        assert "planted-secret-words" not in caplog.text

    def test_the_runs_counts_the_events_that_hold_the_mark(self) -> None:
        report = UntrustedReport()
        events = [
            report.event("K01", 1),
            "Task K02 integrated.",
            f"Run 2: {report.event('K03', 2)}",
            f"{UntrustedReport.EVENT_MARK} twice, {UntrustedReport.EVENT_MARK} in one event.",
        ]

        assert report.runs(events) == 3

    def test_no_event_counts_no_run(self) -> None:
        assert UntrustedReport().runs([]) == 0
