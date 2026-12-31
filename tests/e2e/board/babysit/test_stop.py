from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, RoundGate
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.module.board.babysit.qa.fleet.fleet import FleetRoundQa
from hscaffold.module.board.babysit.round.round import FixRounds
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from tests.e2e.board.babysit.fake.agent import AgentBuild
from tests.e2e.board.babysit.fake.host import RecordingHost
from tests.e2e.board.babysit.fake.push import BarePush
from tests.e2e.board.babysit.fake.qa import ScriptedQa
from tests.e2e.board.babysit.helpers import (
    BASE,
    ScriptedApproval,
    a_babysit,
    a_first_pull,
    approve_plan,
    babysit,
    comments_of,
    gate_of,
    outcomes,
    remote_head,
    settle,
    the_plan,
    until,
    writes,
)
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier


class TestStop:
    def _assert_nothing_pushed(self, root: Path, heads: Dict[str, str], host: RecordingHost, pusher: BarePush) -> None:
        assert pusher.commits == []
        assert remote_head(root) == heads["feature/T9.01"]
        assert writes(host) == []
        assert the_plan(root).push() == "-"

    def test_a_project_with_no_qa_fleet_stops_before_the_push_question(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        classifier: ScriptedClassifier,
        build: AgentBuild,
        pusher: BarePush,
        approval: ScriptedApproval,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        def run() -> ExitCode:
            fleet = FleetRoundQa(root)
            return babysit(a_babysit(root, host, classifier, build, fleet, pusher, approval))

        a_first_pull(host, heads)
        run()
        approve_plan(root)

        settle(run)

        assert FixRounds.QA_NEEDED in capsys.readouterr().out
        assert RoundGate.CODE_REVIEW not in [gate for gate, _ in approval.asks]
        assert outcomes(root) == [CommentOutcome.REPORTED] * 2
        self._assert_nothing_pushed(root, heads, host, pusher)

    @pytest.mark.parametrize(
        "reason", [CommitVerdictReason.NEW_FINDING, CommitVerdictReason.BLOCKED, CommitVerdictReason.ABORTED]
    )
    def test_a_verdict_that_does_not_pass_pushes_nothing_and_reports_the_fleet_run(
        self,
        reason: CommitVerdictReason,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        qa: ScriptedQa,
        pusher: BarePush,
        run: Callable[[], ExitCode],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        qa.reason = reason
        a_first_pull(host, heads)
        run()
        approve_plan(root)

        settle(run)

        assert ScriptedQa.RUN_ID in capsys.readouterr().out
        assert outcomes(root) == [CommentOutcome.REPORTED] * 2
        self._assert_nothing_pushed(root, heads, host, pusher)

    def test_a_fix_past_the_line_bound_is_dropped_and_its_comments_are_not_simple(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        build: AgentBuild,
        qa: ScriptedQa,
        pusher: BarePush,
        run: Callable[[], ExitCode],
    ) -> None:
        long_fix = BASE["src/app.py"] + "".join(f"value_{index} = {index}\n" for index in range(30))
        build.writes["T9.01"] = {"src/app.py": long_fix, "src/util.py": BASE["src/util.py"]}
        a_first_pull(host, heads)
        run()
        approve_plan(root)

        settle(run)

        assert [comment.verdict for comment in comments_of(root)] == [CommentVerdict.NOT_SIMPLE] * 2
        assert outcomes(root) == [CommentOutcome.REPORTED] * 2
        assert qa.asked == []
        self._assert_nothing_pushed(root, heads, host, pusher)

    def test_a_fix_plan_that_fails_its_check_holds_the_round_with_the_check_message(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        build: AgentBuild,
        pusher: BarePush,
        run: Callable[[], ExitCode],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        path = the_plan(root).path
        text = path.read_text(encoding="utf-8")
        broken = text.replace('"K01"\n    ]', '"K99"\n    ]')
        assert broken != text
        path.write_text(broken, encoding="utf-8", newline="\n")
        a_first_pull(host, heads)

        settle(run, 2)

        assert "K99" in capsys.readouterr().out
        assert path.read_text(encoding="utf-8") == broken
        assert gate_of(root) is None
        assert build.built == []
        assert pusher.commits == []
        assert writes(host) == []

    def test_a_check_that_still_fails_stops_the_round_with_its_name(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        build: AgentBuild,
        qa: ScriptedQa,
        pusher: BarePush,
        run: Callable[[], ExitCode],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        build.failure = "The check ruff-format still fails after one retry."
        a_first_pull(host, heads)
        run()
        approve_plan(root)

        settle(run)

        assert "ruff-format" in capsys.readouterr().out
        assert outcomes(root) == [CommentOutcome.REPORTED] * 2
        assert qa.asked == []
        self._assert_nothing_pushed(root, heads, host, pusher)

    @pytest.mark.parametrize("state", [PullRequestState.MERGED, PullRequestState.CLOSED])
    def test_a_pull_request_merged_or_closed_during_a_round_drops_it_and_its_worktrees(
        self,
        state: PullRequestState,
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
        folder = WorktreeFolder(root, "T9.01")
        asyncio.run(folder.create("K03"))
        host.pulls[1] = host.pulls[1].model_copy(update={"state": state})

        run()

        assert PullRequestWatchFile(root).read(1) is None
        assert asyncio.run(folder.paths()) == []
        assert pusher.commits == []
        assert writes(host) == []
