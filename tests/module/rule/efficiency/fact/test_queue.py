from __future__ import annotations

# Standard library imports
import asyncio
from datetime import timedelta
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.rule.efficiency.fact.helpers import START, a_done, a_roadmap, a_ticket_folder

APPROVED = "Plan approved by ana (lead) at 2026-01-01T10:00:00Z (graph abc)"
STARTED = "Build run started"
HELD_AREAS = "Held by the start rule: areas overlap with T5.02"
HELD_BLOCKED = "Held by the start rule: T4.01 is not done"


class TestQueue:
    def _reader(self, root: Path) -> PhaseFactsReader:
        a_roadmap(root, ["T5.01", "T5.02"])
        return PhaseFactsReader(root, done=a_done(root, []))

    def _facts(self, root: Path, events: List[Tuple[int, str]]) -> TicketFacts:
        reader = self._reader(root)
        self._record(root, events)
        return reader.ticket("T5.01", False)

    def _record(self, root: Path, events: List[Tuple[int, str]]) -> None:
        progress = TicketProgressFile(a_ticket_folder(root, "T5.01"))
        for offset_s, text in events:
            progress.add_event(text, START + timedelta(seconds=offset_s))

    def test_the_events_read_are_the_ones_of_the_plan_and_the_start_rule(self) -> None:
        assert PhaseFactsReader.APPROVED_EVENT == "Plan approved"
        assert PhaseFactsReader.STARTED_EVENT == "Build run started"
        assert PhaseFactsReader.HELD_EVENT == "Held by the start rule: "

    def test_the_time_runs_from_the_approval_to_the_start_of_the_build_run(self, tmp_path: Path) -> None:
        facts = self._facts(tmp_path, [(0, APPROVED), (90, STARTED)])

        assert facts.approval_to_start_s == 90
        assert facts.held_reasons == []

    def test_a_start_at_the_moment_of_the_approval_takes_no_time(self, tmp_path: Path) -> None:
        assert self._facts(tmp_path, [(0, APPROVED), (0, STARTED)]).approval_to_start_s == 0

    def test_the_first_approval_and_the_first_start_after_it_count(self, tmp_path: Path) -> None:
        events = [(0, STARTED), (100, APPROVED), (150, APPROVED), (400, STARTED), (900, STARTED)]

        assert self._facts(tmp_path, events).approval_to_start_s == 300

    @pytest.mark.parametrize(
        "events",
        [
            [],
            [(0, APPROVED)],
            [(90, STARTED)],
            [(0, STARTED), (90, APPROVED)],
        ],
        ids=["neither", "no-start", "no-approval", "start-before-the-approval"],
    )
    def test_a_missing_time_leaves_the_figure_not_known(self, tmp_path: Path, events: List[Tuple[int, str]]) -> None:
        assert self._facts(tmp_path, events).approval_to_start_s is None

    def test_a_ticket_without_a_progress_file_has_no_figure_and_no_reason(self, tmp_path: Path) -> None:
        facts = self._reader(tmp_path).ticket("T5.02", False)

        assert facts.approval_to_start_s is None
        assert facts.held_reasons == []

    def test_the_reasons_between_the_two_are_given_in_order_and_each_once(self, tmp_path: Path) -> None:
        events = [
            (0, APPROVED),
            (0, HELD_AREAS),
            (10, HELD_BLOCKED),
            (20, HELD_AREAS),
            (90, STARTED),
        ]

        facts = self._facts(tmp_path, events)

        assert facts.held_reasons == ["areas overlap with T5.02", "T4.01 is not done"]
        assert facts.approval_to_start_s == 90

    def test_reasons_before_the_approval_and_after_the_start_are_left_out(self, tmp_path: Path) -> None:
        events = [
            (0, "Held by the start rule: before the approval"),
            (10, APPROVED),
            (20, HELD_AREAS),
            (30, STARTED),
            (40, "Held by the start rule: after the start"),
        ]

        assert self._facts(tmp_path, events).held_reasons == ["areas overlap with T5.02"]

    def test_without_a_start_every_reason_after_the_approval_counts(self, tmp_path: Path) -> None:
        events = [(10, APPROVED), (20, HELD_AREAS), (5000, HELD_BLOCKED)]

        facts = self._facts(tmp_path, events)

        assert facts.approval_to_start_s is None
        assert facts.held_reasons == ["areas overlap with T5.02", "T4.01 is not done"]

    def test_without_an_approval_there_is_no_reason(self, tmp_path: Path) -> None:
        facts = self._facts(tmp_path, [(0, HELD_AREAS), (90, STARTED)])

        assert facts.held_reasons == []

    def test_the_same_phase_read_twice_gives_the_same_facts(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path)
        self._record(tmp_path, [(0, APPROVED), (10, HELD_AREAS), (90, STARTED)])

        first = asyncio.run(reader.read("P5"))

        assert first.tickets[0].approval_to_start_s == 90
        assert first.tickets[0].held_reasons == ["areas overlap with T5.02"]
        assert first.tickets[1].approval_to_start_s is None
        assert asyncio.run(reader.read("P5")) == first
