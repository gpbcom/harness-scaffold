from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from typing import List, Optional

import pytest

from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, MergeStatus, RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.answer.answer import RoundAnswers
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from tests.module.board.babysit.answer.stand_in_host import AnswerHost

NUMBER = 7
SHA = "c0ffee1"
OTHER_SHA = "beef002"
BODY = "Please rename the variable to total_count."
CATALOG = BoardWatchCatalogSection().read()


def a_comment(comment_id: str, outcome: CommentOutcome = CommentOutcome.PUSHED, fix_sha: str = SHA) -> WatchedComment:
    return WatchedComment.model_validate(
        {
            "id": comment_id,
            "author": "ben-stone",
            "allowed": True,
            "body-sha": "0" * 64,
            "verdict": CommentVerdict.SIMPLE,
            "outcome": outcome,
            "fix-sha": fix_sha,
        }
    )


def a_watch(comments: List[WatchedComment], in_round: Optional[List[str]] = None) -> PullRequestWatch:
    ids = [comment.id for comment in comments] if in_round is None else in_round
    return PullRequestWatch.model_validate(
        {
            "number": NUMBER,
            "url": f"https://fake.example/pull/{NUMBER}",
            "ticket": "T1.01",
            "head": "feature/T1.01",
            "base": "develop",
            "head-sha": "a" * 40,
            "draft": False,
            "automerge": True,
            "checks": CheckState.SUCCESS,
            "review": ReviewState.NONE,
            "merge": MergeStatus.WILL_MERGE,
            "comments": comments,
            "round": FixRound(id="T1.01-r1", comments=ids, gate=RoundGate.PUSHING) if ids else None,
            "read-at": datetime(2026, 12, 1, tzinfo=UTC),
        }
    )


def a_host(*comment_ids: str) -> AnswerHost:
    host = AnswerHost()
    for comment_id in comment_ids:
        host.add(NUMBER, comment_id, BODY)
    return host


def outcomes(watch: PullRequestWatch) -> List[CommentOutcome]:
    return [comment.outcome for comment in watch.comments]


class TestRoundAnswers:
    def test_the_body_holds_the_marker_and_the_commit(self) -> None:
        body = RoundAnswers(a_host(), CATALOG).body(SHA)

        assert body == f"{CATALOG.own_marker} Fixed in {SHA}: the tests and the QA fleet passed."

    def test_each_pushed_comment_gets_one_reply_with_its_commit_and_no_comment_text(self) -> None:
        host = a_host("c1", "c2")
        answers = RoundAnswers(host, CATALOG)
        watch = a_watch([a_comment("c1"), a_comment("c2", fix_sha=OTHER_SHA)])

        answered = asyncio.run(answers.answer(watch))

        assert [(reply.thread, reply.body) for reply in host.replies(NUMBER)] == [
            ("thread-c1", answers.body(SHA)),
            ("thread-c2", answers.body(OTHER_SHA)),
        ]
        assert all(BODY not in reply.body for reply in host.replies(NUMBER))
        assert outcomes(answered) == [CommentOutcome.ANSWERED, CommentOutcome.ANSWERED]

    @pytest.mark.parametrize("outcome", [CommentOutcome.FIXED, CommentOutcome.REPORTED, CommentOutcome.ANSWERED])
    def test_a_comment_that_is_not_pushed_gets_no_reply(self, outcome: CommentOutcome) -> None:
        host = a_host("c1")

        answered = asyncio.run(RoundAnswers(host, CATALOG).answer(a_watch([a_comment("c1", outcome)])))

        assert host.replies(NUMBER) == []
        assert outcomes(answered) == [outcome]

    def test_a_pushed_comment_outside_the_round_gets_no_reply(self) -> None:
        host = a_host("c1", "c2")
        watch = a_watch([a_comment("c1"), a_comment("c2")], in_round=["c1"])

        answered = asyncio.run(RoundAnswers(host, CATALOG).answer(watch))

        assert [reply.thread for reply in host.replies(NUMBER)] == ["thread-c1"]
        assert outcomes(answered) == [CommentOutcome.ANSWERED, CommentOutcome.PUSHED]

    def test_a_watch_with_no_round_is_returned_unchanged(self) -> None:
        host = a_host("c1")
        watch = a_watch([a_comment("c1")], in_round=[])

        answered = asyncio.run(RoundAnswers(host, CATALOG).answer(watch))

        assert answered == watch
        assert host.replies(NUMBER) == []

    def test_an_answer_already_in_the_thread_is_not_posted_again(self) -> None:
        host = a_host("c1")
        answers = RoundAnswers(host, CATALOG)
        host.add(NUMBER, "earlier", answers.body(SHA), thread="thread-c1")

        answered = asyncio.run(answers.answer(a_watch([a_comment("c1")])))

        assert "reply_to_comment" not in host.operations()
        assert outcomes(answered) == [CommentOutcome.ANSWERED]

    def test_a_marker_in_another_thread_does_not_answer_the_comment(self) -> None:
        host = a_host("c1")
        answers = RoundAnswers(host, CATALOG)
        host.add(NUMBER, "elsewhere", answers.body(SHA), thread="thread-other")

        asyncio.run(answers.answer(a_watch([a_comment("c1")])))

        assert [reply.thread for reply in host.replies(NUMBER)] == ["thread-c1"]

    @pytest.mark.parametrize("use_returned", [True, False], ids=["answered-watch", "outcome-not-stored"])
    def test_a_second_call_posts_nothing(self, use_returned: bool) -> None:
        host = a_host("c1")
        answers = RoundAnswers(host, CATALOG)
        watch = a_watch([a_comment("c1")])
        first = asyncio.run(answers.answer(watch))

        second = asyncio.run(answers.answer(first if use_returned else watch))

        assert len(host.replies(NUMBER)) == 1
        assert outcomes(second) == [CommentOutcome.ANSWERED]

    @pytest.mark.parametrize("degraded", [True, False], ids=["degradation", "host-error"])
    def test_a_failing_reply_leaves_the_comment_pushed_and_the_next_call_posts_it_once(
        self, degraded: bool, caplog: pytest.LogCaptureFixture
    ) -> None:
        host = a_host("c1", "c2")
        host.fail_reply("c1", degraded)
        answers = RoundAnswers(host, CATALOG)

        with caplog.at_level(logging.WARNING):
            first = asyncio.run(answers.answer(a_watch([a_comment("c1"), a_comment("c2")])))

        assert outcomes(first) == [CommentOutcome.PUSHED, CommentOutcome.ANSWERED]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

        host.failing.clear()
        second = asyncio.run(answers.answer(first))

        assert [reply.thread for reply in host.replies(NUMBER)] == ["thread-c2", "thread-c1"]
        assert outcomes(second) == [CommentOutcome.ANSWERED, CommentOutcome.ANSWERED]

    def test_comments_that_cannot_be_read_stay_pushed_and_get_no_reply(self) -> None:
        host = a_host("c1")
        host.degraded = True

        answered = asyncio.run(RoundAnswers(host, CATALOG).answer(a_watch([a_comment("c1")])))

        assert host.replies(NUMBER) == []
        assert outcomes(answered) == [CommentOutcome.PUSHED]

    def test_no_thread_is_resolved_and_nothing_else_is_written_to_the_host(self) -> None:
        host = a_host("c1")

        asyncio.run(RoundAnswers(host, CATALOG).answer(a_watch([a_comment("c1")])))

        assert set(host.operations()) == {"review_comments", "reply_to_comment"}
