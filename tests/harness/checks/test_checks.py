from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.failures.environment_failures import EnvironmentFailures
from bootstrap_harness.checks.failures.failing_files import FailingFiles
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.models.json_types import JsonTypes

ROOT = Path(__file__).resolve().parents[3]
GIT_ENV = {
    "GIT_AUTHOR_NAME": "T",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "T",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}
TICKET = "T9.01"
MINE = "backend/mine/src/erp_mine/a.py"
THEIRS = "backend/theirs/src/erp_theirs/b.py"


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, env={**os.environ, **GIT_ENV})


def changed(repo: Path) -> List[str]:
    return CheckRepository().changed_files("develop", TICKET, repo)


def two_tickets_at_work(tmp_path: Path, paths: List[str]) -> Path:
    git(tmp_path, "init", "-b", "develop")
    (tmp_path / "base.txt").write_text("base\n", encoding="utf-8")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-m", "base")
    for name in (MINE, THEIRS, f"docs/tickets/{TICKET}/TICKET.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x = 1\n", encoding="utf-8")
    state = tmp_path / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    (state / "state.json").write_text(json.dumps({"ticket": TICKET, "paths": paths}), encoding="utf-8")
    return tmp_path


def clean_tree(repo: Path) -> JsonTypes.Object:
    trees = CleanTrees()
    tree = trees.isolated_tree(changed(repo), repo)
    files = sorted(str(p.relative_to(tree)) for p in tree.rglob("*") if p.is_file() and ".git" not in p.parts)
    texts = {name: (tree / name).read_text(encoding="utf-8") for name in files}
    trees.remove_tree(tree, repo)
    return {"files": files, "texts": texts, "gone": not tree.exists()}


class TestChecks:
    def test_a_ticket_is_checked_on_its_own_files_only(self, tmp_path: Path) -> None:
        repo = two_tickets_at_work(tmp_path, [MINE, f"docs/tickets/{TICKET}/"])
        assert changed(repo) == [MINE, f"docs/tickets/{TICKET}/TICKET.md"]

    def test_a_ticket_without_recorded_files_is_checked_on_every_change(self, tmp_path: Path) -> None:
        repo = two_tickets_at_work(tmp_path, None)
        assert THEIRS in changed(repo)

    def test_the_checks_run_on_a_clean_tree_of_the_ticket_s_own_work_only(self, tmp_path: Path) -> None:
        repo = two_tickets_at_work(tmp_path, ["backend/mine/", "base.txt", "gone.txt", f"docs/tickets/{TICKET}/"])
        (repo / "gone.txt").write_text("old\n", encoding="utf-8")
        (repo / "shared.txt").write_text("committed\n", encoding="utf-8")
        git(repo, "add", "gone.txt", "shared.txt")
        git(repo, "commit", "-m", "two more files")
        (repo / "gone.txt").unlink()
        (repo / "base.txt").write_text("changed by the ticket\n", encoding="utf-8")
        (repo / "shared.txt").write_text("changed by another ticket\n", encoding="utf-8")
        verdict = clean_tree(repo)
        assert verdict["files"] == [MINE, "base.txt", f"docs/tickets/{TICKET}/TICKET.md", "shared.txt"]
        texts = verdict["texts"]
        assert isinstance(texts, dict)
        assert texts["base.txt"] == "changed by the ticket\n"
        assert texts["shared.txt"] == "committed\n"
        assert verdict["gone"] is True
        listed = subprocess.run(["git", "worktree", "list"], cwd=repo, capture_output=True, text=True, check=True)
        assert len(listed.stdout.splitlines()) == 1

    @pytest.mark.parametrize(
        ("code", "out", "environment"),
        [
            (127, "command not found: pnpm", True),
            (1, "ModuleNotFoundError: No module named 'asyncpg'", True),
            (1, "ModuleNotFoundError: No module named 'tests.api'", False),
            (1, "ModuleNotFoundError: No module named 'erp_sales.api'", False),
            (1, "ModuleNotFoundError: No module named 'asyncpg'\nNo module named 'tests.api'", False),
            (1, "AssertionError: 1 != 2", False),
        ],
    )
    def test_a_missing_module_of_the_project_is_the_code_s_fault_not_the_environment_s(
        self, tmp_path: Path, code: int, out: str, environment: bool
    ) -> None:
        (tmp_path / "tests").mkdir()
        (tmp_path / "backend/sales/src/erp_sales").mkdir(parents=True)
        (tmp_path / "backend/sales/Dockerfile").write_text("", encoding="utf-8")
        assert EnvironmentFailures().environment_failure(code, out, tmp_path) is environment

    def test_a_failure_goes_to_the_file_the_tool_names_not_to_the_first_file_it_was_given(self) -> None:
        changed = [
            "backend/sales/src/erp_sales/__init__.py",
            "backend/sales/tests/service/quotes/test_quote.py",
            "backend/sales/tests/service/orders/test_order.py",
        ]
        out = (
            f"$ uv run ruff check {' '.join(changed)}\n"
            "PLW1510 `subprocess.run` without explicit `check` argument\n"
            "  --> backend/sales/tests/service/quotes/test_quote.py:27:18\n"
            "PLW1510 `subprocess.run` without explicit `check` argument\n"
            "  --> /tmp/erp-checks-x/backend/sales/tests/service/orders/test_order.py:27:18\n"
            "Found 2 errors.\n"
        )
        named = FailingFiles().failing_files(out, changed)
        assert [path for path, _ in named] == changed[1:]
        assert ":27:18" in named[0][1]
