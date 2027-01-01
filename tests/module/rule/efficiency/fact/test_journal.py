from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.run.journal.call.exception import SECallJournalUnreadable
from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from tests.module.rule.efficiency.fact.helpers import (
    a_call,
    a_done,
    a_journal,
    a_record,
    a_roadmap,
    with_timings,
)


class TestPhaseFactsReaderJournal:
    TICKETS = ["T5.01", "T5.02", "T4.01"]

    def _reader(self, tmp_path: Path, records: List[CallRecord]) -> PhaseFactsReader:
        root = tmp_path / "project"
        done = a_done(root, [])
        a_roadmap(root, self.TICKETS)
        journal = a_journal(root, tmp_path / "home", records)
        return PhaseFactsReader(root, done=done, journal=journal)

    def test_the_records_of_a_ticket_keep_the_journal_order_and_one_line_per_call(self, tmp_path: Path) -> None:
        first = a_record(2, seconds=10)
        second = a_record(1, seconds=20)
        records = [
            first,
            a_record(3, ticket="T5.02"),
            a_record(4, ticket=None),
            second,
            a_record(2, seconds=99),
        ]

        found = self._reader(tmp_path, []).journal_calls("T5.01", records)

        assert found == [first, second]

    def test_a_journal_line_adds_a_call_its_whole_seconds_and_its_tokens(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [a_record(1, "reviewer", seconds=30.9, tokens={"opus": 7})])
        with_timings(tmp_path / "project", "T5.01", [a_call("c1", "implementer", 60, {"opus": 10})])

        facts = reader.ticket("T5.01", False)

        assert facts.calls == 2
        assert facts.agent_time_s == 90
        assert facts.model_dump()["tokens"] == {"implementer": {"opus": 10}, "reviewer": {"opus": 7}}

    def test_the_tokens_of_a_kind_add_up_with_those_of_progress(self, tmp_path: Path) -> None:
        records = [
            a_record(1, "implementer", tokens={"opus": 5, "haiku": 2}),
            a_record(2, "implementer", tokens={"opus": 1}),
        ]
        reader = self._reader(tmp_path, records)
        with_timings(tmp_path / "project", "T5.01", [a_call("c1", "implementer", 60, {"opus": 10})])

        assert reader.ticket("T5.01", False).model_dump()["tokens"] == {"implementer": {"haiku": 2, "opus": 16}}

    def test_each_journal_call_is_rounded_down_to_whole_seconds(self, tmp_path: Path) -> None:
        records = [a_record(1, seconds=1.6, tokens={"opus": 1}), a_record(2, seconds=1.6, tokens={"opus": 1})]

        assert self._reader(tmp_path, records).ticket("T5.01", False).agent_time_s == 2

    def test_the_same_call_written_twice_counts_once(self, tmp_path: Path) -> None:
        record = a_record(1, seconds=30, tokens={"opus": 7}, cost=0.25)

        facts = self._reader(tmp_path, [record, record]).ticket("T5.01", False)

        assert (facts.calls, facts.agent_time_s, facts.cost) == (1, 30, 0.25)
        assert facts.model_dump()["tokens"] == {"reviewer": {"opus": 7}}

    @pytest.mark.parametrize("ticket", ["T5.02", None])
    def test_a_line_naming_another_ticket_or_none_is_not_counted(self, tmp_path: Path, ticket: Optional[str]) -> None:
        reader = self._reader(tmp_path, [a_record(1, ticket=ticket, tokens={"opus": 7}, cost=0.5)])

        facts = reader.ticket("T5.01", False)

        assert (facts.calls, facts.agent_time_s, facts.tokens, facts.cost) == (0, None, None, None)

    def test_a_ticket_with_journal_calls_only_has_known_figures(self, tmp_path: Path) -> None:
        records = [
            a_record(1, "planner", seconds=10, tokens={"opus": 3}, cost=0.25),
            a_record(2, "reviewer", seconds=20, tokens={"opus": 4}, cost=0.5, offset_s=100),
        ]

        facts = self._reader(tmp_path, records).ticket("T5.01", False)

        assert (facts.calls, facts.agent_time_s, facts.cost) == (2, 30, 0.75)
        assert facts.model_dump()["tokens"] == {"planner": {"opus": 3}, "reviewer": {"opus": 4}}

    def test_the_cost_is_the_sum_of_the_costs_of_the_ticket_only(self, tmp_path: Path) -> None:
        records = [a_record(1, cost=0.25), a_record(2, cost=0.5), a_record(3, ticket="T5.02", cost=4.0)]

        assert self._reader(tmp_path, records).ticket("T5.01", False).cost == 0.75

    def test_a_cost_that_is_not_known_makes_the_cost_of_the_ticket_not_known(self, tmp_path: Path) -> None:
        records = [a_record(1, cost=0.25), a_record(2, cost=None)]

        assert self._reader(tmp_path, records).ticket("T5.01", False).cost is None

    def test_a_ticket_without_a_journal_call_has_no_cost(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])
        with_timings(tmp_path / "project", "T5.01", [a_call("c1", tokens={"opus": 1})])

        assert reader.ticket("T5.01", False).cost is None

    def test_a_journal_call_of_unknown_tokens_makes_the_tokens_not_known(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [a_record(1, seconds=30, tokens=None)])
        with_timings(tmp_path / "project", "T5.01", [a_call("c1", tokens={"opus": 1})])

        facts = reader.ticket("T5.01", False)

        assert (facts.calls, facts.agent_time_s, facts.tokens) == (2, 90, None)

    def test_a_progress_call_of_unknown_tokens_keeps_the_tokens_not_known(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [a_record(1, tokens={"opus": 7})])
        with_timings(tmp_path / "project", "T5.01", [a_call("c1", tokens=None)])

        assert reader.ticket("T5.01", False).tokens is None

    def test_the_records_given_are_counted_instead_of_the_journal(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [a_record(1, tokens={"opus": 7})])

        facts = reader.ticket("T5.01", False, [a_record(2, seconds=5), a_record(3, seconds=6)])

        assert (facts.calls, facts.agent_time_s) == (2, 11)

    def test_read_gives_the_same_facts_as_each_ticket_with_the_records(self, tmp_path: Path) -> None:
        records = [a_record(1, tokens={"opus": 7}, cost=0.25), a_record(2, ticket="T5.02", tokens={"haiku": 1})]
        reader = self._reader(tmp_path, records)

        facts = asyncio.run(reader.read("P5"))

        assert facts.tickets == [reader.ticket(item, False, records) for item in ["T5.01", "T5.02"]]
        assert [item.calls for item in facts.tickets] == [1, 1]

    def test_read_reads_the_journal_once_for_the_phase(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        root = tmp_path / "project"
        done = a_done(root, [])
        a_roadmap(root, self.TICKETS)
        a_journal(root, tmp_path / "home", [a_record(1)])
        logger = logging.getLogger("tests.efficiency.journal")
        journal = CallJournal(root, home=tmp_path / "home", logger=logger)
        caplog.set_level(logging.DEBUG, logger=logger.name)

        asyncio.run(PhaseFactsReader(root, done=done, journal=journal).read("P5"))

        reads = [item for item in caplog.records if item.name == logger.name and item.msg.startswith("Read ")]
        assert len(reads) == 1

    def test_a_reader_without_a_journal_reads_the_journal_of_its_project(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        done = a_done(root, [])
        a_roadmap(root, self.TICKETS)
        a_journal(root, tmp_path / "home", [a_record(1)])

        assert PhaseFactsReader(root, done=done).ticket("T5.01", False).calls == 1

    @pytest.mark.parametrize("content", [None, ""])
    def test_a_missing_or_empty_journal_changes_nothing(self, tmp_path: Path, content: Optional[str]) -> None:
        reader = self._reader(tmp_path, [])
        if content is not None:
            path = reader.journal.path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        with_timings(tmp_path / "project", "T5.01", [a_call("c1", seconds=60, tokens={"opus": 1})])

        facts = reader.ticket("T5.01", False)

        assert (facts.calls, facts.agent_time_s, facts.cost) == (1, 60, None)
        assert facts.model_dump()["tokens"] == {"implementer": {"opus": 1}}

    def test_an_unreadable_journal_is_reported(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [a_record(1)])
        reader.journal.path.write_text("not a call\n", encoding="utf-8")

        with pytest.raises(SECallJournalUnreadable):
            reader.ticket("T5.01", False)
