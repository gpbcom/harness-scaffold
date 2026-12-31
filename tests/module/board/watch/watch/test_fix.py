from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.module.board.watch.classification.classification import CommentClassification
from hscaffold.model.module.board.watch.classification.enums import ClassifierReason, ClassifierVerdict
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, RoundGate
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.fake.host import WatchHost
from tests.module.board.watch.watch.fake.sink import RecordingSink
from tests.module.board.watch.watch.helpers import (
    HELD_CAUSE,
    LATER,
    NOW,
    HeldGate,
    a_board_watch,
    a_comment,
    a_pull,
    babysit,
    serve,
    the_watch,
)

ROUND_ID = f"T9.01-r{NOW:%Y%m%d%H%M%S}"


class TestFix:
    def test_two_simple_comments_start_one_round_at_the_plan_approval_with_one_notification(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"), a_comment("c2", "Add a full stop."))

        babysit(a_board_watch(root, host, classifier, sink))

        watch = the_watch(root, 1)
        assert watch.round is not None
        assert (watch.round.id, watch.round.gate) == (ROUND_ID, RoundGate.PLAN_APPROVAL)
        assert sorted(watch.round.comments) == ["c1", "c2"]
        assert [comment.outcome for comment in watch.comments] == [CommentOutcome.PLANNED] * 2
        assert sink.events() == [NotifyEvent.FIX_PLAN_TO_APPROVE]
        assert f"#1 {ROUND_ID} waits at plan-approval" in capsys.readouterr().out

    def test_the_same_round_again_starts_nothing_classifies_nothing_and_notifies_nothing(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
    ) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"), a_comment("c2"))
        babysit(a_board_watch(root, host, classifier, sink))
        first = the_watch(root, 1)

        babysit(a_board_watch(root, host, classifier, sink, now=LATER))

        second = the_watch(root, 1)
        assert second.round == first.round
        assert second.comments == first.comments
        assert sorted(classifier.classified()) == ["c1", "c2"]
        assert sink.events() == [NotifyEvent.FIX_PLAN_TO_APPROVE]

    def test_an_edited_comment_is_classified_again_as_a_new_one(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
    ) -> None:
        classifier.answers["c1"] = CommentClassification(
            verdict=ClassifierVerdict.NOT_SIMPLE, reason=ClassifierReason.QUESTION
        )
        serve(host, a_pull(1, heads), a_comment("c1", "Why this name?"))
        babysit(a_board_watch(root, host, classifier, sink))
        before = the_watch(root, 1).comment("c1")
        del classifier.answers["c1"]
        edited = a_comment("c1", "Rename it to name.", at=NOW + timedelta(hours=1), edited=True)
        serve(host, a_pull(1, heads), edited)

        babysit(a_board_watch(root, host, classifier, sink, now=LATER))

        watch = the_watch(root, 1)
        after = watch.comment("c1")
        assert before is not None
        assert after is not None
        assert after.body_sha != before.body_sha
        assert (after.verdict, after.outcome) == (CommentVerdict.SIMPLE, CommentOutcome.PLANNED)
        assert classifier.classified() == ["c1", "c1"]
        assert watch.round is not None

    def test_a_round_that_waits_gets_no_second_one(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
    ) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"))
        babysit(a_board_watch(root, host, classifier, sink))
        late = a_comment("c2", "Add a full stop.", at=NOW + timedelta(hours=1), edited=True)
        serve(host, a_pull(1, heads), a_comment("c1"), late)

        babysit(a_board_watch(root, host, classifier, sink, now=LATER))

        watch = the_watch(root, 1)
        added = watch.comment("c2")
        assert watch.round is not None
        assert (watch.round.id, watch.round.comments) == (ROUND_ID, ["c1"])
        assert added is not None
        assert added.outcome != CommentOutcome.PLANNED
        assert sink.events().count(NotifyEvent.FIX_PLAN_TO_APPROVE) == 1

    def test_a_round_the_start_rule_holds_is_listed_and_its_comments_stay_pending(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"))

        babysit(a_board_watch(root, host, classifier, sink, gate=HeldGate()))

        watch = the_watch(root, 1)
        comment = watch.comment("c1")
        assert watch.round is None
        assert comment is not None
        assert comment.outcome == CommentOutcome.PENDING
        assert HELD_CAUSE in capsys.readouterr().out
        assert NotifyEvent.FIX_PLAN_TO_APPROVE not in sink.events()
