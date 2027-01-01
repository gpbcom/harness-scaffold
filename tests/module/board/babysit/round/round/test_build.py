from __future__ import annotations

from pathlib import Path

from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, RoundGate
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.module.board.babysit.round.round import FixRounds
from tests.module.board.babysit.round.round.fake.build import BuildRecorder
from tests.module.board.babysit.round.round.fake.gates import GatesRecorder
from tests.module.board.babysit.round.round.fake.push import PushRecorder
from tests.module.board.babysit.round.round.fake.qa import QaRecorder
from tests.module.board.babysit.round.round.helpers import TICKET, a_watch, advance, store, stored


class TestRoundBuild:
    RUN_ID = "r1-0123456789ab-a1"
    FINGERPRINT = "bug-0123456789abcdef"

    def test_a_build_that_fails_stops_the_round_with_its_message(
        self, root: Path, rounds: FixRounds, build: BuildRecorder, qa: QaRecorder, pusher: PushRecorder
    ) -> None:
        build.message = "The done check of T1.01 failed."
        store(root, a_watch(RoundGate.RUNNING))

        lines = advance(rounds, root)

        watch = stored(root)
        assert watch.round is not None
        assert (watch.round.gate, watch.round.reason) == (RoundGate.STOPPED, build.message)
        assert [comment.outcome for comment in watch.comments] == [CommentOutcome.REPORTED] * 2
        assert FixRounds.STOPPED_LINE.format(number=7, reason=build.message) in lines
        assert (qa.calls, pusher.calls) == ([], [])

    def test_a_diff_past_the_bounds_is_reported_as_not_simple(
        self, root: Path, rounds: FixRounds, build: BuildRecorder, qa: QaRecorder, pusher: PushRecorder
    ) -> None:
        build.lines = 30
        store(root, a_watch(RoundGate.RUNNING))

        advance(rounds, root)

        watch = stored(root)
        assert [(comment.verdict, comment.outcome) for comment in watch.comments] == [
            (CommentVerdict.NOT_SIMPLE, CommentOutcome.REPORTED)
        ] * 2
        assert watch.round is not None
        assert watch.round.gate is RoundGate.STOPPED
        assert (qa.calls, pusher.calls) == ([], [])

    def test_a_diff_within_the_bounds_is_fixed_and_goes_to_the_qa_fleet(
        self, root: Path, rounds: FixRounds, qa: QaRecorder
    ) -> None:
        store(root, a_watch(RoundGate.RUNNING))

        advance(rounds, root)

        assert qa.calls == [TICKET]
        assert [comment.outcome for comment in stored(root).comments] == [CommentOutcome.FIXED] * 2

    def test_tests_past_the_line_bound_do_not_count_against_a_fix_within_it(
        self, root: Path, rounds: FixRounds, build: BuildRecorder, qa: QaRecorder
    ) -> None:
        build.test_lines = 30
        store(root, a_watch(RoundGate.RUNNING))

        advance(rounds, root)

        assert qa.calls == [TICKET]
        assert [comment.outcome for comment in stored(root).comments] == [CommentOutcome.FIXED] * 2

    def test_a_verdict_that_does_not_pass_stops_the_round_with_no_push(
        self, root: Path, rounds: FixRounds, qa: QaRecorder, pusher: PushRecorder, gates: GatesRecorder
    ) -> None:
        qa.result = CommitVerdict.model_validate(
            {
                "commit": "a" * 40,
                "passed": False,
                "reason": "new-finding",
                "release_status": "pass-with-findings",
                "run_id": self.RUN_ID,
                "new_fingerprints": [self.FINGERPRINT],
            }
        )
        store(root, a_watch(RoundGate.QA_FLEET, outcome=CommentOutcome.FIXED))

        advance(rounds, root)

        opened = stored(root).round
        assert opened is not None
        assert opened.reason is not None
        assert (opened.gate, opened.qa_run) == (RoundGate.STOPPED, self.RUN_ID)
        for part in ("new-finding", self.RUN_ID, self.FINGERPRINT):
            assert part in opened.reason
        assert pusher.calls == []
        assert gates.named("await_review") == []

    def test_a_fleet_that_is_not_set_up_reports_that_it_is_needed(
        self, root: Path, rounds: FixRounds, qa: QaRecorder, pusher: PushRecorder
    ) -> None:
        qa.result = CommitVerdict.model_validate({"commit": "a" * 40, "passed": False, "reason": "not-set-up"})
        store(root, a_watch(RoundGate.QA_FLEET, outcome=CommentOutcome.FIXED))

        lines = advance(rounds, root)

        opened = stored(root).round
        assert opened is not None
        assert (opened.gate, opened.reason) == (RoundGate.STOPPED, FixRounds.QA_NEEDED)
        assert FixRounds.STOPPED_LINE.format(number=7, reason=FixRounds.QA_NEEDED) in lines
        assert pusher.calls == []
