"""A finish whose only conflicts with develop are READMEs gets their merge, then finishes once they are named (L-139).

On 2026-12-21, ``/ticket-run T8.03``, its push approved, reached Finish, and ``ticket_tree.py finish`` refused:
develop and the running tickets both changed ``src/hscaffold/model/module/qa/README.md`` and
``src/hscaffold/module/qa/README.md``. The rebuild on ``origin/develop`` that finish runs first never took
``--mark-readmes`` (L-126), so nothing was committed or pushed and the person merged the READMEs by hand.

A README named ``--resolved`` whose copy drops a line ``develop`` added is refused, with nothing committed (L-146).
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from tests.harness.ticket_tree.helpers import SHARED_BRANCH, commit_count, git, run, state_path
from tests.harness.ticket_tree.readme.helpers import (
    DEVELOP_README,
    HARNESS_FIX,
    MERGED_README,
    README,
    TICKET_README,
    develop_moves,
    ticket_ready_to_finish,
)

README_CONFLICT = 3
DEVELOPS_ROW = "| status-line | REQ-6 |"


class TestFinishReadmes:
    def test_a_readme_both_changed_gets_its_merge_and_nothing_is_committed(self, tmp_path: Path) -> None:
        main = ticket_ready_to_finish(tmp_path)
        head = git(main, "rev-parse", "HEAD")
        count = commit_count(main, SHARED_BRANCH)
        develop_moves(tmp_path, {README: DEVELOP_README})
        result = run(main, "finish", "--no-pull-request", "--mark-readmes")
        assert result.returncode == README_CONFLICT, result.stderr
        printed = json.loads(result.stdout)
        assert printed["readmes"] == [README]
        assert printed["committed"] is False
        assert f"finish --mark-readmes --ticket T9.01 --resolved {README}" in result.stderr
        assert git(main, "rev-parse", "HEAD") == head
        assert commit_count(main, SHARED_BRANCH) == count
        assert state_path(main, "T9.01").exists()
        marked = (main / README).read_text(encoding="utf-8")
        assert "<<<<<<< ticket\n" in marked
        assert ">>>>>>> develop\n" in marked
        assert not (main / HARNESS_FIX).exists()

    def test_once_merged_and_named_resolved_the_ticket_finishes_on_develop(self, tmp_path: Path) -> None:
        main = ticket_ready_to_finish(tmp_path)
        target = develop_moves(tmp_path, {README: DEVELOP_README})
        assert run(main, "finish", "--no-pull-request", "--mark-readmes").returncode == README_CONFLICT
        (main / README).write_text(MERGED_README, encoding="utf-8")
        result = run(main, "finish", "--no-pull-request", "--mark-readmes", "--resolved", README)
        assert result.returncode == 0, result.stderr
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == target
        assert git(main, "show", f"{SHARED_BRANCH}:{README}") + "\n" == MERGED_README
        assert git(tmp_path / "remote.git", "rev-parse", SHARED_BRANCH) == git(main, "rev-parse", SHARED_BRANCH)
        assert (main / HARNESS_FIX).read_text(encoding="utf-8") == "fixed\n"
        assert not state_path(main, "T9.01").exists()

    def test_without_the_option_a_readme_conflict_still_stops_the_finish(self, tmp_path: Path) -> None:
        main = ticket_ready_to_finish(tmp_path)
        head = git(main, "rev-parse", "HEAD")
        develop_moves(tmp_path, {README: DEVELOP_README})
        result = run(main, "finish", "--no-pull-request")
        assert result.returncode == 1
        assert README in result.stderr
        assert git(main, "rev-parse", "HEAD") == head
        assert (main / README).read_text(encoding="utf-8") == TICKET_README

    def test_a_conflict_in_another_file_still_changes_nothing(self, tmp_path: Path) -> None:
        main = ticket_ready_to_finish(tmp_path, {"a.txt": "A\nb\nc\n"})
        head = git(main, "rev-parse", "HEAD")
        develop_moves(tmp_path, {README: DEVELOP_README, "a.txt": "X\nb\nc\n"})
        result = run(main, "finish", "--no-pull-request", "--mark-readmes")
        assert result.returncode == 1
        assert "a.txt" in result.stderr
        assert git(main, "rev-parse", "HEAD") == head
        assert (main / README).read_text(encoding="utf-8") == TICKET_README
        assert not (main / HARNESS_FIX).exists()
        assert state_path(main, "T9.01").exists()

    def test_a_resolved_readme_that_drops_a_line_develop_added_is_refused_and_nothing_is_committed(
        self, tmp_path: Path
    ) -> None:
        main = ticket_ready_to_finish(tmp_path)
        head = git(main, "rev-parse", "HEAD")
        develop_moves(tmp_path, {README: DEVELOP_README})
        assert run(main, "finish", "--no-pull-request", "--mark-readmes").returncode == README_CONFLICT
        dropped = MERGED_README.replace(f"{DEVELOPS_ROW}\n", "")
        (main / README).write_text(dropped, encoding="utf-8")
        result = run(main, "finish", "--no-pull-request", "--mark-readmes", "--resolved", README)
        assert result.returncode == 1
        assert f"{README} is named --resolved" in result.stderr
        assert repr(DEVELOPS_ROW) in result.stderr
        assert git(main, "rev-parse", "HEAD") == head
        assert (main / README).read_text(encoding="utf-8") == dropped
        assert not (main / HARNESS_FIX).exists()
        assert state_path(main, "T9.01").exists()
