from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import List, Optional, Tuple

import pytest

from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.person.person import ActivityPersonBlock
from hscaffold.model.module.board.activity.unknown.unknown import ActivityUnknownLine
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.module.board.activity.screen.screen import ActivityScreenBuilder


class TestActivityScreenBuilder:
    NOW = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    DAY_S = 86400
    IDLE_DAYS = 6
    HALF_S = 3 * 86400

    @staticmethod
    def team() -> TeamConfig:
        return TeamConfig.model_validate(
            {
                "people": [
                    {"id": "ana", "name": "Ana Martin", "git-account": "ana", "roles": ["lead", "developer"]},
                    {"id": "ben", "name": "Ben Roux", "git-account": "ben", "roles": ["developer"]},
                    {"id": "chi", "name": "Chi Okafor", "git-account": "chi", "roles": ["release-manager"]},
                    {"id": "dee", "name": "Dee Gone", "git-account": "dee", "roles": ["developer"], "active": False},
                ],
                "roles": [{"name": "lead"}, {"name": "developer"}, {"name": "release-manager"}],
                "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["release-manager"]},
            }
        )

    @staticmethod
    def line(
        ticket: str, state: TicketState = TicketState.RUNNING, link: Optional[BoardLink] = None
    ) -> BoardTicketLine:
        return BoardTicketLine(roadmap_id=ticket, title=f"Title of {ticket}", state=state, link=link or BoardLink())

    @staticmethod
    def phase(number: int, *tickets: BoardTicketLine) -> BoardPhaseBlock:
        return BoardPhaseBlock(roadmap_id=f"P{number}", title=f"Phase {number}", tickets=list(tickets))

    def claim(
        self,
        ticket: str,
        person: str,
        idle_for_s: int = 0,
        age_s: Optional[int] = None,
        release_reason: Optional[ClaimReleaseReason] = None,
    ) -> ClaimRecord:
        claimed_at = self.NOW - timedelta(seconds=idle_for_s if age_s is None else age_s)
        return ClaimRecord(
            ticket=ticket,
            person=person,
            verified=ClaimVerification.STATED,
            claimed_at=claimed_at,
            last_activity_at=max(claimed_at, self.NOW - timedelta(seconds=idle_for_s)),
            release_reason=release_reason,
        )

    def builder(self, root: Path, idle_days: int = IDLE_DAYS) -> ActivityScreenBuilder:
        return ActivityScreenBuilder(root, idle_days, clock=lambda: self.NOW)

    def build(
        self,
        root: Path,
        lines: List[BoardTicketLine],
        claims: List[ClaimRecord],
        person: Optional[str] = None,
    ) -> Tuple[List[ActivityPersonBlock], List[ActivityUnknownLine]]:
        return self.builder(root).people(
            self.team(), [self.phase(1, *lines)], ClaimRegister(claims=claims), person=person
        )

    @staticmethod
    def tickets_of(blocks: List[ActivityPersonBlock]) -> List[Tuple[str, List[str]]]:
        return [(block.person_id, [ticket.roadmap_id for ticket in block.tickets]) for block in blocks]

    def test_each_active_person_has_a_block_in_the_order_of_the_team(self, tmp_path: Path) -> None:
        blocks, unknown = self.build(
            tmp_path,
            [self.line("T1.01"), self.line("T1.02")],
            [self.claim("T1.01", "ben"), self.claim("T1.02", "ana")],
        )

        assert self.tickets_of(blocks) == [("ana", ["T1.02"]), ("ben", ["T1.01"]), ("chi", [])]
        assert [block.name for block in blocks] == ["Ana Martin", "Ben Roux", "Chi Okafor"]
        assert [block.roles for block in blocks] == [["lead", "developer"], ["developer"], ["release-manager"]]
        assert unknown == []

    def test_the_tickets_of_a_person_are_in_board_order(self, tmp_path: Path) -> None:
        phases = [
            self.phase(1, self.line("T1.02"), self.line("T1.01")),
            self.phase(2, self.line("T2.01")),
        ]
        claims = ClaimRegister(
            claims=[self.claim("T2.01", "ana"), self.claim("T1.01", "ana"), self.claim("T1.02", "ana")]
        )

        blocks, _ = self.builder(tmp_path).people(self.team(), phases, claims)

        assert self.tickets_of(blocks)[0] == ("ana", ["T1.02", "T1.01", "T2.01"])

    def test_a_ticket_line_carries_what_the_board_says_of_the_ticket(self, tmp_path: Path) -> None:
        link = BoardLink(worktree="../p-tickets/T1.01", branch="feature/T1.01")

        blocks, _ = self.build(tmp_path, [self.line("T1.01", TicketState.PLANNED, link)], [self.claim("T1.01", "ana")])

        ticket = blocks[0].tickets[0]
        assert ticket.title == "Title of T1.01"
        assert ticket.state is TicketState.PLANNED
        assert ticket.link == link

    @pytest.mark.parametrize("reason", list(ClaimReleaseReason))
    def test_a_released_claim_is_left_out(self, tmp_path: Path, reason: ClaimReleaseReason) -> None:
        blocks, unknown = self.build(
            tmp_path,
            [self.line("T1.01")],
            [self.claim("T1.01", "ana", release_reason=reason)],
        )

        assert self.tickets_of(blocks) == [("ana", []), ("ben", []), ("chi", [])]
        assert unknown == []

    def test_a_done_ticket_is_left_out(self, tmp_path: Path) -> None:
        blocks, unknown = self.build(
            tmp_path,
            [self.line("T1.01", TicketState.DONE), self.line("T1.02", TicketState.DONE)],
            [self.claim("T1.01", "ana"), self.claim("T1.02", "octo-cat")],
        )

        assert self.tickets_of(blocks)[0] == ("ana", [])
        assert unknown == []

    def test_a_ticket_with_no_claim_is_left_out(self, tmp_path: Path) -> None:
        blocks, unknown = self.build(tmp_path, [self.line("T1.01")], [])

        assert self.tickets_of(blocks) == [("ana", []), ("ben", []), ("chi", [])]
        assert unknown == []

    @pytest.mark.parametrize("account", ["octo-cat", "dee"])
    def test_a_claim_of_no_active_person_is_an_unknown_line(self, tmp_path: Path, account: str) -> None:
        blocks, unknown = self.build(tmp_path, [self.line("T1.01")], [self.claim("T1.01", account, age_s=90)])

        assert [block.person_id for block in blocks] == ["ana", "ben", "chi"]
        assert all(block.tickets == [] for block in blocks)
        assert [(line.account, line.ticket.roadmap_id) for line in unknown] == [(account, "T1.01")]
        assert unknown[0].ticket.claim_age_s == 90

    def test_the_unknown_lines_are_in_board_order(self, tmp_path: Path) -> None:
        _, unknown = self.build(
            tmp_path,
            [self.line("T1.02"), self.line("T1.01")],
            [self.claim("T1.01", "octo-cat"), self.claim("T1.02", "zed")],
        )

        assert [(line.account, line.ticket.roadmap_id) for line in unknown] == [
            ("zed", "T1.02"),
            ("octo-cat", "T1.01"),
        ]

    @pytest.mark.parametrize(("age_s", "expected"), [(0, 0), (172800, 172800), (-60, 0)])
    def test_the_claim_age_is_the_time_since_the_claim(self, tmp_path: Path, age_s: int, expected: int) -> None:
        blocks, _ = self.build(tmp_path, [self.line("T1.01")], [self.claim("T1.01", "ana", age_s=age_s)])

        assert blocks[0].tickets[0].claim_age_s == expected

    def test_the_claim_age_is_counted_in_whole_seconds(self, tmp_path: Path) -> None:
        claim = ClaimRecord(
            ticket="T1.01",
            person="ana",
            verified=ClaimVerification.STATED,
            claimed_at=self.NOW - timedelta(seconds=10, milliseconds=900),
            last_activity_at=self.NOW,
        )

        line = self.builder(tmp_path).ticket(self.line("T1.01"), claim)

        assert line.claim_age_s == 10

    @pytest.mark.parametrize(
        ("idle_for_s", "expected"),
        [
            (0, None),
            (HALF_S - 1, None),
            (HALF_S, HALF_S),
            (HALF_S + DAY_S, HALF_S - DAY_S),
            (2 * HALF_S, 0),
            (2 * HALF_S + DAY_S, 0),
        ],
    )
    def test_the_idle_time_left_shows_from_half_of_the_idle_days(
        self, tmp_path: Path, idle_for_s: int, expected: Optional[int]
    ) -> None:
        claim = self.claim("T1.01", "ana", idle_for_s=idle_for_s)

        line = self.builder(tmp_path).ticket(self.line("T1.01"), claim)

        assert ActivityScreenBuilder.DAY_S == self.DAY_S
        assert line.idle_left_s == expected

    def test_the_idle_time_runs_from_the_last_activity_and_not_from_the_claim(self, tmp_path: Path) -> None:
        claim = self.claim("T1.01", "ana", idle_for_s=self.DAY_S, age_s=10 * self.DAY_S)

        line = self.builder(tmp_path).ticket(self.line("T1.01"), claim)

        assert line.idle_left_s is None

    @pytest.mark.parametrize(
        ("state", "link"),
        [
            (TicketState.IN_REVIEW, BoardLink()),
            (TicketState.RUNNING, BoardLink(pull_request=212, cell=PullRequestCell.FOUND)),
        ],
    )
    def test_a_ticket_in_review_or_with_a_pull_request_shows_no_idle_time(
        self, tmp_path: Path, state: TicketState, link: BoardLink
    ) -> None:
        claim = self.claim("T1.01", "ana", idle_for_s=10 * self.DAY_S)

        line = self.builder(tmp_path).ticket(self.line("T1.01", state, link), claim)

        assert line.idle_left_s is None

    def test_no_idle_time_is_shown_when_claims_never_go_idle(self, tmp_path: Path) -> None:
        claim = self.claim("T1.01", "ana", idle_for_s=100 * self.DAY_S)

        line = self.builder(tmp_path, idle_days=0).ticket(self.line("T1.01"), claim)

        assert line.idle_left_s is None

    def test_a_fresh_progress_file_keeps_an_old_claim_from_being_idle(self, tmp_path: Path) -> None:
        claim = self.claim("T1.01", "ana", idle_for_s=10 * self.DAY_S)
        progress = tmp_path / "docs" / "tickets" / "T1.01" / "PROGRESS.md"
        progress.parent.mkdir(parents=True)
        progress.write_text("progress\n", encoding="utf-8")
        moment = (self.NOW - timedelta(days=1)).timestamp()
        os.utime(progress, (moment, moment))

        line = self.builder(tmp_path).ticket(self.line("T1.01"), claim)

        assert line.idle_left_s is None
        assert line.claim_age_s == 10 * self.DAY_S

    def test_one_person_keeps_only_their_block_and_no_unknown_line(self, tmp_path: Path) -> None:
        blocks, unknown = self.build(
            tmp_path,
            [self.line("T1.01"), self.line("T1.02"), self.line("T1.03")],
            [self.claim("T1.01", "ana"), self.claim("T1.02", "ben"), self.claim("T1.03", "octo-cat")],
            person="ben",
        )

        assert self.tickets_of(blocks) == [("ben", ["T1.02"])]
        assert unknown == []

    @pytest.mark.parametrize("person", ["nobody", "dee"])
    def test_a_person_who_is_not_active_in_the_team_has_no_block(self, tmp_path: Path, person: str) -> None:
        blocks, unknown = self.build(tmp_path, [self.line("T1.01")], [self.claim("T1.01", "dee")], person=person)

        assert blocks == []
        assert unknown == []

    def test_building_the_screen_writes_nothing(self, tmp_path: Path) -> None:
        self.build(tmp_path, [self.line("T1.01")], [self.claim("T1.01", "ana", idle_for_s=self.HALF_S)])

        assert list(tmp_path.iterdir()) == []
