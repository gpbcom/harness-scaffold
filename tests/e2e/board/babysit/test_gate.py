from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import Callable, Dict

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.board.watch.enums import CommentOutcome, GateDecision, RoundGate
from tests.e2e.board.babysit.fake.agent import AgentBuild
from tests.e2e.board.babysit.fake.host import RecordingHost
from tests.e2e.board.babysit.fake.push import BarePush
from tests.e2e.board.babysit.fake.qa import ScriptedQa
from tests.e2e.board.babysit.helpers import (
    NOW,
    ScriptedApproval,
    a_babysit,
    a_first_pull,
    a_second_pull,
    answered,
    approve_plan,
    babysit,
    gate_of,
    outcomes,
    remote_head,
    settle,
    the_plan,
    until,
    worktrees,
    writes,
)
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.helpers import a_comment, a_pull, serve


class TestGate:
    def test_a_plan_not_approved_builds_nothing_and_writes_nothing_to_the_host(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        build: AgentBuild,
        qa: ScriptedQa,
        run: Callable[[], ExitCode],
    ) -> None:
        a_first_pull(host, heads)

        settle(run, 3)

        assert gate_of(root) is RoundGate.PLAN_APPROVAL
        assert not the_plan(root).approved()
        assert build.built == []
        assert qa.asked == []
        assert len(worktrees(root)) == 1
        assert writes(host) == []

    def test_a_push_not_approved_leaves_the_ticket_awaiting_its_code_review(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        pusher: BarePush,
        run: Callable[[], ExitCode],
    ) -> None:
        a_first_pull(host, heads)
        run()
        approve_plan(root)
        until(run, lambda: gate_of(root) is RoundGate.CODE_REVIEW)

        settle(run, 3)

        assert gate_of(root) is RoundGate.CODE_REVIEW
        plan = the_plan(root)
        assert plan.push_awaiting_line() in plan.path.read_text(encoding="utf-8").splitlines()
        assert pusher.commits == []
        assert remote_head(root) == heads["feature/T9.01"]
        assert writes(host) == []

    @pytest.mark.parametrize("gate", [RoundGate.PLAN_APPROVAL, RoundGate.CODE_REVIEW])
    def test_a_declined_gate_pushes_nothing_and_offers_the_comments_again_only_once_they_change(
        self,
        gate: RoundGate,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        classifier: ScriptedClassifier,
        build: AgentBuild,
        qa: ScriptedQa,
        pusher: BarePush,
        approval: ScriptedApproval,
        run: Callable[[], ExitCode],
    ) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"))
        approval.decisions[(RoundGate.PLAN_APPROVAL, 1)] = GateDecision.APPROVED
        approval.decisions[(gate, 1)] = GateDecision.DECLINED

        until(run, lambda: outcomes(root) == [CommentOutcome.DECLINED])
        built = len(build.built)
        settle(run, 3)

        assert outcomes(root) == [CommentOutcome.DECLINED]
        assert gate_of(root) is None
        assert len(build.built) == built
        assert pusher.commits == []
        assert remote_head(root) == heads["feature/T9.01"]
        assert writes(host) == []

        approval.decisions.clear()
        later = NOW + timedelta(hours=2)
        serve(host, a_pull(1, heads), a_comment("c1", "Rename it to total.", at=later, edited=True))
        babysit(a_babysit(root, host, classifier, build, qa, pusher, approval, now=later))

        assert gate_of(root) is RoundGate.PLAN_APPROVAL
        assert outcomes(root) == [CommentOutcome.PLANNED]

    def test_one_answer_each_approves_the_plans_then_the_pushes_of_several_pull_requests(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        pusher: BarePush,
        approval: ScriptedApproval,
        run: Callable[[], ExitCode],
    ) -> None:
        a_first_pull(host, heads)
        a_second_pull(host, heads)
        for number in (1, 2):
            approval.decisions[(RoundGate.PLAN_APPROVAL, number)] = GateDecision.APPROVED
            approval.decisions[(RoundGate.CODE_REVIEW, number)] = GateDecision.APPROVED

        until(run, lambda: answered(root, 1) and answered(root, 2))

        for gate in (RoundGate.PLAN_APPROVAL, RoundGate.CODE_REVIEW):
            assert [sorted(numbers) for asked, numbers in approval.asks if asked is gate] == [[1, 2]]
        assert sorted(ticket for ticket, _, _ in pusher.commits) == ["T9.01", "T9.02"]

    def test_answers_given_one_by_one_apply_to_their_own_pull_request(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        build: AgentBuild,
        approval: ScriptedApproval,
        run: Callable[[], ExitCode],
    ) -> None:
        a_first_pull(host, heads)
        a_second_pull(host, heads)
        approval.decisions[(RoundGate.PLAN_APPROVAL, 1)] = GateDecision.APPROVED
        approval.decisions[(RoundGate.PLAN_APPROVAL, 2)] = GateDecision.DECLINED

        until(run, lambda: gate_of(root, 1) is RoundGate.CODE_REVIEW)

        assert outcomes(root, 2) == [CommentOutcome.DECLINED]
        assert gate_of(root, 2) is None
        assert set(build.built) == {"T9.01"}
        assert writes(host) == []
