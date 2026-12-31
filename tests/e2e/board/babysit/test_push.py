from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.board.watch.enums import CommentOutcome, RoundGate
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from tests.e2e.board.babysit.fake.host import RecordingHost
from tests.e2e.board.babysit.fake.push import BarePush
from tests.e2e.board.babysit.helpers import (
    a_first_pull,
    answered,
    approve_plan,
    approve_push,
    comments_of,
    gate_of,
    outcomes,
    remote_head,
    settle,
    until,
    writes,
)
from tests.module.board.watch.watch.helpers import git


class TestPush:
    def _to_review(self, root: Path, run: Callable[[], ExitCode]) -> None:
        run()
        approve_plan(root)
        until(run, lambda: gate_of(root) is RoundGate.CODE_REVIEW)

    def test_an_approved_round_pushes_one_commit_of_both_fixes_and_answers_each_comment_once(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        pusher: BarePush,
        run: Callable[[], ExitCode],
    ) -> None:
        a_first_pull(host, heads)
        self._to_review(root, run)

        approve_push(root)
        until(run, lambda: answered(root))

        head = remote_head(root)
        first = heads["feature/T9.01"]
        assert git(root, "rev-parse", f"{head}^") == first
        assert git(root, "rev-list", "--count", f"develop..{head}") == "2"
        assert git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", head).splitlines() == [
            "src/app.py",
            "src/util.py",
            "tests/test_app.py",
            "tests/test_util.py",
        ]
        assert git(root, "show", f"{head}:src/util.py").endswith("name = 1")
        assert [comment.fix_sha for comment in comments_of(root)] == [head] * 2
        marker = BoardWatchCatalogSection().read().own_marker
        for comment_id in ("c1", "c2"):
            (answer,) = host.answers(1, comment_id)
            assert marker in answer.body
        assert len(pusher.commits) == 1

    def test_a_branch_that_moved_on_the_host_is_not_overwritten(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        pusher: BarePush,
        run: Callable[[], ExitCode],
        tmp_path: Path,
    ) -> None:
        a_first_pull(host, heads)
        self._to_review(root, run)
        clone = tmp_path / "other-person"
        git(tmp_path, "clone", "-q", "-b", "feature/T9.01", str(tmp_path / "remote.git"), str(clone))
        (clone / "README.md").write_text("# Someone else\n", encoding="utf-8")
        identity = ["-c", "user.name=Ben", "-c", "user.email=ben@example.com"]
        git(clone, *identity, "commit", "-q", "-a", "-m", "Another commit")
        git(clone, "push", "-q", "origin", "HEAD")
        moved = git(clone, "rev-parse", "HEAD")
        host.moves[1] = moved

        approve_push(root)
        until(run, lambda: "get_pull_request" in host.operations())

        assert remote_head(root) == moved
        assert pusher.commits == []
        assert writes(host) == []
        assert set(outcomes(root)).isdisjoint({CommentOutcome.PUSHED, CommentOutcome.ANSWERED})

    def test_a_pushed_round_run_again_pushes_and_answers_nothing_more(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        pusher: BarePush,
        run: Callable[[], ExitCode],
    ) -> None:
        a_first_pull(host, heads)
        self._to_review(root, run)
        approve_push(root)
        until(run, lambda: answered(root))
        head = remote_head(root)
        sent = writes(host)

        settle(run, 3)

        assert remote_head(root) == head
        assert writes(host) == sent
        assert len(pusher.commits) == 1
        assert gate_of(root) is None

    def test_an_answer_that_cannot_be_posted_is_posted_once_by_a_later_run(
        self,
        root: Path,
        heads: Dict[str, str],
        host: RecordingHost,
        pusher: BarePush,
        run: Callable[[], ExitCode],
    ) -> None:
        a_first_pull(host, heads)
        self._to_review(root, run)
        host.reply_down = True
        approve_push(root)

        until(run, lambda: outcomes(root) == [CommentOutcome.PUSHED] * 2)
        settle(run, 2)

        assert outcomes(root) == [CommentOutcome.PUSHED] * 2
        assert host.answers(1, "c1") == []

        host.reply_down = False
        until(run, lambda: answered(root))
        settle(run, 2)

        assert [len(host.answers(1, comment_id)) for comment_id in ("c1", "c2")] == [1, 1]
        assert len(pusher.commits) == 1
