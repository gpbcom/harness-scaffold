from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.link.reading.entry.entry import LinkEntry
from hscaffold.model.module.board.view.link.reading.reading import LinkReading
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.state.entry.entry import StateEntry
from hscaffold.model.module.board.view.state.state import BoardStates
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.module.board.view.screen.screen import BoardScreenBuilder


class TestBoardScreenBuilder:
    @staticmethod
    def _phase(roadmap_id: str, title: str) -> BoardRecord:
        return BoardRecord(roadmap_id=roadmap_id, kind=BoardItemKind.PHASE, title=title, milestone=roadmap_id)

    @staticmethod
    def _epic(roadmap_id: str, parent: str) -> BoardRecord:
        return BoardRecord(
            roadmap_id=roadmap_id, kind=BoardItemKind.EPIC, title="An epic", parent=parent, milestone=parent
        )

    @staticmethod
    def _ticket(roadmap_id: str, title: str, blocked_by: Optional[List[str]] = None) -> BoardRecord:
        phase = roadmap_id[1:].split(".")[0]
        return BoardRecord(
            roadmap_id=roadmap_id,
            kind=BoardItemKind.TICKET,
            title=title,
            parent=f"E{phase}.1",
            blocked_by=blocked_by or [],
            milestone=f"P{phase}",
        )

    @staticmethod
    def _claim(ticket: str, person: str, release_reason: Optional[ClaimReleaseReason] = None) -> ClaimRecord:
        moment = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
        return ClaimRecord(
            ticket=ticket,
            person=person,
            verified=ClaimVerification.STATED,
            claimed_at=moment,
            last_activity_at=moment,
            release_reason=release_reason,
        )

    @staticmethod
    def _state(roadmap_id: str, state: TicketState) -> StateEntry:
        return StateEntry(roadmap_id=roadmap_id, state=state)

    @staticmethod
    def _link(roadmap_id: str, link: BoardLink) -> LinkEntry:
        return LinkEntry(roadmap_id=roadmap_id, link=link)

    def _records(self) -> List[BoardRecord]:
        return [
            self._phase("P2", "Delivery"),
            self._phase("P1", "Foundations"),
            self._epic("E2.1", "P2"),
            self._epic("E1.1", "P1"),
            self._ticket("T1.02", "Settings", ["T1.01"]),
            self._ticket("T2.01", "Package", ["T1.02", "T1.01", "T1.03"]),
            self._ticket("T1.01", "Repository"),
        ]

    def _blocks(
        self,
        states: Optional[List[StateEntry]] = None,
        links: Optional[List[LinkEntry]] = None,
        claims: Optional[List[ClaimRecord]] = None,
        phase: Optional[str] = None,
    ) -> List[BoardPhaseBlock]:
        return BoardScreenBuilder().phases(
            self._records(),
            BoardStates(entries=states or []),
            LinkReading(entries=links or []),
            ClaimRegister(claims=claims or []),
            phase,
        )

    def _lines(
        self,
        states: Optional[List[StateEntry]] = None,
        links: Optional[List[LinkEntry]] = None,
        claims: Optional[List[ClaimRecord]] = None,
    ) -> Dict[str, BoardTicketLine]:
        blocks = self._blocks(states, links, claims)
        return {line.roadmap_id: line for block in blocks for line in block.tickets}

    def test_the_phases_come_in_record_order_with_their_titles(self) -> None:
        blocks = self._blocks()

        assert [(block.roadmap_id, block.title) for block in blocks] == [("P2", "Delivery"), ("P1", "Foundations")]

    def test_each_phase_holds_the_tickets_of_its_milestone_in_record_order(self) -> None:
        blocks = self._blocks()

        assert [[line.roadmap_id for line in block.tickets] for block in blocks] == [["T2.01"], ["T1.02", "T1.01"]]

    def test_an_epic_gets_no_line(self) -> None:
        assert sorted(self._lines()) == ["T1.01", "T1.02", "T2.01"]

    def test_a_phase_without_a_ticket_has_an_empty_block(self) -> None:
        records = [self._phase("P3", "Later"), self._epic("E3.1", "P3")]

        blocks = BoardScreenBuilder().phases(records, BoardStates(), LinkReading(), ClaimRegister())

        assert blocks == [BoardPhaseBlock(roadmap_id="P3", title="Later")]

    def test_no_record_gives_no_block(self) -> None:
        assert BoardScreenBuilder().phases([], BoardStates(), LinkReading(), ClaimRegister()) == []

    def test_a_line_holds_the_title_state_assignee_blockers_and_link_of_its_ticket(self) -> None:
        link = BoardLink(worktree="/work/T1.02", branch="feature/tickets", pull_request=12, cell=PullRequestCell.FOUND)

        line = self._lines(
            states=[self._state("T1.02", TicketState.RUNNING)],
            links=[self._link("T1.02", link)],
            claims=[self._claim("T1.02", "ana")],
        )["T1.02"]

        assert line == BoardTicketLine(
            roadmap_id="T1.02",
            title="Settings",
            state=TicketState.RUNNING,
            assignee="ana",
            blocked_by=["T1.01"],
            link=link,
        )

    def test_a_ticket_with_no_state_is_in_the_backlog(self) -> None:
        lines = self._lines(states=[self._state("T1.01", TicketState.DONE)])

        assert lines["T1.02"].state == TicketState.BACKLOG
        assert lines["T1.01"].state == TicketState.DONE

    def test_a_live_claim_gives_its_person_as_assignee_of_its_ticket_only(self) -> None:
        lines = self._lines(claims=[self._claim("T1.01", "ana"), self._claim("T2.01", "ben")])

        assert {roadmap_id: line.assignee for roadmap_id, line in lines.items()} == {
            "T1.01": "ana",
            "T1.02": None,
            "T2.01": "ben",
        }

    @pytest.mark.parametrize("release_reason", list(ClaimReleaseReason))
    def test_a_released_claim_gives_no_assignee(self, release_reason: ClaimReleaseReason) -> None:
        lines = self._lines(claims=[self._claim("T1.01", "ana", release_reason)])

        assert lines["T1.01"].assignee is None

    def test_blocked_by_keeps_only_the_prerequisites_that_are_not_done(self) -> None:
        lines = self._lines(
            states=[self._state("T1.01", TicketState.DONE), self._state("T1.02", TicketState.IN_REVIEW)]
        )

        assert lines["T2.01"].blocked_by == ["T1.02", "T1.03"]
        assert lines["T1.02"].blocked_by == []

    def test_a_ticket_with_no_link_gets_an_empty_link(self) -> None:
        lines = self._lines(links=[self._link("T1.01", BoardLink(branch="feature/tickets"))])

        assert lines["T1.02"].link == BoardLink()
        assert lines["T1.01"].link == BoardLink(branch="feature/tickets")

    @pytest.mark.parametrize(("phase", "tickets"), [("P1", ["T1.02", "T1.01"]), ("P2", ["T2.01"])])
    def test_a_phase_filter_keeps_that_phase_alone(self, phase: str, tickets: List[str]) -> None:
        blocks = self._blocks(phase=phase)

        assert [block.roadmap_id for block in blocks] == [phase]
        assert [line.roadmap_id for line in blocks[0].tickets] == tickets

    def test_an_unknown_phase_gives_an_empty_list(self) -> None:
        assert self._blocks(phase="P9") == []
