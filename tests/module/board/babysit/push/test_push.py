from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path
from typing import Optional, Type

import pytest

from hscaffold.model.extension.adapter.git.enums import CheckState, PullRequestState, ReviewState
from hscaffold.model.module.board.watch.enums import MergeStatus
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.exception import (
    SEBabysitBranchMoved,
    SEBabysitError,
    SEBabysitPullRequestClosed,
    SEBabysitPushFailed,
)
from hscaffold.module.board.babysit.push.push import RoundPush
from tests.module.board.babysit.push.recording_push import RecordingPush
from tests.module.board.babysit.push.stand_in_host import PushHost

NUMBER = 7
LEASE = "a" * 40
MOVED = "b" * 40
TICKET = "T1.01"
ROUND = "T1.01-r1"
PATHS = ["src/one.py", "src/two.py"]


def a_watch() -> PullRequestWatch:
    return PullRequestWatch.model_validate(
        {
            "number": NUMBER,
            "url": f"https://fake.example/pull/{NUMBER}",
            "ticket": TICKET,
            "head": "feature/T1.01",
            "base": "develop",
            "head-sha": LEASE,
            "draft": False,
            "automerge": True,
            "checks": CheckState.SUCCESS,
            "review": ReviewState.NONE,
            "merge": MergeStatus.WILL_MERGE,
            "read-at": datetime(2026, 12, 1, tzinfo=UTC),
        }
    )


def a_host(head_commit: Optional[str] = LEASE, state: PullRequestState = PullRequestState.OPEN) -> PushHost:
    host = PushHost()
    host.serve(NUMBER, head_commit, state)
    return host


class TestRoundPush:
    def test_the_subject_names_the_round(self, tmp_path: Path) -> None:
        push = RoundPush(tmp_path, a_host())

        assert push.subject(ROUND) == f"Fix the review comments of {ROUND}"

    def test_an_unmoved_head_is_committed_and_pushed_with_the_round_subject(self, tmp_path: Path) -> None:
        host = a_host()
        push = RecordingPush(tmp_path, host)

        commit = asyncio.run(push.push(a_watch(), TICKET, ROUND, PATHS))

        assert commit == RecordingPush.COMMIT
        assert push.commits == [(TICKET, f"Fix the review comments of {ROUND}", PATHS)]
        assert host.operations() == ["get_pull_request"]

    @pytest.mark.parametrize(
        ("head_commit", "state", "error_class"),
        [
            (MOVED, PullRequestState.OPEN, SEBabysitBranchMoved),
            (None, PullRequestState.OPEN, SEBabysitBranchMoved),
            (LEASE, PullRequestState.MERGED, SEBabysitPullRequestClosed),
            (LEASE, PullRequestState.CLOSED, SEBabysitPullRequestClosed),
        ],
        ids=["head-moved", "head-unknown", "merged", "closed"],
    )
    def test_a_pull_request_that_cannot_take_the_fix_is_not_pushed(
        self,
        tmp_path: Path,
        head_commit: Optional[str],
        state: PullRequestState,
        error_class: Type[SEBabysitError],
    ) -> None:
        host = a_host(head_commit, state)
        push = RecordingPush(tmp_path, host)

        with pytest.raises(error_class):
            asyncio.run(push.push(a_watch(), TICKET, ROUND, PATHS))

        assert push.commits == []
        assert host.operations() == ["get_pull_request"]

    def test_a_host_that_does_not_answer_fails_the_push(self, tmp_path: Path) -> None:
        host = a_host()
        host.degraded = True
        push = RecordingPush(tmp_path, host)

        with pytest.raises(SEBabysitPushFailed):
            asyncio.run(push.push(a_watch(), TICKET, ROUND, PATHS))

        assert push.commits == []
        assert host.operations() == ["get_pull_request"]
