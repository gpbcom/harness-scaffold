from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import pytest

from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.timing.exception import SETicketTimingUnreadable
from hscaffold.module.ticket.timing.timing import TicketTimings


class TestTicketTimings:
    @staticmethod
    def a_call(
        call_id: str = "c1",
        task: str = "K01",
        agent: str = "worker",
        start_second: int = 0,
        length_s: int = 5,
        tokens: Optional[Dict[str, int]] = None,
    ) -> AgentCall:
        return AgentCall.model_validate(
            {
                "call-id": call_id,
                "task": task,
                "agent": agent,
                "started": datetime(2026, 1, 1, 10, 0, start_second, tzinfo=UTC),
                "ended": datetime(2026, 1, 1, 10, 0, start_second + length_s, tzinfo=UTC),
                "tokens": {"opus": 100} if tokens is None else tokens,
            }
        )

    @staticmethod
    def an_unknown_call(call_id: str = "c9", agent: str = "worker", start_second: int = 20) -> AgentCall:
        return AgentCall.model_validate(
            {
                "call-id": call_id,
                "task": "K09",
                "agent": agent,
                "started": datetime(2026, 1, 1, 10, 0, start_second, tzinfo=UTC),
                "ended": datetime(2026, 1, 1, 10, 0, start_second + 3, tzinfo=UTC),
                "tokens": None,
            }
        )

    @staticmethod
    def agent_tokens(calls: Sequence[AgentCall]) -> List[Tuple[str, Optional[Dict[str, int]]]]:
        totals = TicketTimings(Path(".")).totals(calls)
        return [(total.agent, total.model_dump()["tokens"]) for total in totals]

    def test_an_absent_file_has_no_call(self, tmp_path: Path) -> None:
        assert TicketTimings(tmp_path).calls() == []

    def test_a_file_without_the_section_has_no_call(self, tmp_path: Path) -> None:
        TicketProgressFile(tmp_path).create()
        assert TicketTimings(tmp_path).calls() == []

    def test_recorded_calls_are_read_back_with_their_values(self, tmp_path: Path) -> None:
        timings = TicketTimings(tmp_path)
        first = self.a_call("c1", "K01", "worker", 0, 5, {"opus": 100, "haiku": 7})
        second = self.a_call("c2", "K02", "reviewer", 10, 4, {"sonnet": 50})
        assert timings.record(first) is True
        assert timings.record(second) is True
        read = [call.model_dump() for call in timings.calls()]
        assert read == [first.model_dump(), second.model_dump()]

    def test_the_times_are_kept_in_utc_whole_seconds(self, tmp_path: Path) -> None:
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call())
        read = timings.calls()[0]
        assert read.started == datetime(2026, 1, 1, 10, 0, 0, tzinfo=UTC)
        assert read.ended == datetime(2026, 1, 1, 10, 0, 5, tzinfo=UTC)
        assert read.duration_s == 5

    def test_the_same_call_recorded_twice_returns_false_and_changes_nothing(self, tmp_path: Path) -> None:
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call())
        before = (tmp_path / "PROGRESS.md").read_bytes()
        assert timings.record(self.a_call()) is False
        assert (tmp_path / "PROGRESS.md").read_bytes() == before
        assert len(timings.calls()) == 1
        assert self.agent_tokens(timings.calls()) == [("worker", {"opus": 100})]

    def test_a_call_without_tokens_shows_not_known_and_its_agent_total_is_none(self, tmp_path: Path) -> None:
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call("c1", agent="worker", tokens={"opus": 100}))
        timings.record(self.an_unknown_call("c2", agent="worker"))
        text = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert "| c2 | K09 | worker | 2026-01-01T10:00:20Z | 2026-01-01T10:00:23Z | 3 | not known |" in text
        assert "| worker | 2 | 8 | not known |" in text
        assert self.agent_tokens(timings.calls()) == [("worker", None)]
        assert timings.calls()[1].tokens is None

    def test_an_agent_with_known_tokens_keeps_its_total_beside_an_unknown_one(self) -> None:
        calls = [self.a_call("c1", agent="worker"), self.an_unknown_call("c2", agent="reviewer")]
        assert self.agent_tokens(calls) == [("reviewer", None), ("worker", {"opus": 100})]

    def test_totals_sum_the_tokens_of_each_model_of_an_agent(self) -> None:
        calls = [
            self.a_call("c1", agent="worker", tokens={"opus": 100, "haiku": 1}),
            self.a_call("c2", agent="worker", tokens={"opus": 20}),
            self.a_call("c3", agent="planner", tokens={}),
        ]
        assert self.agent_tokens(calls) == [("planner", {}), ("worker", {"haiku": 1, "opus": 120})]

    def test_totals_list_the_agents_in_sorted_order(self) -> None:
        calls = [
            self.a_call("c1", agent="worker"),
            self.a_call("c2", agent="planner"),
            self.a_call("c3", agent="reviewer"),
        ]
        assert [total.agent for total in TicketTimings(Path(".")).totals(calls)] == ["planner", "reviewer", "worker"]

    def test_totals_count_the_calls_and_sum_whole_seconds_by_agent(self) -> None:
        calls = [
            self.a_call("c1", agent="worker", length_s=5),
            self.a_call("c2", agent="worker", length_s=7),
            self.a_call("c3", agent="planner", length_s=2),
        ]
        totals = TicketTimings(Path(".")).totals(calls)
        assert [(total.agent, total.calls, total.duration_s) for total in totals] == [
            ("planner", 1, 2),
            ("worker", 2, 12),
        ]

    def test_totals_drop_the_fraction_of_a_second_of_each_call_before_summing(self) -> None:
        ended = datetime(2026, 1, 1, 10, 0, 1, 500000, tzinfo=UTC)
        calls = [self.a_call(call_id).model_copy(update={"ended": ended}) for call_id in ("c1", "c2")]
        assert [total.duration_s for total in TicketTimings(Path(".")).totals(calls)] == [2]

    def test_the_section_has_exactly_the_pinned_format(self) -> None:
        calls = [
            self.a_call("c2", "K02", "reviewer", 10, 4, {"sonnet": 50, "haiku": 3}),
            self.a_call("c1", "K01", "worker", 0, 5, {"opus": 100}),
            self.a_call("c3", "K03", "worker", 20, 2, {}),
        ]
        expected = "\n".join(
            [
                "## Timings",
                "",
                "| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |",
                "| --- | --- | --- | --- | --- | --- | --- |",
                "| c1 | K01 | worker | 2026-01-01T10:00:00Z | 2026-01-01T10:00:05Z | 5 | opus: 100 |",
                "| c2 | K02 | reviewer | 2026-01-01T10:00:10Z | 2026-01-01T10:00:14Z | 4 | haiku: 3, sonnet: 50 |",
                "| c3 | K03 | worker | 2026-01-01T10:00:20Z | 2026-01-01T10:00:22Z | 2 | 0 |",
                "",
                "| Agent | Calls | Duration (s) | Tokens |",
                "| --- | --- | --- | --- |",
                "| reviewer | 1 | 4 | haiku: 3, sonnet: 50 |",
                "| worker | 2 | 7 | opus: 100 |",
                "",
            ]
        )
        assert TicketTimings(Path(".")).section(calls) == expected

    def test_a_new_file_is_created_with_its_header_and_the_section(self, tmp_path: Path) -> None:
        TicketTimings(tmp_path).record(self.a_call())
        text = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert text.startswith("# ")
        assert "Progress of " in text.splitlines()[0]
        assert "\n\n## Timings\n" in text
        assert text.endswith("\n")

    def test_another_timings_on_the_same_folder_keeps_the_earlier_rows(self, tmp_path: Path) -> None:
        first = self.a_call("c1", start_second=0)
        second = self.a_call("c2", start_second=10, tokens={"sonnet": 4})
        TicketTimings(tmp_path).record(first)
        resumed = TicketTimings(tmp_path)
        assert resumed.record(second) is True
        assert resumed.record(first) is False
        assert TicketTimings(tmp_path).calls() == [first, second]

    def test_the_other_text_of_an_existing_file_is_kept(self, tmp_path: Path) -> None:
        progress = TicketProgressFile(tmp_path)
        progress.add_assumptions(["The first assumption."])
        progress.add_event("Started.", datetime(2026, 1, 1, 9, 0, 0, tzinfo=UTC))
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call("c1"))
        timings.record(self.a_call("c2", start_second=10))
        assert progress.assumptions() == ["The first assumption."]
        assert progress.events() == ["Started."]
        text = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert text.count("## Timings") == 1
        assert len(timings.calls()) == 2

    def test_the_section_is_replaced_in_place_before_a_later_section(self, tmp_path: Path) -> None:
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call("c1"))
        progress = TicketProgressFile(tmp_path)
        progress.add_event("Later.", datetime(2026, 1, 1, 9, 0, 0, tzinfo=UTC))
        timings.record(self.a_call("c2", start_second=10))
        text = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert text.index("## Timings") < text.index("Events")
        assert "| c2 |" in text
        assert progress.events() == ["Later."]

    def test_a_section_heading_written_with_an_icon_is_found(self, tmp_path: Path) -> None:
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call("c1"))
        path = tmp_path / "PROGRESS.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("## Timings", "## \u23f1\ufe0f Timings"), encoding="utf-8"
        )
        assert [call.call_id for call in timings.calls()] == ["c1"]
        assert timings.record(self.a_call("c2", start_second=10)) is True
        text = path.read_text(encoding="utf-8")
        assert text.count("Timings") == 1
        assert [call.call_id for call in timings.calls()] == ["c1", "c2"]

    @pytest.mark.parametrize(
        "row",
        [
            "| broken |",
            "| c1 | K01 | worker | not a time | 2026-01-01T10:00:05Z | 5 | opus: 100 |",
            "| c1 | K01 | worker | 2026-01-01T10:00:00Z | 2026-01-01T10:00:05Z | 5 | opus = many |",
        ],
    )
    def test_a_malformed_row_is_unreadable(self, tmp_path: Path, row: str) -> None:
        text = "\n".join(
            [
                "# Progress of T0.01",
                "",
                "## Timings",
                "",
                TicketTimings.CALLS_HEADER,
                "| --- | --- | --- | --- | --- | --- | --- |",
                row,
                "",
            ]
        )
        (tmp_path / "PROGRESS.md").write_text(text, encoding="utf-8")
        with pytest.raises(SETicketTimingUnreadable):
            TicketTimings(tmp_path).calls()

    def test_the_class_pins_its_constants(self) -> None:
        assert TicketTimings.FILE_NAME == "PROGRESS.md"
        assert TicketTimings.HEADING == "## Timings"
        assert TicketTimings.NOT_KNOWN == "not known"
        assert TicketTimings.MOMENT_FORMAT == "%Y-%m-%dT%H:%M:%SZ"
        assert TicketTimings.TOTALS_HEADER == "| Agent | Calls | Duration (s) | Tokens |"
