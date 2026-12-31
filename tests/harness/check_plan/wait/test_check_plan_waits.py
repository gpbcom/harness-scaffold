"""``check_plan.py`` catches a brief that waits for a ticket already done, before its wave (TKT-3, TKT-23).

A task's brief said a file was held by an open ticket that had merged, and the doc-writer refused twice.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List

import pytest

from tests.harness.check_plan.helpers import APPROVED, TICKET_ID, run_script, sample_tasks, write_plan

MERGED = "T1.01"
OPEN = "T1.02"


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def repo(root: Path, *done: str) -> None:
    git(root, "init", "-q", "-b", "develop")
    git(root, "config", "user.email", "a@b.c")
    git(root, "config", "user.name", "a")
    for ticket in done:
        page = root / "docs" / "tickets" / ticket / "EXPLAIN.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("# Done\n", encoding="utf-8")
    (root / "README.md").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "done")


def plan(root: Path, brief: str) -> None:
    tasks = sample_tasks()
    tasks[6]["brief"] = brief
    write_plan(root, APPROVED, tasks)


def waits(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return run_script(TICKET_ID, "--root", str(root), "--waits", *args)


class TestCheckPlanWaits:
    @pytest.mark.parametrize(
        "brief",
        [
            f"`src/a.py` is held by {MERGED}: do not change it.",
            f"The README is held by the open ticket {MERGED}.",
            f"Wait for {MERGED} before the second paragraph.",
            f"Add the row once {MERGED} merges.",
            f"{MERGED} has not yet merged, so leave its section.",
        ],
    )
    def test_a_wait_for_a_done_ticket_is_named(self, tmp_path: Path, brief: str) -> None:
        repo(tmp_path, MERGED)
        plan(tmp_path, brief)
        ran = waits(tmp_path)
        assert ran.returncode == 1
        assert "task K07: its brief says" in ran.stdout
        assert f"{MERGED} is done (merged on" in ran.stdout

    @pytest.mark.parametrize(
        "brief",
        [
            f"The file is held by {OPEN}.",
            f"Build on {MERGED}'s `src/a.py`, which {MERGED} added once it merged.",
            f"The file is held by {MERGED} now, and the ticket starts once {MERGED} is merged.",
            f"Work on `a.py`, held by {MERGED}, as {MERGED} leaves it.",
        ],
    )
    def test_other_sentences_pass(self, tmp_path: Path, brief: str) -> None:
        repo(tmp_path, MERGED)
        plan(tmp_path, brief)
        ran = waits(tmp_path)
        assert (ran.returncode, ran.stdout) == (0, "")

    def test_only_the_tasks_asked_are_judged_and_the_whole_check_names_it_too(self, tmp_path: Path) -> None:
        repo(tmp_path, MERGED)
        plan(tmp_path, f"`a.py` is held by {MERGED}.")
        assert waits(tmp_path, "--task", "K01").returncode == 0
        assert waits(tmp_path, "--task", "K07").returncode == 1
        assert "held by T1.01" in run_script(TICKET_ID, "--root", str(tmp_path)).stdout

    def test_the_plan_of_a_done_ticket_is_not_judged(self, tmp_path: Path) -> None:
        done: List[str] = [MERGED, TICKET_ID]
        repo(tmp_path, *done)
        plan(tmp_path, f"`a.py` is held by {MERGED}.")
        assert waits(tmp_path).returncode == 0
