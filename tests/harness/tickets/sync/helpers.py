from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List

from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.tickets.helpers import environment, git, repo_root

RUN = "wf_0a1b2c3d-4e5"
OTHER_RUN = "wf_9f8e7d6c-5b4"


def run_env(main: Path) -> Dict[str, str]:
    """The environment of ``tickets.py`` with Claude Code's transcripts in a folder of the test."""
    env = environment(main.parent / "graph.json")
    env["CLAUDE_CONFIG_DIR"] = str(main.parent / "claude-config")
    env.pop("HS_HARNESS_LOG_LEVEL", None)
    return env


def tickets(cwd: Path, main: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo_root() / ".claude" / "scripts" / "tickets" / "tickets.py"), *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
        env=run_env(main),
        timeout=120,
    )


def workflow_run(main: Path, run_id: str, running: bool) -> None:
    """Write the journal of a workflow run, still running (an agent has not returned) or ended long ago."""
    project = main.parent / "claude-config" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(main.resolve()))
    folder = project / "session" / "subagents" / "workflows" / run_id
    folder.mkdir(parents=True, exist_ok=True)
    events: List[JsonTypes.Object] = [{"type": "launched"}, {"type": "started", "key": "k1", "label": "worker"}]
    if not running:
        events.append({"type": "result", "key": "k1", "result": {}})
    journal = folder / "journal.jsonl"
    journal.write_text("\n".join(json.dumps(event) for event in events) + "\n", encoding="utf-8")
    if not running:
        moment = time.time() - 3600
        os.utime(journal, (moment, moment))


def worker(main: Path, run_id: str, agent: int) -> Path:
    """A worker's worktree of a run, as Claude Code makes it: no commit of its own, uncommitted work."""
    name = f"{run_id}-{agent}"
    tree = main.parent / "worktrees" / name
    git(main, "worktree", "add", "-q", "-b", f"worktree-{name}", str(tree), "develop")
    (tree / "work.txt").write_text("uncommitted\n", encoding="utf-8")
    return tree


def snapshot(main: Path) -> str:
    """Every ref and every worktree of the repository, to tell whether anything changed."""
    refs = git(main, "for-each-ref", "--format=%(refname) %(objectname)")
    trees = git(main, "worktree", "list", "--porcelain")
    return f"{refs}\n{trees}"


def head_of(main: Path, branch: str) -> str:
    return git(main, "rev-parse", branch)


def holds(main: Path, branch: str, ref: str) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", ref, branch], cwd=main, check=False).returncode == 0
