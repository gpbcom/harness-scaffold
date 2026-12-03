from __future__ import annotations

import json
from pathlib import Path
from typing import List

import pytest

from bootstrap_harness.checks.check_repository import CheckRepository
from tests.harness.ticket_tree.helpers import (
    COMMIT_KEY,
    OTHER,
    TICKET,
    add_ticket,
    add_worktree,
    documents_problems,
    git,
    integrated_repo,
    run,
    run_json,
    state_path,
    worker_writes,
)

FIX = "ruff.toml"
PLAN = """# Plan

```json
[{{"id": "K01", "files": ["{name}"]}}]
```
"""


def coordinator_fix(main: Path) -> None:
    """Change a file no task of the plan owns, in the main checkout, as the coordinator's backlog line of T1.17."""
    (main / FIX).write_text('[lint.per-file-ignores]\n"a.py" = ["E501"]\n', encoding="utf-8")


def recorded(main: Path, ticket: str = TICKET) -> List[str]:
    paths = json.loads(state_path(main, ticket).read_text(encoding="utf-8"))["paths"]
    assert isinstance(paths, list)
    return [str(path) for path in paths]


def other_ticket(main: Path) -> None:
    """Open a second ticket that integrated ``src/theirs.py`` and plans ``src/planned.py``."""
    add_ticket(main, OTHER)
    (main / "docs" / "tickets" / OTHER / "PLAN.md").write_text(PLAN.format(name="src/planned.py"), encoding="utf-8")
    assert run(main, "prepare", ticket=OTHER).returncode == 0
    worker_writes(main, "w2", "K01", {"src/theirs.py": "y = 2\n"}, ticket=OTHER)
    assert run(main, "integrate", "--task", "K01", ticket=OTHER).returncode == 0
    (main / "src" / "planned.py").write_text("z = 3\n", encoding="utf-8")


class TestTicketTreeTrack:
    """Gap 11 of T1.17: a coordinator's fix outside the plan becomes the ticket's own file (TKT-5, TKT-19)."""

    def test_a_tracked_fix_reaches_the_diff_the_verifier_s_clean_tree_and_the_one_commit(self, tmp_path: Path) -> None:
        main = integrated_repo(tmp_path)
        coordinator_fix(main)
        assert FIX not in run(main, "diff", "--name-only").stdout
        assert FIX not in CheckRepository().changed_files("develop", TICKET, main)
        result = run_json(main, "track", "--path", FIX)
        assert result == {"ticket": TICKET, "added": [FIX], "already": []}
        assert FIX in recorded(main)
        assert FIX in run(main, "diff", "--name-only").stdout
        assert FIX in CheckRepository().changed_files("develop", TICKET, main)
        assert documents_problems(main, "In [`a.txt:2`](../../../a.txt#L2).", "") == ""
        commit = str(run_json(main, "finish")[COMMIT_KEY])
        assert FIX in git(main, "show", "--name-only", "--format=", commit).splitlines()

    def test_tracking_again_adds_nothing_twice(self, tmp_path: Path) -> None:
        main = integrated_repo(tmp_path)
        coordinator_fix(main)
        run_json(main, "track", "--path", FIX)
        before = recorded(main)
        again = run_json(main, "track", "--path", f"./{FIX}", "--path", "a.txt")
        assert again == {"ticket": TICKET, "added": [], "already": ["a.txt", FIX]}
        assert recorded(main) == before

    @pytest.mark.parametrize("name", ["src/theirs.py", "src/planned.py", f"docs/tickets/{OTHER}/TICKET.md"])
    def test_a_file_another_open_ticket_holds_is_refused_and_nothing_is_added(self, tmp_path: Path, name: str) -> None:
        main = integrated_repo(tmp_path)
        other_ticket(main)
        coordinator_fix(main)
        before = recorded(main)
        result = run(main, "track", "--path", FIX, "--path", name)
        assert result.returncode == 1
        assert f"{OTHER} holds {name}" in result.stderr
        assert recorded(main) == before

    @pytest.mark.parametrize("name", ["../outside.txt", "/etc/hostname", ".git/config", "", "missing.txt"])
    def test_a_path_that_names_no_file_of_the_repository_is_refused(self, tmp_path: Path, name: str) -> None:
        main = integrated_repo(tmp_path)
        before = recorded(main)
        result = run(main, "track", "--path", name)
        assert result.returncode == 1
        assert recorded(main) == before

    def test_a_worker_worktree_cannot_track(self, tmp_path: Path) -> None:
        main = integrated_repo(tmp_path)
        coordinator_fix(main)
        worker = add_worktree(main, "w9")
        result = run(worker, "track", "--path", FIX)
        assert result.returncode == 1
        assert "worker worktree" in result.stderr
        assert FIX not in recorded(main)

    def test_a_ticket_not_prepared_cannot_track(self, tmp_path: Path) -> None:
        main = integrated_repo(tmp_path)
        coordinator_fix(main)
        result = run(main, "track", "--path", FIX, ticket=OTHER)
        assert result.returncode == 1
        assert "prepare first" in result.stderr
        assert not state_path(main, OTHER).exists()
