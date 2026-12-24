from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.board.activity.start.start import UnclaimedTickets
from hscaffold.module.board.view.advice.limit.limit import BoardLimitGate
from hscaffold.module.board.view.state.done.done import BoardDoneTickets
from hscaffold.module.board.view.state.record.record import BoardRunRecord
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.board.activity.start.stand_in_rule import StandInRule
from tests.module.ticket.run.helpers import TICKET, a_config, a_task, write_approved_plan
from tests.module.ticket.start.rule.team.stand_in_host import StandInGitHost
from tests.module.ticket.start.rule.team.team.helpers import BEN, a_board, a_team_config, an_item


def a_team_section() -> TeamConfig:
    return TeamConfig.model_validate(
        {
            "people": [{"id": "ben", "name": "Ben", "git-account": "ben", "roles": ["lead"]}],
            "roles": [{"name": "lead"}],
            "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
        }
    )


def a_ticket(ticket: str, state: TicketState = TicketState.READY, assignee: Optional[str] = None) -> BoardTicketLine:
    return BoardTicketLine(roadmap_id=ticket, title=f"Ticket {ticket}", state=state, assignee=assignee)


def a_phase(*tickets: BoardTicketLine, phase: str = "P6") -> BoardPhaseBlock:
    return BoardPhaseBlock(roadmap_id=phase, title=f"Phase {phase}", tickets=list(tickets))


def a_row(ticket: str) -> RoadmapTicketRow:
    return RoadmapTicketRow(
        id=ticket,
        title=f"Ticket {ticket}",
        phase_title="Board",
        phase_page="docs/roadmap/p6.md",
        sprint="S17",
        delivers="Something.",
        where="src/own.py",
        done_when="It works.",
    )


def rows_of(phases: Sequence[BoardPhaseBlock]) -> Dict[str, RoadmapTicketRow]:
    return {ticket.roadmap_id: a_row(ticket.roadmap_id) for phase in phases for ticket in phase.tickets}


def accepted(ticket: str) -> StartVerdict:
    return StartVerdict(ticket=ticket, state=StartState.READY)


def held(ticket: str, *reasons: str) -> StartVerdict:
    return StartVerdict(ticket=ticket, state=StartState.HELD, reasons=list(reasons))


def the_plan_reason(ticket: str) -> str:
    return StartRule.PLAN_REASON.format(ticket=ticket)


def a_rule(root: Path, outcomes: Optional[Dict[str, Union[StartVerdict, Exception]]] = None) -> StandInRule:
    return StandInRule(root, a_config(), outcomes or {})


def unclaimed(
    rule: StandInRule,
    phases: Sequence[BoardPhaseBlock],
    rows: Optional[Dict[str, RoadmapTicketRow]] = None,
) -> List[str]:
    tickets = UnclaimedTickets(rule.root, rule.config, rule=rule)
    return asyncio.run(tickets.tickets(phases, rows_of(phases) if rows is None else rows))


