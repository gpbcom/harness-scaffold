from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Sequence

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.board.view.advice.advice import BoardAdvice
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.board.view.advice.stand_in_rule import StandInRule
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


def a_ticket(ticket: str, state: TicketState, link: Optional[BoardLink] = None) -> BoardTicketLine:
    return BoardTicketLine(roadmap_id=ticket, title=f"Ticket {ticket}", state=state, link=link or BoardLink())


def a_ready(ticket: str) -> BoardTicketLine:
    return a_ticket(ticket, TicketState.READY)


def a_failed_review(ticket: str, pull_request: int) -> BoardTicketLine:
    link = BoardLink(cell=PullRequestCell.FOUND, pull_request=pull_request, checks_failed=1)
    return a_ticket(ticket, TicketState.IN_REVIEW, link)


def a_merged(ticket: str, worktree: Optional[str] = "../demo-tickets/kept") -> BoardTicketLine:
    return a_ticket(ticket, TicketState.DONE, BoardLink(worktree=worktree))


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


def a_rule(root: Path, *verdicts: StartVerdict) -> StandInRule:
    return StandInRule(root, a_config(), {verdict.ticket: verdict for verdict in verdicts})


def advise(
    rule: StandInRule,
    phases: Sequence[BoardPhaseBlock],
    rows: Optional[Dict[str, RoadmapTicketRow]] = None,
) -> List[str]:
    advice = BoardAdvice(rule.root, rule.config, rule=rule)
    return asyncio.run(advice.lines(phases, rows_of(phases) if rows is None else rows))


