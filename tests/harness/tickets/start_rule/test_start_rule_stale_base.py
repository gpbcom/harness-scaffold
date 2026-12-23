"""The start rule never lets a ticket start in a checkout that lacks one of its merged prerequisites (TKT-16).

On 2026-12-23 T3.11 was merged into ``develop`` by #473 and ``check --ticket T3.12`` printed nothing, as T3.11 counted
as done. Yet the main checkout's ``feature/tickets`` sat 11 commits behind ``origin/develop``, other tickets running
there, so ``prepare`` did not move it: the workers' worktrees were made from a base without T3.11, and the test-writer
stopped, blocked by a file of T3.11 the base did not hold.
"""

from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.harness.tickets.helpers import (
    FIELD,
    ISSUES,
    NEXT,
    OTHER_AREA,
    SHARED_BRANCH,
    add_remote,
    git,
    lines,
    make_repo,
    open_ticket,
    run,
)

REFRESH = f"python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket {OTHER_AREA}"


def stale_shared_branch(tmp_path: Path, merge_next: bool = True) -> Path:
    """Put the main checkout on ``feature/tickets`` with FIELD running there, then let ``origin/develop`` move on.

    With ``merge_next``, NEXT, the prerequisite of OTHER_AREA, is merged on ``origin/develop`` by a merge commit, as
    a pull request is; otherwise ``develop`` only gains an unrelated commit.
    """
    main = make_repo(tmp_path)
    add_remote(main)
    git(main, "checkout", "-q", "-b", SHARED_BRANCH)
    open_ticket(main, FIELD)
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", "--branch", "develop", str(tmp_path / "origin.git"), str(other))
    git(other, "checkout", "-q", "-b", f"feature/{NEXT}")
    name = f"docs/tickets/{NEXT}/EXPLAIN.md" if merge_next else "unrelated.txt"
    (other / name).parent.mkdir(parents=True, exist_ok=True)
    (other / name).write_text("# Explain\n", encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", f"{NEXT}: done")
    git(other, "checkout", "-q", "develop")
    git(other, "merge", "-q", "--no-ff", "-m", f"Merge feature/{NEXT} into develop (#1)", f"feature/{NEXT}")
    git(other, "push", "-q", "origin", "develop")
    return main


class TestStartRuleStaleBase:
    def test_a_ticket_waits_while_its_checkout_lacks_a_merged_prerequisite(self, tmp_path: Path) -> None:
        main = stale_shared_branch(tmp_path)
        result = run(main, "check", "--ticket", OTHER_AREA)
        assert result.returncode == 1, result.stdout
        found = [line for line in lines(result) if line.startswith(f"{NEXT} is merged on origin/develop")]
        assert len(found) == 1, result.stdout
        assert f"{SHARED_BRANCH} in {main} does not hold it yet" in found[0]
        assert REFRESH in found[0]
        assert found[0].endswith(", and wait for it (stale base).")

    def test_the_ticket_may_start_once_its_checkout_follows_develop(self, tmp_path: Path) -> None:
        main = stale_shared_branch(tmp_path)
        git(main, "fetch", "-q", "origin", "develop")
        git(main, "merge", "-q", "--ff-only", "origin/develop")
        result = run(main, "check", "--ticket", OTHER_AREA)
        assert result.returncode == 0, result.stdout
        assert result.stdout == ""

    def test_a_shared_branch_prepare_fast_forwards_holds_nothing(self, tmp_path: Path) -> None:
        main = stale_shared_branch(tmp_path)
        (main / ".git" / "erp" / FIELD / "state.json").unlink()
        result = run(main, "check", "--ticket", OTHER_AREA)
        assert result.returncode == 0, result.stdout
        assert result.stdout == ""

    def test_a_prerequisite_done_only_by_its_closed_issue_is_not_looked_for(self, tmp_path: Path) -> None:
        main = stale_shared_branch(tmp_path, merge_next=False)
        result = run(main, "check", "--ticket", OTHER_AREA, closed=str(ISSUES[NEXT]))
        assert result.returncode == 0, result.stdout
        assert result.stdout == ""

    def test_a_ticket_in_its_own_home_is_judged_on_that_home(self, tmp_path: Path) -> None:
        main = stale_shared_branch(tmp_path)
        home = main.parent / "main-tickets" / OTHER_AREA
        git(main, "worktree", "add", "-q", "-b", f"feature/{OTHER_AREA}", str(home), "origin/develop")
        result = run(main, "check", "--ticket", OTHER_AREA)
        assert result.returncode == 0, result.stdout
        assert result.stdout == ""
