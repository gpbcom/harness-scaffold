"""A ticket's own files are repository paths, never paths inside a worker worktree (TKT-5, TKT-19).

T9.15's finish exited 1 on 2026-12-24: its state listed ``.claude/worktrees/wf_6c3cddeb-d77-54/mkdocs.yml`` beside
``mkdocs.yml``, recorded when a task was given the path a worker saw, and ``git add`` refused the ignored path. A path
is now stored as the repository names it, and ``finish`` reads a state written before that the same way.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from tests.harness.ticket_tree.helpers import COMMIT_KEY, TICKET, git, integrated_repo, run_json, state_path

MKDOCS = "mkdocs.yml"
WORKER_TREE = ".claude/worktrees/wf_6c3cddeb-d77-54"


def mkdocs_repo(tmp_path: Path) -> Path:
    """Return a checkout whose ticket changed ``mkdocs.yml``, with a worker worktree holding its own copy, ignored."""
    main = integrated_repo(tmp_path)
    (main / ".gitignore").write_text(".claude/worktrees/\n", encoding="utf-8")
    (main / MKDOCS).write_text("site_name: demo\n", encoding="utf-8")
    git(main, "add", "--", ".gitignore", MKDOCS)
    git(main, "commit", "-q", "-m", "mkdocs")
    (main / MKDOCS).write_text("site_name: demo\nnav: []\n", encoding="utf-8")
    copy = main / WORKER_TREE / MKDOCS
    copy.parent.mkdir(parents=True)
    copy.write_text("site_name: demo\nnav: []\n", encoding="utf-8")
    return main


def record(main: Path, *names: str) -> None:
    """Add ``names`` to the ticket's own files in its state, as a harness written before the fix stored them."""
    path = state_path(main, TICKET)
    state = json.loads(path.read_text(encoding="utf-8"))
    state["paths"] = sorted({*state["paths"], *names})
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def recorded(main: Path) -> List[str]:
    paths = json.loads(state_path(main, TICKET).read_text(encoding="utf-8"))["paths"]
    assert isinstance(paths, list)
    return [str(path) for path in paths]


def committed(main: Path, commit: str) -> List[str]:
    return git(main, "show", "--name-only", "--format=", commit).splitlines()


class TestTicketTreeWorktreePaths:
    def test_a_state_naming_a_file_by_its_worker_worktree_path_finishes_and_commits_it_once(
        self, tmp_path: Path
    ) -> None:
        main = mkdocs_repo(tmp_path)
        record(main, MKDOCS, f"{WORKER_TREE}/{MKDOCS}")
        result = run_json(main, "finish")
        files = committed(main, str(result[COMMIT_KEY]))
        assert files.count(MKDOCS) == 1
        assert not [name for name in files if ".claude/worktrees" in name]

    def test_a_state_naming_a_file_only_by_its_worker_worktree_path_commits_the_repository_file(
        self, tmp_path: Path
    ) -> None:
        main = mkdocs_repo(tmp_path)
        record(main, f"{WORKER_TREE}/{MKDOCS}", WORKER_TREE)
        result = run_json(main, "finish")
        files = committed(main, str(result[COMMIT_KEY]))
        assert MKDOCS in files
        assert not [name for name in files if ".claude/worktrees" in name]

    def test_a_tracked_worker_worktree_path_is_recorded_as_its_repository_path(self, tmp_path: Path) -> None:
        main = mkdocs_repo(tmp_path)
        result = run_json(main, "track", "--path", f"{WORKER_TREE}/{MKDOCS}")
        assert result["added"] == [MKDOCS]
        assert MKDOCS in recorded(main)
        assert not [name for name in recorded(main) if ".claude/worktrees" in name]