class TestBoardAdvice:
    def test_a_board_without_phases_has_no_advice(self, tmp_path: Path) -> None:
        assert advise(a_rule(tmp_path), []) == []

    def test_a_board_with_nothing_to_do_has_no_advice(self, tmp_path: Path) -> None:
        phase = a_phase(a_ticket("T6.01", TicketState.BACKLOG), a_merged("T6.02", worktree=None))

        assert advise(a_rule(tmp_path), [phase]) == []

    def test_one_accepted_ready_ticket_is_named_with_the_command_that_plans_it(self, tmp_path: Path) -> None:
        lines = advise(a_rule(tmp_path, accepted("T6.05")), [a_phase(a_ready("T6.05"))])

        assert lines == ["Ready now: T6.05 (the start rule accepts it). Plan with: hscaffold ticket plan T6.05"]

    def test_several_accepted_ready_tickets_of_all_phases_are_named_in_order(self, tmp_path: Path) -> None:
        phases = [
            a_phase(a_ready("T5.12"), phase="P5"),
            a_phase(a_ready("T6.05"), a_ready("T6.06")),
        ]
        rule = a_rule(tmp_path, accepted("T5.12"), accepted("T6.05"), accepted("T6.06"))

        assert advise(rule, phases) == [
            "Ready now: T5.12, T6.05, T6.06 (the start rule accepts them). Plan with: hscaffold ticket plan T5.12"
        ]

    def test_a_ticket_held_only_for_its_missing_plan_is_accepted(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, held("T6.05", the_plan_reason("T6.05")))

        lines = advise(rule, [a_phase(a_ready("T6.05"))])

        assert lines == ["Ready now: T6.05 (the start rule accepts it). Plan with: hscaffold ticket plan T6.05"]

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
    def test_a_ready_ticket_the_start_rule_does_not_accept_is_left_out(
        self, tmp_path: Path, verdict: StartVerdict
    ) -> None:
        rule = a_rule(tmp_path, verdict, accepted("T6.07"))

        lines = advise(rule, [a_phase(a_ready("T6.05"), a_ready("T6.07"))])

        assert lines == ["Ready now: T6.07 (the start rule accepts it). Plan with: hscaffold ticket plan T6.07"]

    def test_no_ready_line_is_written_when_no_ticket_is_accepted(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, held("T6.05", "src/own.py is held by T6.03."))

        assert advise(rule, [a_phase(a_ready("T6.05"))]) == []

    def test_each_ready_ticket_is_judged_alone_and_no_other_ticket_is(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, accepted("T6.05"), accepted("T6.06"))
        phase = a_phase(a_ticket("T6.01", TicketState.PLANNED), a_ready("T6.05"), a_ready("T6.06"))

        advise(rule, [phase])

        assert rule.judged == [("T6.05", [], set()), ("T6.06", [], set())]

    def test_a_ready_ticket_without_a_roadmap_row_is_not_judged(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path, accepted("T6.06"))
        phases = [a_phase(a_ready("T6.05"), a_ready("T6.06"))]

        lines = advise(rule, phases, {"T6.06": a_row("T6.06")})

        assert lines == ["Ready now: T6.06 (the start rule accepts it). Plan with: hscaffold ticket plan T6.06"]
        assert [call[0] for call in rule.judged] == ["T6.06"]

    def test_a_ticket_in_review_with_failed_checks_is_named_with_its_pull_request(self, tmp_path: Path) -> None:
        lines = advise(a_rule(tmp_path), [a_phase(a_failed_review("T5.11", 212))])

        assert lines == ["In review, checks failed: T5.11, PR #212"]

    def test_several_failed_reviews_share_one_line(self, tmp_path: Path) -> None:
        phases = [
            a_phase(a_failed_review("T5.11", 212), phase="P5"),
            a_phase(a_failed_review("T6.02", 215)),
        ]

        assert advise(a_rule(tmp_path), phases) == ["In review, checks failed: T5.11, PR #212; T6.02, PR #215"]

    @pytest.mark.parametrize(
        ("state", "link"),
        [
            (TicketState.IN_REVIEW, BoardLink(cell=PullRequestCell.FOUND, pull_request=212, checks_failed=0)),
            (TicketState.IN_REVIEW, BoardLink(cell=PullRequestCell.UNKNOWN, checks_failed=2)),
            (TicketState.IN_REVIEW, BoardLink(cell=PullRequestCell.NONE, checks_failed=2)),
            (TicketState.IN_REVIEW, BoardLink(cell=PullRequestCell.PLAIN_GIT, branch="feature/x", checks_failed=2)),
            (TicketState.RUNNING, BoardLink(cell=PullRequestCell.FOUND, pull_request=212, checks_failed=2)),
        ],
    )
    def test_no_review_line_without_a_failed_review_and_its_pull_request(
        self, tmp_path: Path, state: TicketState, link: BoardLink
    ) -> None:
        assert advise(a_rule(tmp_path), [a_phase(a_ticket("T5.11", state, link))]) == []

    def test_merged_tickets_whose_worktree_is_still_there_are_counted(self, tmp_path: Path) -> None:
        phases = [
            a_phase(a_merged("T5.01"), a_merged("T5.02", worktree=None), phase="P5"),
            a_phase(a_merged("T6.01")),
        ]

        assert advise(a_rule(tmp_path), phases) == [
            "Merged, worktree still there: 2. Free them with: hscaffold board prune"
        ]

    def test_the_worktree_of_a_ticket_that_is_not_merged_is_not_counted(self, tmp_path: Path) -> None:
        running = a_ticket("T6.03", TicketState.RUNNING, BoardLink(worktree="../demo-tickets/T6.03"))

        assert advise(a_rule(tmp_path), [a_phase(running)]) == []

    def test_the_three_lines_come_in_the_order_ready_review_merged(self, tmp_path: Path) -> None:
        phase = a_phase(a_merged("T6.01"), a_failed_review("T6.02", 215), a_ready("T6.05"))

        assert advise(a_rule(tmp_path, accepted("T6.05")), [phase]) == [
            "Ready now: T6.05 (the start rule accepts it). Plan with: hscaffold ticket plan T6.05",
            "In review, checks failed: T6.02, PR #215",
            "Merged, worktree still there: 1. Free them with: hscaffold board prune",
        ]

    def test_an_empty_line_is_left_out_between_the_others(self, tmp_path: Path) -> None:
        phase = a_phase(a_merged("T6.01"), a_ready("T6.05"))

        assert advise(a_rule(tmp_path, accepted("T6.05")), [phase]) == [
            "Ready now: T6.05 (the start rule accepts it). Plan with: hscaffold ticket plan T6.05",
            "Merged, worktree still there: 1. Free them with: hscaffold board prune",
        ]

    def test_there_are_never_more_than_three_lines(self, tmp_path: Path) -> None:
        phases = [
            a_phase(a_merged("T5.01"), a_failed_review("T5.02", 201), a_ready("T5.03"), phase="P5"),
            a_phase(a_merged("T6.01"), a_failed_review("T6.02", 215), a_ready("T6.05")),
        ]

        lines = advise(a_rule(tmp_path, accepted("T5.03"), accepted("T6.05")), phases)

        assert len(lines) == BoardAdvice.LINES_MAX == 3

    def test_without_a_rule_the_advice_still_reads_the_reviews(self, tmp_path: Path) -> None:
        advice = BoardAdvice(tmp_path, a_config())
        phases = [a_phase(a_failed_review("T5.11", 212))]

        lines = asyncio.run(advice.lines(phases, rows_of(phases)))

        assert lines == ["In review, checks failed: T5.11, PR #212"]

    def test_with_a_team_the_advice_neither_reads_nor_writes_on_the_board_tool(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        write_approved_plan(tmp_path, [a_task("K01")])
        tool = a_board({}, [an_item(TICKET, BEN, TicketState.READY)])
        monkeypatch.setattr(AdapterLookup, "project_tool", lambda *arguments: tool)
        monkeypatch.setattr(AdapterLookup, "git_host", lambda *arguments: StandInGitHost())
        config = a_team_config().model_copy(update={"team": a_team_section()})
        phases = [a_phase(a_ready(TICKET))]

        asyncio.run(BoardAdvice(tmp_path, config).lines(phases, rows_of(phases)))

        assert tool.calls == []
