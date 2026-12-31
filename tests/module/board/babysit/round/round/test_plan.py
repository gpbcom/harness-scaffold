from __future__ import annotations

from pathlib import Path

from hscaffold.model.module.board.watch.enums import CommentOutcome, GateDecision, RoundGate
from hscaffold.module.board.babysit.round.round import FixRounds
from tests.module.board.babysit.round.round.fake.approval import ApprovalRecorder
from tests.module.board.babysit.round.round.fake.build import BuildRecorder
from tests.module.board.babysit.round.round.fake.gates import GatesRecorder
from tests.module.board.babysit.round.round.helpers import (
    OTHER_TICKET,
    TICKET,
    a_watch,
    advance,
    store,
    stored,
)


class TestRoundPlan:
    def test_a_plan_that_is_not_approved_waits_and_nothing_is_built(
        self, root: Path, rounds: FixRounds, gates: GatesRecorder, build: BuildRecorder, approval: ApprovalRecorder
    ) -> None:
        store(root, a_watch())

        advance(rounds, root)

        watch = stored(root)
        assert watch.round is not None
        assert watch.round.gate is RoundGate.PLAN_APPROVAL
        assert [comment.outcome for comment in watch.comments] == [CommentOutcome.PLANNED] * 2
        assert approval.calls == [(RoundGate.PLAN_APPROVAL, [7])]
        assert gates.named("approve_plan") == []
        assert build.calls == []

    def test_a_declined_plan_declines_the_comments_and_clears_the_round(
        self, root: Path, rounds: FixRounds, build: BuildRecorder, approval: ApprovalRecorder
    ) -> None:
        approval.decisions[RoundGate.PLAN_APPROVAL] = GateDecision.DECLINED
        store(root, a_watch())

        advance(rounds, root)

        watch = stored(root)
        assert watch.round is None
        assert [(comment.outcome, comment.reason) for comment in watch.comments] == [
            (CommentOutcome.DECLINED, FixRounds.DECLINED)
        ] * 2
        assert build.calls == []

    def test_an_answer_of_yes_records_the_approval_and_runs_the_fix(
        self, root: Path, rounds: FixRounds, gates: GatesRecorder, build: BuildRecorder, approval: ApprovalRecorder
    ) -> None:
        approval.decisions[RoundGate.PLAN_APPROVAL] = GateDecision.APPROVED
        store(root, a_watch())

        advance(rounds, root)

        assert gates.named("approve_plan") == [TICKET]
        assert build.calls == [TICKET]

    def test_a_plan_approved_with_tickets_approve_runs_without_asking_for_it(
        self, root: Path, rounds: FixRounds, gates: GatesRecorder, build: BuildRecorder, approval: ApprovalRecorder
    ) -> None:
        gates.plan_is_approved = True
        store(root, a_watch())

        advance(rounds, root)

        assert build.calls == [TICKET]
        assert RoundGate.PLAN_APPROVAL not in [gate for gate, _ in approval.calls]
        watch = stored(root)
        assert watch.round is not None
        assert watch.round.gate is not RoundGate.PLAN_APPROVAL

    def test_several_watches_are_asked_about_in_one_question(
        self, root: Path, rounds: FixRounds, approval: ApprovalRecorder
    ) -> None:
        store(root, a_watch(), a_watch(number=8, ticket=OTHER_TICKET))

        advance(rounds, root)

        assert approval.calls == [(RoundGate.PLAN_APPROVAL, [7, 8])]
