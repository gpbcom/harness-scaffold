from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.module.rule.efficiency.epic.fact.fact import EpicFactsReader
from hscaffold.module.rule.efficiency.exception import (
    SEEfficiencyEpicInvalidError,
    SEEfficiencyEpicUnknownError,
)
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from tests.module.rule.efficiency.epic.fact.helpers import a_roadmap_of_epics
from tests.module.rule.efficiency.fact.helpers import a_call, a_done, with_timings


class TestEpicFactsReader:
    def _reader(self, root: Path, merged: List[str]) -> EpicFactsReader:
        a_roadmap_of_epics(root)
        return EpicFactsReader(root, done=a_done(root, merged))

    def _read(self, reader: EpicFactsReader, epic: str = "E1.1") -> EpicFacts:
        return asyncio.run(reader.read_epic(epic))

    def test_the_reader_is_a_phase_facts_reader(self, tmp_path: Path) -> None:
        assert isinstance(self._reader(tmp_path, []), PhaseFactsReader)

    def test_the_phase_reading_is_unchanged(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, ["T2.01"])

        facts = asyncio.run(reader.read("P2"))

        assert [item.ticket for item in facts.tickets] == ["T2.01", "T2.02"]
        assert [item.done for item in facts.tickets] == [True, False]

    def test_the_epic_text_is_stripped(self, tmp_path: Path) -> None:
        assert self._reader(tmp_path, []).epic(" E1.2 ") == "E1.2"

    @pytest.mark.parametrize("text", ["E1", "P1", "1.1", " ", "e1.1", "E1.1.1"])
    def test_a_text_that_is_no_epic_is_refused(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SEEfficiencyEpicInvalidError):
            self._reader(tmp_path, []).epic(text)

    def test_the_tickets_of_an_epic_include_its_range(self, tmp_path: Path) -> None:
        assert self._reader(tmp_path, []).epic_ticket_ids("E1.1") == ["T1.01", "T1.02"]

    def test_the_tickets_of_an_epic_leave_out_those_of_the_others(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])

        assert reader.epic_ticket_ids("E1.2") == ["T1.03"]
        assert reader.epic_ticket_ids("E2.1") == ["T2.01", "T2.02"]

    def test_an_epic_with_no_ticket_is_unknown(self, tmp_path: Path) -> None:
        with pytest.raises(SEEfficiencyEpicUnknownError):
            self._reader(tmp_path, []).epic_ticket_ids("E9.9")

    def test_the_epics_are_listed_once_in_number_order(self, tmp_path: Path) -> None:
        assert self._reader(tmp_path, []).epic_ids() == ["E1.1", "E1.2", "E1.10", "E2.1"]

    @pytest.mark.parametrize(
        ("epic", "expected"),
        [("E1.1", None), ("E1.2", "E1.1"), ("E1.10", "E1.2"), ("E2.1", "E1.10"), ("E9.9", None)],
    )
    def test_the_previous_epic_is_the_one_just_before(self, tmp_path: Path, epic: str, expected: Optional[str]) -> None:
        assert self._reader(tmp_path, []).previous(epic) == expected

    def test_read_gives_the_tickets_of_the_epic_with_their_done_state(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, ["T1.01", "T2.01"])

        facts = self._read(reader, " E1.1 ")

        assert facts.epic == "E1.1"
        assert [item.ticket for item in facts.tickets] == ["T1.01", "T1.02"]
        assert [item.done for item in facts.tickets] == [True, False]

    def test_no_git_host_is_available(self, tmp_path: Path) -> None:
        assert self._read(self._reader(tmp_path, [])).host_available is False

    def test_a_ticket_with_no_timings_is_not_known(self, tmp_path: Path) -> None:
        facts = self._read(self._reader(tmp_path, ["T1.01"]))

        assert all((item.calls, item.agent_time_s, item.tokens) == (0, None, None) for item in facts.tickets)

    def test_the_timings_of_a_ticket_are_read(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, ["T1.01"])
        with_timings(tmp_path, "T1.01", [a_call("c1", seconds=60, tokens={"opus": 3})])

        first = self._read(reader).tickets[0]

        assert (first.calls, first.agent_time_s) == (1, 60)
        assert first.model_dump()["tokens"] == {"implementer": {"opus": 3}}

    def test_two_reads_of_a_done_epic_give_the_same_json(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, ["T1.01", "T1.02"])
        with_timings(tmp_path, "T1.01", [a_call("c1", tokens={"opus": 1})], ["Task K01 integrated."])

        assert self._read(reader).model_dump_json(by_alias=True) == self._read(reader).model_dump_json(by_alias=True)

    @pytest.mark.parametrize("text", ["E1", "P1", "1.1", " "])
    def test_read_refuses_a_text_that_is_no_epic(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SEEfficiencyEpicInvalidError):
            self._read(self._reader(tmp_path, []), text)

    def test_read_refuses_an_epic_with_no_ticket(self, tmp_path: Path) -> None:
        with pytest.raises(SEEfficiencyEpicUnknownError):
            self._read(self._reader(tmp_path, []), "E9.9")
