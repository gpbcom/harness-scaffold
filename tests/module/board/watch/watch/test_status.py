from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.extension.adapter.git.enums import CheckState, PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostRateLimitedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.enums import CommentOutcome, MergeStatus
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.fake.host import WatchHost
from tests.module.board.watch.watch.fake.sink import RecordingSink
from tests.module.board.watch.watch.helpers import (
    LATER,
    NOW,
    a_board_watch,
    a_comment,
    a_pull,
    babysit,
    git,
    lines_of,
    sentence,
    serve,
    the_watch,
    watch_files,
)

READS = {"list_pull_requests", "get_pull_request", "review_comments"}


class TestStatus:
    def _three(self, host: WatchHost, heads: Dict[str, str]) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"))
        serve(host, a_pull(2, heads, head="feature/T9.02", check=CheckState.FAILURE), a_comment("c2"))
        serve(host, a_pull(3, heads, head="feature/cleanup", check=CheckState.PENDING))

    def test_the_status_shows_each_pull_request_with_its_checks_review_and_merge(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
    ) -> None:
        self._three(host, heads)

        table = asyncio.run(a_board_watch(root, host, classifier, sink).read(refresh=True))

        assert [watch.number for watch in table.watches] == [1, 2, 3]
        assert [watch.ticket for watch in table.watches] == ["T9.01", "T9.02", None]
        assert [watch.checks for watch in table.watches] == [CheckState.SUCCESS, CheckState.FAILURE, CheckState.PENDING]
        assert [watch.review for watch in table.watches] == [ReviewState.APPROVED] * 3
        assert [watch.merge for watch in table.watches] == [
            MergeStatus.WILL_MERGE,
            MergeStatus.WAITS_FOR_CHECKS,
            MergeStatus.WAITS_FOR_CHECKS,
        ]
        assert set(host.operations()) <= READS
        assert watch_files(root) == {}
        assert classifier.briefs == []
        assert sink.delivered == []

    def test_board_watch_prints_the_table_and_changes_no_watch(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        self._three(host, heads)
        babysit(a_board_watch(root, host, classifier, sink))
        written, briefs = watch_files(root), list(classifier.briefs)
        serve(host, a_pull(1, heads, check=CheckState.FAILURE), a_comment("c1"), a_comment("c9"))
        capsys.readouterr()
        host.calls.clear()

        code = asyncio.run(a_board_watch(root, host, classifier, sink, now=LATER).watch())
        output = capsys.readouterr().out

        assert code == ExitCode.SUCCESS
        assert watch_files(root) == written
        assert classifier.briefs == briefs
        assert set(host.operations()) <= READS
        first = lines_of(output, "#1")[0]
        assert "T9.01" in first
        assert "failure" in first
        assert "waits-for-checks" in first
        assert "T9.02" in lines_of(output, "#2")[0]
        assert "pending" in lines_of(output, "#3")[0]

    def test_board_watch_prints_the_table_as_json_when_asked(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        self._three(host, heads)

        code = asyncio.run(a_board_watch(root, host, classifier, sink).watch(as_json=True))

        assert code == ExitCode.SUCCESS
        assert [watch["number"] for watch in json.loads(capsys.readouterr().out)["watches"]] == [1, 2, 3]

    def test_the_last_written_watches_are_read_without_calling_the_host(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
    ) -> None:
        self._three(host, heads)
        babysit(a_board_watch(root, host, classifier, sink))
        host.calls.clear()

        table = asyncio.run(a_board_watch(root, host, classifier, sink, now=LATER).read())

        assert host.calls == []
        assert [watch.number for watch in table.watches] == [1, 2, 3]
        assert [watch.read_at for watch in table.watches] == [NOW] * 3

    @pytest.mark.parametrize(
        ("head", "draft", "reason"),
        [
            ("feature/T9.02", False, WatchReason.NOT_THE_PERSONS_TICKET),
            ("feature/T9.01", True, WatchReason.DRAFT),
            ("feature/cleanup", False, WatchReason.NO_TICKET),
        ],
    )
    def test_a_pull_request_that_does_not_qualify_is_shown_and_never_fixed(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
        head: str,
        draft: bool,
        reason: WatchReason,
    ) -> None:
        serve(host, a_pull(1, heads, head=head, draft=draft), a_comment("c1"))

        code = babysit(a_board_watch(root, host, classifier, sink))

        watch = the_watch(root, 1)
        comment = watch.comment("c1")
        assert code == ExitCode.SUCCESS
        assert comment is not None
        assert (comment.verdict, comment.outcome) == (None, CommentOutcome.PENDING)
        assert comment.reason == sentence(reason)
        assert watch.round is None
        assert classifier.briefs == []
        assert lines_of(capsys.readouterr().out, "#1")
        assert NotifyEvent.FIX_PLAN_TO_APPROVE not in sink.events()

    @pytest.mark.parametrize("failure", ["unreachable", "rate-limited", "degraded"])
    def test_an_unreachable_host_changes_no_watch_and_shows_the_last_read_times(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
        failure: str,
    ) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"))
        babysit(a_board_watch(root, host, classifier, sink))
        written = watch_files(root)
        sink.delivered.clear()
        capsys.readouterr()
        if failure == "degraded":
            host.degraded = True
        else:
            kind = SEGitHostUnreachableError if failure == "unreachable" else SEGitHostRateLimitedError
            host.error = kind("fake", "list_pull_requests", "The host does not answer.", "Try again.")

        code = babysit(a_board_watch(root, host, classifier, sink, now=LATER))

        assert code == ExitCode.FAILURE
        assert watch_files(root) == written
        assert "2026-12-01T12:00:00" in capsys.readouterr().out
        assert len(sink.delivered) == 1

    @pytest.mark.parametrize("command", ["babysit", "watch"])
    def test_plain_git_says_there_is_no_pull_request_and_calls_no_host(
        self,
        root: Path,
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
        command: str,
    ) -> None:
        harness = root / "harness.yaml"
        harness.write_text(harness.read_text(encoding="utf-8").replace("host: github", "host: plain"), encoding="utf-8")
        board = a_board_watch(root, host, classifier, sink)

        code = asyncio.run(board.babysit() if command == "babysit" else board.watch())
        output = [line for line in capsys.readouterr().out.splitlines() if line.strip()]

        assert code == ExitCode.SUCCESS
        assert len(output) == 1
        assert "pull request" in output[0].lower()
        assert host.calls == []

    def test_a_refused_credential_is_named_and_its_value_never_shown(
        self,
        root: Path,
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
        token: str,
    ) -> None:
        monkeypatch.setenv("GITHUB_TOKEN", token)
        host.error = SEGitHostUnauthorizedError(
            "fake", "list_pull_requests", "The credential GITHUB_TOKEN is missing.", "Create it."
        )

        code = babysit(a_board_watch(root, host, classifier, sink))
        captured = capsys.readouterr()

        assert code == ExitCode.FAILURE
        assert "GITHUB_TOKEN" in captured.out + captured.err
        assert token not in captured.out + captured.err
        assert watch_files(root) == {}

    def test_a_broken_watch_file_is_set_aside_listed_and_read_again(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"))
        path = PullRequestWatchFile(root).path(1)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{not json", encoding="utf-8")

        code = babysit(a_board_watch(root, host, classifier, sink))

        assert code == ExitCode.SUCCESS
        assert "1.json" in capsys.readouterr().out
        assert path.with_name("1.json.set-aside").read_text(encoding="utf-8") == "{not json"
        assert the_watch(root, 1).number == 1

    def test_a_merged_pull_request_has_its_watch_removed_and_is_listed_once(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        serve(host, a_pull(1, heads))
        serve(host, a_pull(2, heads, head="feature/T9.02"))
        babysit(a_board_watch(root, host, classifier, sink))
        host.pulls[2] = host.pulls[2].model_copy(update={"state": PullRequestState.MERGED})
        capsys.readouterr()

        babysit(a_board_watch(root, host, classifier, sink, now=LATER))
        second = capsys.readouterr().out
        babysit(a_board_watch(root, host, classifier, sink, now=LATER))
        third = capsys.readouterr().out

        assert "#2 merged or closed" in second
        assert "merged or closed" not in third
        assert PullRequestWatchFile(root).numbers() == [1]
        assert git(root, "status", "--porcelain") == ""
