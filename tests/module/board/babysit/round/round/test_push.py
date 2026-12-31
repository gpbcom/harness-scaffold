from __future__ import annotations

from pathlib import Path

from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.module.board.watch.enums import CommentOutcome, GateDecision, RoundGate
from hscaffold.module.board.babysit.exception import (
    SEBabysitBranchMoved,
    SEBabysitPullRequestClosed,
    SEBabysitPushFailed,
)
from hscaffold.module.board.babysit.round.round import FixRounds
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from tests.module.board.babysit.answer.stand_in_host import AnswerHost
from tests.module.board.babysit.round.round.fake.approval import ApprovalRecorder
from tests.module.board.babysit.round.round.fake.clean.recorder import WorktreesRecorder
from tests.module.board.babysit.round.round.fake.gates import GatesRecorder
from tests.module.board.babysit.round.round.fake.push import PushRecorder
from tests.module.board.babysit.round.round.helpers import (
    OTHER_TICKET,
    PATHS,
    ROUND,
    TICKET,
    a_watch,
    advance,
    store,
    stored,
)
from tests.module.board.watch.watch.fake.sink import RecordingSink


class TestRoundPushGate:
    def _at_review(self, root: Path) -> None:
        store(root, a_watch(RoundGate.CODE_REVIEW, outcome=CommentOutcome.FIXED))

    def test_a_passing_verdict_waits_for_the_code_review_with_no_push(
        self,
        root: Path,
        rounds: FixRounds,
        gates: GatesRecorder,
        pusher: PushRecorder,
        approval: ApprovalRecorder,
        sink: RecordingSink,
    ) -> None:
        store(root, a_watch(RoundGate.RUNNING))

        advance(rounds, root)

        opened = stored(root).round
        assert opened is not None
        assert (opened.gate, opened.qa_run) == (RoundGate.CODE_REVIEW, "r1-0123456789ab-a1")
        assert gates.named("await_review") == [TICKET]
        assert approval.calls == [(RoundGate.CODE_REVIEW, [7])]
        assert sink.events() == [NotifyEvent.FIX_TO_REVIEW]
        assert pusher.calls == []

    def test_an_approved_push_is_made_once_then_answered_and_the_round_cleared(
        self,
        root: Path,
        rounds: FixRounds,
        gates: GatesRecorder,
        pusher: PushRecorder,
        host: AnswerHost,
        sink: RecordingSink,
    ) -> None:
        gates.push_is_approved = True
        self._at_review(root)

        advance(rounds, root)

        watch = stored(root)
        assert pusher.calls == [(7, TICKET, ROUND, PATHS)]
        assert [(comment.outcome, comment.fix_sha) for comment in watch.comments] == [
            (CommentOutcome.ANSWERED, PushRecorder.COMMIT)
        ] * 2
        assert watch.round is None
        assert len(host.replies(7)) == 2
        assert NotifyEvent.FIX_PUSHED in sink.events()

    def test_an_answer_of_yes_at_the_code_review_pushes(
        self, root: Path, rounds: FixRounds, pusher: PushRecorder, approval: ApprovalRecorder
    ) -> None:
        approval.decisions[RoundGate.CODE_REVIEW] = GateDecision.APPROVED
        self._at_review(root)

        advance(rounds, root)

        assert len(pusher.calls) == 1
        assert stored(root).round is None

    def test_a_declined_code_review_declines_the_comments_with_no_push(
        self, root: Path, rounds: FixRounds, pusher: PushRecorder, approval: ApprovalRecorder
    ) -> None:
        approval.decisions[RoundGate.CODE_REVIEW] = GateDecision.DECLINED
        self._at_review(root)

        advance(rounds, root)

        watch = stored(root)
        assert watch.round is None
        assert [comment.outcome for comment in watch.comments] == [CommentOutcome.DECLINED] * 2
        assert pusher.calls == []

    def test_a_second_advance_makes_no_push_and_no_answer(
        self, root: Path, rounds: FixRounds, gates: GatesRecorder, pusher: PushRecorder, host: AnswerHost
    ) -> None:
        gates.push_is_approved = True
        self._at_review(root)
        advance(rounds, root)

        advance(rounds, root)

        assert len(pusher.calls) == 1
        assert len(host.replies(7)) == 2

    def test_a_pushed_comment_whose_answer_failed_is_answered_without_a_second_push(
        self, root: Path, rounds: FixRounds, gates: GatesRecorder, pusher: PushRecorder, host: AnswerHost
    ) -> None:
        gates.push_is_approved = True
        host.fail_reply("c1", degraded=True)
        self._at_review(root)
        advance(rounds, root)
        watch = stored(root)
        assert [comment.outcome for comment in watch.comments] == [CommentOutcome.PUSHED, CommentOutcome.ANSWERED]
        assert watch.comments[0].fix_sha == PushRecorder.COMMIT
        assert watch.round is not None

        host.failing.clear()
        advance(rounds, root)

        assert [comment.outcome for comment in stored(root).comments] == [CommentOutcome.ANSWERED] * 2
        assert stored(root).round is None
        assert len(pusher.calls) == 1
        assert len(host.replies(7)) == 2

    def test_a_branch_that_moved_sends_the_round_back_to_running(
        self, root: Path, rounds: FixRounds, gates: GatesRecorder, pusher: PushRecorder, host: AnswerHost
    ) -> None:
        gates.push_is_approved = True
        pusher.error = SEBabysitBranchMoved("The branch moved.", "Run babysit again.")
        self._at_review(root)

        advance(rounds, root)

        opened = stored(root).round
        assert opened is not None
        assert (opened.gate, opened.reason) == (RoundGate.RUNNING, FixRounds.MOVED)
        assert host.replies(7) == []

    def test_a_pull_request_that_closed_drops_the_round_and_its_watch(
        self,
        root: Path,
        rounds: FixRounds,
        gates: GatesRecorder,
        pusher: PushRecorder,
        worktrees: WorktreesRecorder,
    ) -> None:
        gates.push_is_approved = True
        pusher.error = SEBabysitPullRequestClosed("The pull request is closed.", "Nothing to do.")
        self._at_review(root)

        advance(rounds, root)

        assert PullRequestWatchFile(root).read(7) is None
        assert worktrees.calls == [TICKET]

    def test_a_push_that_failed_stays_pushing_with_its_reason(
        self,
        root: Path,
        rounds: FixRounds,
        gates: GatesRecorder,
        pusher: PushRecorder,
        host: AnswerHost,
    ) -> None:
        gates.push_is_approved = True
        pusher.error = SEBabysitPushFailed("The push was rejected.", "Try again.")
        self._at_review(root)

        advance(rounds, root)

        opened = stored(root).round
        assert opened is not None
        assert opened.reason is not None
        assert opened.gate is RoundGate.PUSHING
        assert "The push was rejected." in opened.reason
        assert host.replies(7) == []

    def test_several_reviews_are_asked_about_in_one_question(
        self, root: Path, rounds: FixRounds, approval: ApprovalRecorder
    ) -> None:
        self._at_review(root)
        store(root, a_watch(RoundGate.CODE_REVIEW, number=8, ticket=OTHER_TICKET, outcome=CommentOutcome.FIXED))

        advance(rounds, root)

        assert approval.calls == [(RoundGate.CODE_REVIEW, [7, 8])]
