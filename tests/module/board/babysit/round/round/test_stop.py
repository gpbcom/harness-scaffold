from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.module.board.watch.enums import CommentOutcome, RoundGate
from hscaffold.module.board.babysit.round.round import FixRounds
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from tests.module.board.babysit.round.round.fake.approval import ApprovalRecorder
from tests.module.board.babysit.round.round.fake.build import BuildRecorder
from tests.module.board.babysit.round.round.fake.clean.recorder import WorktreesRecorder
from tests.module.board.babysit.round.round.fake.push import PushRecorder
from tests.module.board.babysit.round.round.fake.qa import QaRecorder
from tests.module.board.babysit.round.round.helpers import TICKET, a_watch, advance, store, stored


class TestRoundStop:
    def test_a_stopped_round_is_cleared_at_the_next_advance(
        self,
        root: Path,
        rounds: FixRounds,
        build: BuildRecorder,
        qa: QaRecorder,
        pusher: PushRecorder,
        approval: ApprovalRecorder,
    ) -> None:
        store(root, a_watch(RoundGate.STOPPED, outcome=CommentOutcome.REPORTED))

        advance(rounds, root)

        watch = stored(root)
        assert watch.round is None
        assert [comment.outcome for comment in watch.comments] == [CommentOutcome.REPORTED] * 2
        assert (build.calls, qa.calls, pusher.calls, approval.calls) == ([], [], [], [])

    def test_a_watch_with_no_round_is_left_as_it_is(self, root: Path, rounds: FixRounds) -> None:
        store(root, a_watch(None, outcome=CommentOutcome.PENDING))
        before = PullRequestWatchFile(root).path(7).read_bytes()

        lines = advance(rounds, root)

        assert PullRequestWatchFile(root).path(7).read_bytes() == before
        assert lines == []

    def test_dropping_a_round_removes_the_worktrees_of_its_ticket(
        self, rounds: FixRounds, worktrees: WorktreesRecorder
    ) -> None:
        asyncio.run(rounds.drop(a_watch(RoundGate.RUNNING)))

        assert worktrees.calls == [TICKET]

    @pytest.mark.parametrize(
        ("gate", "ticket"), [(None, TICKET), (RoundGate.RUNNING, None)], ids=["no-round", "no-ticket"]
    )
    def test_dropping_a_watch_without_a_round_or_a_ticket_removes_nothing(
        self, rounds: FixRounds, worktrees: WorktreesRecorder, gate: Optional[RoundGate], ticket: Optional[str]
    ) -> None:
        asyncio.run(rounds.drop(a_watch(gate, ticket=ticket, outcome=CommentOutcome.PENDING)))

        assert worktrees.calls == []
