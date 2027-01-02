from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.rule.efficiency.collect.collect import EfficiencyCollection
from hscaffold.module.rule.efficiency.epic.collect.collect import EpicEfficiencyCollection
from hscaffold.module.rule.efficiency.exception import SEEfficiencyEpicInvalidError, SEEfficiencyEpicUnknownError
from tests.module.rule.efficiency.epic.collect.helpers import EpicProject
from tests.module.ticket.start.rule.rule.helpers import (
    OTHER,
    TICKET,
    a_repository,
    a_row,
    a_rule,
    judge,
    merge,
    write_plan,
)


class TestEpicEfficiencyCollection:
    def _lines(self, project: EpicProject, epic: str = "E1.1") -> List[str]:
        facts = asyncio.run(project.reader().read_epic(epic))
        return project.collection().lines(facts)

    def test_the_epic_line_is_the_pinned_text(self) -> None:
        assert EpicEfficiencyCollection.EPIC_LINE == "Epic {epic}: {count} tickets, {done} done."

    def test_the_lines_are_the_epic_the_tickets_in_order_and_the_host_line(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()
        facts = asyncio.run(project.reader().read_epic("E1.1"))
        collection = project.phase_collection()

        lines = project.collection().lines(facts)

        assert lines == [
            "Epic E1.1: 2 tickets, 1 done.",
            collection.ticket_line(facts.tickets[0]),
            collection.ticket_line(facts.tickets[1]),
            EfficiencyCollection.HOST_LINE,
        ]
        assert [ticket.ticket for ticket in facts.tickets] == ["T1.01", "T1.02"]

    def test_the_lines_and_the_json_are_the_same_text_twice(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()
        facts = asyncio.run(project.reader().read_epic("E1.1"))
        collection = project.collection()

        assert collection.lines(facts) == collection.lines(facts)
        assert collection.document(facts) == collection.document(facts)
        assert collection.document(facts) == facts.model_dump_json(indent=2)

    def test_a_ticket_without_timings_reads_not_known(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()

        lines = self._lines(project)

        assert (
            "T1.02: 0 calls, agent time not known, tokens not known, 1 events, pull request not known s, "
            "approval to first build run not known."
        ) in lines

    def test_collecting_as_json_prints_only_the_json_and_never_calls_the_writing(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()
        facts = asyncio.run(project.reader().read_epic("E1.1"))
        before = project.tree()

        code = asyncio.run(project.collection().collect("E1.1", as_json=True))

        assert code == ExitCode.SUCCESS
        assert json.loads(project.output()) == json.loads(project.collection().document(facts))
        assert project.tree() == before
        assert project.writing.epics == []

    def test_collecting_as_json_twice_prints_the_same_text(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()
        asyncio.run(project.collection().collect("E1.1", as_json=True))
        first = project.output()
        project.stream.seek(0)
        project.stream.truncate()

        asyncio.run(project.collection().collect("E1.1", as_json=True))

        assert project.output() == first

    def test_collecting_without_json_prints_the_lines_and_returns_the_code_of_the_writing(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()
        expected = self._lines(project, "E1.2")

        code = asyncio.run(project.collection().collect("E1.2", as_json=False))

        assert code == EpicProject.WRITING_CODE
        assert project.output().splitlines() == expected
        assert project.writing.epics == ["E1.2"]

    @pytest.mark.parametrize("as_json", [True, False])
    @pytest.mark.parametrize("epic", ["", "E1", "P1", "1.1", " "])
    def test_a_bad_epic_is_refused(self, tmp_path: Path, epic: str, as_json: bool) -> None:
        project = EpicProject(tmp_path).build()

        with pytest.raises(SEEfficiencyEpicInvalidError):
            asyncio.run(project.collection().collect(epic, as_json=as_json))

        assert project.output() == ""
        assert project.writing.epics == []

    def test_an_epic_without_tickets_is_refused(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()

        with pytest.raises(SEEfficiencyEpicUnknownError):
            asyncio.run(project.collection().collect("E9.9", as_json=False))

        assert project.writing.epics == []

    def test_the_public_ticket_line_gives_the_line_the_lines_of_a_phase_gave(self, tmp_path: Path) -> None:
        project = EpicProject(tmp_path).build()
        collection = project.phase_collection()
        facts = asyncio.run(project.reader().read("P1"))

        lines = collection.lines(facts)

        assert lines[1 : 1 + len(facts.tickets)] == [collection.ticket_line(ticket) for ticket in facts.tickets]

    def test_a_done_epic_whose_report_is_missing_holds_no_later_ticket(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        write_plan(tmp_path, TICKET, ["src/own.py"])
        merge(tmp_path, OTHER)
        assert not list(tmp_path.rglob("EFFICIENCY-E1.1.md"))

        verdict = judge(a_rule(tmp_path), a_row(TICKET, prerequisites=[OTHER], sprint="S02"))

        assert verdict.state == StartState.READY
        assert verdict.reasons == []