class TestUnclaimedTickets:
    def test_a_board_without_phases_has_no_unclaimed_ticket(self, tmp_path: Path) -> None:
        assert unclaimed(a_rule(tmp_path), []) == []

    def test_a_ready_ticket_nobody_holds_that_the_rule_accepts_is_listed(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, {"T6.05": accepted("T6.05")})

        assert unclaimed(rule, [a_phase(a_ticket("T6.05"))]) == ["T6.05"]

    def test_a_ticket_held_only_for_its_plan_is_listed(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, {"T6.05": held("T6.05", the_plan_reason("T6.05"))})

        assert unclaimed(rule, [a_phase(a_ticket("T6.05"))]) == ["T6.05"]

    @pytest.mark.parametrize(
        "verdict",
        [
            held("T6.05", "The machine is over its limits."),
            held("T6.05", the_plan_reason("T6.05"), "The machine is over its limits."),
            held("T6.05", the_plan_reason("T6.06")),
            StartVerdict(ticket="T6.05", state=StartState.DONE),
            StartVerdict(ticket="T6.05", state=StartState.REVIEW),
        ],
    )
    def test_a_ticket_the_rule_does_not_accept_is_left_out(self, tmp_path: Path, verdict: StartVerdict) -> None:
        rule = a_rule(tmp_path, {"T6.05": verdict, "T6.07": accepted("T6.07")})

        assert unclaimed(rule, [a_phase(a_ticket("T6.05"), a_ticket("T6.07"))]) == ["T6.07"]

    def test_a_ready_ticket_somebody_holds_is_neither_listed_nor_judged(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, {"T6.05": accepted("T6.05"), "T6.06": accepted("T6.06")})

        found = unclaimed(rule, [a_phase(a_ticket("T6.05", assignee="ben"), a_ticket("T6.06"))])

        assert found == ["T6.06"]
        assert [call[0].id for call in rule.judged] == ["T6.06"]

    @pytest.mark.parametrize("state", [state for state in TicketState if state != TicketState.READY])
    def test_a_ticket_that_is_not_ready_is_neither_listed_nor_judged(self, tmp_path: Path, state: TicketState) -> None:
        rule = a_rule(tmp_path, {"T6.05": accepted("T6.05")})

        assert unclaimed(rule, [a_phase(a_ticket("T6.05", state))]) == []
        assert rule.judged == []

    def test_a_ticket_without_a_roadmap_row_is_neither_listed_nor_judged(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, {"T6.05": accepted("T6.05"), "T6.06": accepted("T6.06")})
        phases = [a_phase(a_ticket("T6.05"), a_ticket("T6.06"))]

        assert unclaimed(rule, phases, {"T6.06": a_row("T6.06")}) == ["T6.06"]
        assert [call[0].id for call in rule.judged] == ["T6.06"]

    @pytest.mark.parametrize(
        "error",
        [SEException("The plan cannot be read.", "Fix the plan."), OSError("The disk cannot be read.")],
    )
    def test_a_ticket_that_cannot_be_judged_is_left_out_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, error: Exception
    ) -> None:
        rule = a_rule(tmp_path, {"T6.05": accepted("T6.05"), "T6.06": error, "T6.07": accepted("T6.07")})
        phase = a_phase(a_ticket("T6.05"), a_ticket("T6.06"), a_ticket("T6.07"))

        assert unclaimed(rule, [phase]) == ["T6.05", "T6.07"]
        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert any("T6.06" in message for message in warnings)

    def test_the_tickets_come_in_board_order_not_sorted(self, tmp_path: Path) -> None:
        phases = [
            a_phase(a_ticket("T6.09"), a_ticket("T6.02"), phase="P6"),
            a_phase(a_ticket("T5.12"), phase="P5"),
        ]
        rule = a_rule(tmp_path, {"T6.09": accepted("T6.09"), "T6.02": accepted("T6.02"), "T5.12": accepted("T5.12")})

        assert unclaimed(rule, phases) == ["T6.09", "T6.02", "T5.12"]

    def test_each_ticket_is_judged_alone_from_its_own_row(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, {"T6.05": accepted("T6.05"), "T6.06": accepted("T6.06")})
        phases = [a_phase(a_ticket("T6.05"), a_ticket("T6.06"))]
        rows = rows_of(phases)

        unclaimed(rule, phases, rows)

        assert rule.judged == [(rows["T6.05"], [], set()), (rows["T6.06"], [], set())]

    def test_without_a_rule_the_rule_is_the_read_only_one_of_the_board_advice(self, tmp_path: Path) -> None:
        config = a_team_config().model_copy(update={"team": a_team_section()})
        done = BoardDoneTickets(tmp_path, config.git.development_branch)
        record = BoardRunRecord(tmp_path)

        rule = UnclaimedTickets(tmp_path, config, done=done, record=record).rule

        assert rule.team is None
        assert rule.assignee is None
        assert isinstance(rule.limit, BoardLimitGate)
        assert rule.done is done
        assert rule.record is record

    def test_without_a_rule_and_readers_the_board_readers_are_built(self, tmp_path: Path) -> None:
        rule = UnclaimedTickets(tmp_path, a_config()).rule

        assert isinstance(rule.done, BoardDoneTickets)
        assert isinstance(rule.record, BoardRunRecord)

    def test_with_a_team_it_neither_reads_nor_writes_on_the_board_tool_nor_in_the_project(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        write_approved_plan(tmp_path, [a_task("K01")])
        tool = a_board({}, [an_item(TICKET, BEN, TicketState.READY)])
        monkeypatch.setattr(AdapterLookup, "project_tool", lambda *arguments: tool)
        monkeypatch.setattr(AdapterLookup, "git_host", lambda *arguments: StandInGitHost())
        config = a_team_config().model_copy(update={"team": a_team_section()})
        phases = [a_phase(a_ticket(TICKET))]
        before = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}

        asyncio.run(UnclaimedTickets(tmp_path, config).tickets(phases, rows_of(phases)))

        assert tool.calls == []
        assert {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()} == before
