"""``finish`` makes its clean tree when a Python file changed, so the ticket's commit holds formatted files, though
``git commit-tree`` runs no hook (TKT-5); a stale README graph makes none, since no ticket draws a graph (TKT-29)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict, List

import pytest

from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder
from tests.harness.ticket_tree.helpers import (
    SHARED_BRANCH,
    documents_problems,
    git,
    make_repo,
    run,
    run_json,
    worker_writes,
)

MINE = "backend/shared/mine/src/erp_mine/mine.py"


def a_tree(root: Path, files: Dict[str, str]) -> Path:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=root, check=True)
    return root


class TestFinishDerived:
    @pytest.mark.parametrize(
        ("files", "own", "derives"),
        [
            ({"pkg/a.py": "x = 1\n"}, ["pkg/a.py"], True),
            ({"pkg/notes.md": "notes\n"}, ["pkg/notes.md", "pkg/gone.py"], False),
            ({"app/README.md": "# App\n", "app/src/main.ts": "export const a = 1;\n"}, ["app/src/main.ts"], False),
            ({"app/README.md": "# App\n", "app/notes.md": "notes\n"}, ["app/notes.md"], False),
        ],
        ids=["python", "no-python-no-readme", "stale-leaf-graph", "readme-without-code"],
    )
    def test_a_clean_tree_is_made_for_a_python_change_never_for_a_stale_graph(
        self, tmp_path: Path, files: Dict[str, str], own: List[str], derives: bool
    ) -> None:
        assert LockRebuilder([]).derives(a_tree(tmp_path, files), own) is derives

    def test_finish_commits_the_python_file_formatted_in_its_clean_tree(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        assert run(main, "prepare").returncode == 0
        worker_writes(main, "w1", "K01", {MINE: "MINE=1\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert result["derived"] == [MINE]
        assert (main / MINE).read_text(encoding="utf-8") == "MINE = 1\n"
        (main / MINE).write_text("MINE=1\n", encoding="utf-8")
        assert documents_problems(main, "", "") == ""
        finished = run(main, "finish", "--no-pull-request")
        assert finished.returncode == 0, finished.stderr
        assert git(main, "show", f"{SHARED_BRANCH}:{MINE}") == "MINE = 1"
