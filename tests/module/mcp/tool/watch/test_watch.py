from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import MergeStatus
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.board.watch.watch import BoardWatch
from hscaffold.module.mcp.tool.watch.watch import PullRequestWatchTool
from tests.module.board.watch.watch.fake.host import WatchHost
from tests.module.board.watch.watch.fake.lookup import HostLookup
from tests.module.board.watch.watch.helpers import a_comment, a_project, a_pull, serve
from tests.module.mcp.tool.watch.counting_classifier import CountingClassifier
from tests.module.mcp.tool.watch.spy_board import SpyBoard
from tests.module.mcp.tool.watch.stand_in_lookup import StandInLookup

BODY = "Sentinel comment body that no answer may hold."


class TestPullRequestWatchTool:
    def _a_watch(self, number: int, title: str, comment: Optional[str] = None) -> PullRequestWatch:
        written = {"id": comment, "author": "ben-stone", "allowed": True, "body-sha": "a" * 64}
        return PullRequestWatch.model_validate(
            {
                "number": number,
                "url": f"https://host.example/pull/{number}",
                "title": title,
                "head": "feature/T9.01",
                "base": "develop",
                "draft": False,
                "automerge": True,
                "checks": CheckState.SUCCESS,
                "review": ReviewState.APPROVED,
                "merge": MergeStatus.WILL_MERGE,
                "comments": [WatchedComment.model_validate(written)] if comment else [],
                "read-at": datetime(2026, 12, 1, 12, 0, 0, tzinfo=UTC),
            }
        )

    def _on_github(self, root: Path) -> None:
        harness = root / "harness.yaml"
        text = harness.read_text(encoding="utf-8")
        harness.write_text(text.replace("host: plain", "host: github"), encoding="utf-8")

    def test_it_is_the_pull_request_watch_operation_and_answers_a_watch_table(self) -> None:
        assert PullRequestWatchTool.OPERATION is McpOperation.PULL_REQUEST_WATCH
        assert PullRequestWatchTool.OUTPUT_MODEL is WatchTable

    def test_the_watches_come_back_as_last_written_with_no_host_call(
        self, roots: ScopeRoots, run_read_only: Callable
    ) -> None:
        self._on_github(roots.project)
        store = PullRequestWatchFile(roots.project)
        store.write(self._a_watch(42, "The first title"))
        store.write(self._a_watch(42, "The last title", comment="c1"))
        store.write(self._a_watch(7, "Another title"))
        lookup = StandInLookup()
        tool = PullRequestWatchTool(roots.project, board=BoardWatch(roots.project, lookup=lookup))

        table = run_read_only(tool.answer(McpToolArguments()))

        assert sorted(table.watches, key=lambda watch: watch.number) == [
            self._a_watch(7, "Another title"),
            self._a_watch(42, "The last title", comment="c1"),
        ]
        assert lookup.calls == []

    def test_without_a_given_board_it_reads_the_watches_of_its_root(
        self, roots: ScopeRoots, run_read_only: Callable
    ) -> None:
        PullRequestWatchFile(roots.project).write(self._a_watch(42, "The title"))

        table = run_read_only(PullRequestWatchTool(roots.project).answer(McpToolArguments()))

        assert table.watches == [self._a_watch(42, "The title")]

    @pytest.mark.parametrize(("refresh", "read_with"), [(None, False), (False, False), (True, True)])
    def test_the_board_is_read_afresh_only_when_refresh_is_true(
        self, roots: ScopeRoots, run_read_only: Callable, refresh: Optional[bool], read_with: bool
    ) -> None:
        table = WatchTable(closed=[3])
        board = SpyBoard(roots.project, table)
        tool = PullRequestWatchTool(roots.project, board=board)

        answer = run_read_only(tool.answer(McpToolArguments(refresh=refresh)))

        assert board.refreshes == [read_with]
        assert answer == table

    def test_a_refresh_holds_no_comment_body_and_writes_and_classifies_nothing(
        self, tmp_path: Path, run_read_only: Callable
    ) -> None:
        root, heads = a_project(tmp_path)
        PullRequestWatchFile(root).write(self._a_watch(1, "The title"))
        host = WatchHost()
        serve(host, a_pull(1, heads, check=CheckState.FAILURE), a_comment("c1", body=BODY))
        classifier = CountingClassifier(HarnessConfigFile().load(root / "harness.yaml"), root)
        board = BoardWatch(root, lookup=HostLookup(host), classifier=classifier)

        table = run_read_only(PullRequestWatchTool(root, board=board).answer(McpToolArguments(refresh=True)))

        assert [watch.checks for watch in table.watches] == [CheckState.FAILURE]
        assert "review_comments" in host.operations()
        assert BODY not in table.model_dump_json(by_alias=True)
        assert classifier.tasks == []
