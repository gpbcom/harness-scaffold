from __future__ import annotations

import asyncio
import logging
import os
import subprocess
from pathlib import Path
from typing import List, Optional, Union

import pytest

from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnreachableError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolUnreachableError
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CardCheck, CarrySource, CarryStage, DoneCheck
from hscaffold.model.module.adoption.ticket.preview.preview import CarryPreview
from hscaffold.module.adoption.ticket.lookup.lookup import CarryLookup
from tests.module.adoption.ticket.lookup.stand_in_board import BoardRecorder
from tests.module.adoption.ticket.lookup.stand_in_host import HostRecorder

NO_NEW_MERGE = "none, the pull request merges as it is"


class TestCarryLookup:
    def _ticket(self, ticket: str = "T1.02", stage: CarryStage = CarryStage.PUSH_APPROVED) -> CarriedTicket:
        return CarriedTicket(
            ticket=ticket,
            source=CarrySource.BOOTSTRAP,
            stage=stage,
            title=f"Ticket {ticket}",
            folder=f"docs/tickets/{ticket}",
            next_command=f"hscaffold ticket run {ticket}",
        )

    def _card(
        self, ticket: str, tool_id: str, column: Optional[TicketState] = TicketState.RUNNING, closed: bool = False
    ) -> BoardItem:
        return BoardItem(
            roadmap_id=ticket,
            kind=BoardItemKind.TICKET,
            title=f"Ticket {ticket}",
            tool_id=tool_id,
            column=column,
            closed=closed,
        )

    def _pull_request(self, head: str, number: int = 7) -> PullRequest:
        return PullRequest(number=number, address=f"https://example.test/pull/{number}", head=head, base="develop")

    def _check(self, lookup: CarryLookup, tickets: List[CarriedTicket]) -> CarryPreview:
        return asyncio.run(lookup.check(tickets))

    def _git(self, root: Path, *arguments: str) -> str:
        environment = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        identity = ["-c", "user.name=Tester", "-c", "user.email=tester@example.test"]
        completed = subprocess.run(
            ["git", *identity, *arguments], cwd=root, env=environment, check=True, capture_output=True, encoding="utf-8"
        )
        return completed.stdout

    def _commit(self, root: Path, subject: str, file: Optional[str] = None) -> None:
        if file is not None:
            path = root / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"{subject}\n", encoding="utf-8")
            self._git(root, "add", "--", file)
        self._git(root, "commit", "-q", "--allow-empty", "-m", subject)

    def _remote_ref(self, root: Path, branch: str) -> None:
        self._git(root, "update-ref", f"refs/remotes/origin/{branch}", "HEAD")

    def _repository(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        root.mkdir()
        self._git(root, "init", "-q", "-b", "develop")
        self._commit(root, "Start", "README.md")
        self._remote_ref(root, "develop")
        return root

    def _remote_branch(self, root: Path, branch: str, *subjects: str) -> None:
        self._git(root, "checkout", "-q", "-b", branch, "develop")
        for subject in subjects:
            self._commit(root, subject)
        self._remote_ref(root, branch)
        self._git(root, "checkout", "-q", "develop")

    def _merge_ticket(self, root: Path, ticket: str) -> None:
        self._commit(root, f"{ticket}: merged", f"docs/tickets/{ticket}/TICKET.md")
        self._remote_ref(root, "develop")

    def _warnings(self, caplog: pytest.LogCaptureFixture) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]

    @pytest.mark.parametrize(
        ("cards", "expected"),
        [(0, CardCheck.MISSING), (1, CardCheck.FOUND), (2, CardCheck.SEVERAL), (3, CardCheck.SEVERAL)],
    )
    def test_the_number_of_cards_of_a_ticket_is_told(self, cards: int, expected: CardCheck) -> None:
        items = [self._card("T1.02", f"id-{index}") for index in range(cards)]
        items.append(self._card("T1.03", "other"))
        preview = self._check(CarryLookup(board=BoardRecorder(items)), [self._ticket()])

        assert [ticket.card for ticket in preview.tickets] == [expected]
        assert preview.cards_checked is True

    def test_the_board_is_listed_once_for_all_the_tickets(self) -> None:
        board = BoardRecorder([self._card("T1.03", "a")])
        preview = self._check(CarryLookup(board=board), [self._ticket("T1.02"), self._ticket("T1.03")])

        assert [ticket.card for ticket in preview.tickets] == [CardCheck.MISSING, CardCheck.FOUND]
        assert board.listings == 1

    def test_without_a_board_no_card_is_checked(self) -> None:
        preview = self._check(CarryLookup(), [self._ticket("T1.02"), self._ticket("T1.03")])

        assert [ticket.card for ticket in preview.tickets] == [CardCheck.NOT_CHECKED, CardCheck.NOT_CHECKED]
        assert preview.cards_checked is False

    @pytest.mark.parametrize(
        "failure",
        [
            SEProjectToolUnreachableError("board", "list_items", "The board is unreachable.", "Try again."),
            OSError("the network is down"),
        ],
        ids=["tool-error", "os-error"],
    )
    def test_a_board_that_cannot_be_listed_leaves_every_card_unchecked(
        self, failure: Exception, caplog: pytest.LogCaptureFixture
    ) -> None:
        preview = self._check(
            CarryLookup(board=BoardRecorder(failure=failure)), [self._ticket("T1.02"), self._ticket("T1.03")]
        )

        assert [ticket.card for ticket in preview.tickets] == [CardCheck.NOT_CHECKED, CardCheck.NOT_CHECKED]
        assert preview.cards_checked is False
        assert logging.WARNING in [record.levelno for record in caplog.records]

    def test_a_push_approved_ticket_with_an_open_pull_request_moves_to_pull_request(self) -> None:
        host = HostRecorder([self._pull_request("feature/T1.02", 7)])
        preview = self._check(CarryLookup(host=host), [self._ticket()])

        ticket = preview.tickets[0]
        assert ticket.pull_request == "https://example.test/pull/7"
        assert ticket.stage == CarryStage.PULL_REQUEST
        assert ticket.next_command == NO_NEW_MERGE
        assert preview.pull_requests_checked is True
        assert host.listings == [PullRequestState.OPEN]

    @pytest.mark.parametrize(
        "stage", [stage for stage in CarryStage if stage not in (CarryStage.PUSH_APPROVED, CarryStage.PULL_REQUEST)]
    )
    def test_an_open_pull_request_does_not_move_another_stage(self, stage: CarryStage) -> None:
        host = HostRecorder([self._pull_request("feature/T1.02")])
        preview = self._check(CarryLookup(host=host), [self._ticket(stage=stage)])

        ticket = preview.tickets[0]
        assert ticket.pull_request == "https://example.test/pull/7"
        assert ticket.stage == stage
        assert ticket.next_command == "hscaffold ticket run T1.02"

    @pytest.mark.parametrize("head", ["feature/T1.020", "bugfix/T1.02", "T1.02", "feature/T1.03"])
    def test_only_the_feature_branch_of_the_ticket_counts(self, head: str) -> None:
        ticket = self._ticket()
        preview = self._check(CarryLookup(host=HostRecorder([self._pull_request(head)])), [ticket])

        assert preview.tickets == [ticket]
        assert preview.pull_requests_checked is True

    def test_without_a_host_the_tickets_are_unchanged(self) -> None:
        tickets = [self._ticket()]
        preview = self._check(CarryLookup(), tickets)

        assert preview.tickets == tickets
        assert preview.pull_requests_checked is False

    @pytest.mark.parametrize(
        "answer",
        [
            Degradation(operation="list_pull_requests", reason="No pull requests.", instead="Look by hand."),
            SEGitHostUnreachableError("github", "list_pull_requests", "The host is unreachable.", "Try again."),
            OSError("the network is down"),
        ],
        ids=["degradation", "host-error", "os-error"],
    )
    def test_a_host_that_cannot_list_leaves_the_tickets_unchanged(self, answer: Union[Degradation, Exception]) -> None:
        tickets = [self._ticket()]
        preview = self._check(CarryLookup(host=HostRecorder(answer)), tickets)

        assert preview.tickets == tickets
        assert preview.pull_requests_checked is False

    def test_a_failing_board_does_not_stop_the_pull_request_lookup(self) -> None:
        lookup = CarryLookup(
            board=BoardRecorder(failure=OSError("the network is down")),
            host=HostRecorder([self._pull_request("feature/T1.02")]),
        )
        preview = self._check(lookup, [self._ticket()])

        assert preview.tickets[0].stage == CarryStage.PULL_REQUEST
        assert (preview.cards_checked, preview.pull_requests_checked) == (False, True)

    def test_nothing_is_written_and_the_board_is_left_as_it_was(self) -> None:
        items = [self._card("T1.02", "a"), self._card("T1.02", "b"), self._card("T1.03", "c")]
        board = BoardRecorder(items)
        host = HostRecorder([self._pull_request("feature/T1.02")])
        before = [item.model_dump() for item in board.items]
        tickets = [self._ticket("T1.02"), self._ticket("T1.04", CarryStage.NOT_PLANNED)]
        originals = [ticket.model_dump() for ticket in tickets]

        preview = self._check(CarryLookup(board=board, host=host), tickets)

        assert board.writes == []
        assert host.writes == []
        assert [item.model_dump() for item in board.items] == before
        assert [ticket.model_dump() for ticket in tickets] == originals
        assert [ticket.ticket for ticket in preview.tickets] == ["T1.02", "T1.04"]
        assert preview.live_runs == []

    @pytest.mark.parametrize(
        ("column", "closed"),
        [(TicketState.RUNNING, True), (None, True), (TicketState.DONE, False)],
        ids=["closed", "closed-without-column", "done-column"],
    )
    def test_a_ticket_done_on_the_board_is_left_out(self, column: Optional[TicketState], closed: bool) -> None:
        board = BoardRecorder([self._card("T1.02", "a", column, closed), self._card("T1.03", "b")])
        preview = self._check(CarryLookup(board=board), [self._ticket("T1.02"), self._ticket("T1.03")])

        assert [(ticket.ticket, ticket.done) for ticket in preview.tickets] == [("T1.03", DoneCheck.OPEN)]
        assert preview.cards_checked is True
        assert board.writes == []

    def test_one_done_card_among_several_settles_the_ticket(self) -> None:
        cards = [self._card("T1.02", "a"), self._card("T1.02", "b", closed=True)]
        preview = self._check(CarryLookup(board=BoardRecorder(cards)), [self._ticket()])

        assert preview.tickets == []

    @pytest.mark.parametrize(
        "board",
        [None, BoardRecorder(), BoardRecorder(failure=OSError("the network is down"))],
        ids=["no-board", "no-card", "board-not-listed"],
    )
    def test_without_a_card_or_a_project_root_nothing_settles_the_ticket(self, board: Optional[BoardRecorder]) -> None:
        preview = self._check(CarryLookup(board=board), [self._ticket()])

        assert [ticket.done for ticket in preview.tickets] == [DoneCheck.NOT_CHECKED]

    def test_a_ticket_whose_folder_is_on_origin_develop_is_left_out(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._merge_ticket(root, "T1.02")
        preview = self._check(CarryLookup(root=root), [self._ticket("T1.02"), self._ticket("T1.03")])

        assert [(ticket.ticket, ticket.done) for ticket in preview.tickets] == [("T1.03", DoneCheck.OPEN)]

    def test_a_ticket_folder_that_has_not_reached_origin_develop_is_open(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._commit(root, "T1.02: not pushed", "docs/tickets/T1.02/TICKET.md")
        preview = self._check(CarryLookup(root=root), [self._ticket()])

        assert [ticket.done for ticket in preview.tickets] == [DoneCheck.OPEN]

    def test_without_origin_develop_git_settles_nothing(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        root = self._repository(tmp_path)
        self._git(root, "update-ref", "-d", "refs/remotes/origin/develop")
        preview = self._check(CarryLookup(root=root), [self._ticket()])

        assert [ticket.done for ticket in preview.tickets] == [DoneCheck.NOT_CHECKED]
        assert any("SEGitError" in message for message in self._warnings(caplog))

    def test_the_given_git_process_is_the_one_asked(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        root = self._repository(tmp_path)
        git = GitProcess(str(tmp_path / "no-git-here"))
        preview = self._check(CarryLookup(root=root, git=git), [self._ticket()])

        assert [ticket.done for ticket in preview.tickets] == [DoneCheck.NOT_CHECKED]
        assert any("SEGitError" in message for message in self._warnings(caplog))

    @pytest.mark.parametrize(
        ("closed", "merged", "develop", "expected"),
        [
            (False, True, True, None),
            (True, False, True, None),
            (True, False, False, None),
            (False, False, True, DoneCheck.OPEN),
            (False, False, False, DoneCheck.OPEN),
        ],
        ids=["git-done", "board-done", "board-done-no-git", "both-open", "board-open-no-git"],
    )
    def test_one_done_answer_wins_over_an_open_one(
        self, tmp_path: Path, closed: bool, merged: bool, develop: bool, expected: Optional[DoneCheck]
    ) -> None:
        root = self._repository(tmp_path)
        if merged:
            self._merge_ticket(root, "T1.02")
        if not develop:
            self._git(root, "update-ref", "-d", "refs/remotes/origin/develop")
        board = BoardRecorder([self._card("T1.02", "a", closed=closed)])
        preview = self._check(CarryLookup(board=board, root=root), [self._ticket()])

        assert [ticket.done for ticket in preview.tickets] == ([] if expected is None else [expected])

    @pytest.mark.parametrize(
        "subject",
        ["T1.02: add the lookup", "Fix the lookup (T1.02).", "Merge feature/T1.02 into feature/tickets", "Do T1.02"],
    )
    def test_a_commit_subject_holding_the_ticket_id_matches_its_pull_request(
        self, tmp_path: Path, subject: str
    ) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/tickets", "Unrelated", subject)
        host = HostRecorder([self._pull_request("feature/tickets", 7)])
        preview = self._check(CarryLookup(host=host, root=root), [self._ticket()])

        ticket = preview.tickets[0]
        assert ticket.pull_request == "https://example.test/pull/7"
        assert ticket.stage == CarryStage.PULL_REQUEST
        assert ticket.next_command == NO_NEW_MERGE
        assert ticket.done == DoneCheck.OPEN
        assert preview.pull_requests_checked is True
        assert host.writes == []

    def test_a_commit_match_does_not_move_another_stage(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/tickets", "T1.02: started")
        host = HostRecorder([self._pull_request("feature/tickets")])
        preview = self._check(CarryLookup(host=host, root=root), [self._ticket(stage=CarryStage.STOPPED)])

        ticket = preview.tickets[0]
        assert ticket.pull_request == "https://example.test/pull/7"
        assert ticket.stage == CarryStage.STOPPED
        assert ticket.next_command == "hscaffold ticket run T1.02"

    @pytest.mark.parametrize("subject", ["T11.02: x", "T1.020: x", "XT1.02: x", "P2.T1.02: x", "T1 02: x", "T1x02: x"])
    def test_a_commit_subject_holding_another_id_does_not_match(self, tmp_path: Path, subject: str) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/tickets", subject)
        host = HostRecorder([self._pull_request("feature/tickets")])
        preview = self._check(CarryLookup(host=host, root=root), [self._ticket()])

        ticket = preview.tickets[0]
        assert (ticket.pull_request, ticket.stage) == (None, CarryStage.PUSH_APPROVED)

    def test_a_commit_already_on_the_base_branch_does_not_match(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._commit(root, "Prepare T1.02")
        self._remote_ref(root, "develop")
        self._remote_branch(root, "feature/tickets", "Unrelated")
        host = HostRecorder([self._pull_request("feature/tickets")])
        preview = self._check(CarryLookup(host=host, root=root), [self._ticket()])

        assert preview.tickets[0].pull_request is None

    def test_without_a_project_root_no_commit_is_read(self) -> None:
        host = HostRecorder([self._pull_request("feature/tickets")])
        preview = self._check(CarryLookup(host=host), [self._ticket()])

        assert preview.tickets[0].pull_request is None

    def test_the_feature_branch_of_the_ticket_wins_over_a_commit_match(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/tickets", "T1.02: shared")
        self._remote_branch(root, "feature/T1.02", "Own")
        host = HostRecorder([self._pull_request("feature/tickets", 1), self._pull_request("feature/T1.02", 2)])
        preview = self._check(CarryLookup(host=host, root=root), [self._ticket()])

        assert preview.tickets[0].pull_request == "https://example.test/pull/2"

    def test_the_first_listed_of_several_commit_matches_wins(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/second", "T1.02: one")
        self._remote_branch(root, "feature/first", "T1.02: two")
        host = HostRecorder([self._pull_request("feature/second", 9), self._pull_request("feature/first", 3)])
        preview = self._check(CarryLookup(host=host, root=root), [self._ticket()])

        assert preview.tickets[0].pull_request == "https://example.test/pull/9"

    def test_one_pull_request_of_several_tickets_matches_each_of_them(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/tickets", "T1.02: one", "T1.03: two")
        host = HostRecorder([self._pull_request("feature/tickets")])
        tickets = [self._ticket("T1.02"), self._ticket("T1.03"), self._ticket("T1.04")]
        preview = self._check(CarryLookup(host=host, root=root), tickets)

        address = "https://example.test/pull/7"
        assert [ticket.pull_request for ticket in preview.tickets] == [address, address, None]

    def test_a_pull_request_whose_commits_cannot_be_read_is_left_unmatched(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/tickets", "T1.02: shared")
        host = HostRecorder([self._pull_request("feature/never-fetched", 1), self._pull_request("feature/tickets", 2)])
        preview = self._check(CarryLookup(host=host, root=root), [self._ticket()])

        assert preview.tickets[0].pull_request == "https://example.test/pull/2"
        assert preview.pull_requests_checked is True
        assert any("SEGitError" in message for message in self._warnings(caplog))

    def test_the_repository_is_only_read(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._remote_branch(root, "feature/tickets", "T1.02: shared")
        before = (self._git(root, "show-ref"), self._git(root, "symbolic-ref", "HEAD"))
        host = HostRecorder([self._pull_request("feature/tickets")])

        self._check(CarryLookup(host=host, root=root), [self._ticket()])

        assert (self._git(root, "show-ref"), self._git(root, "symbolic-ref", "HEAD")) == before
        assert self._git(root, "status", "--porcelain") == ""
