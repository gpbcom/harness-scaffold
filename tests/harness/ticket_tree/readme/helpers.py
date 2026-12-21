"""READMEs that a ticket and ``develop`` both changed, as T3.13's merge left them for T3.26 and T3.35 (L-126)."""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, Optional

# First-party imports
from tests.harness.ticket_tree.helpers import (
    OTHER,
    TICKET,
    add_ticket,
    documents_problems,
    git,
    make_repo,
    run,
    worker_writes,
)

README = "src/README.md"
BASE = (
    "# Commands\n\n| Command | Spec |\n| --- | --- |\n| init | UC-1 |\n\n"
    "Its most connected nodes are `A` (3 edges) and `B` (2).\n\n"
    "```text\nsrc/\n├── a.py    # A\n└── b.py    # B\n```\n"
)
TICKET_README = (
    BASE.replace("| init | UC-1 |\n", "| init | UC-1 |\n| spec impact | UC-10 |\n")
    .replace("`A` (3 edges) and `B` (2)", "`A` (4 edges), `C` (3) and `B` (2)")
    .replace("└── b.py    # B\n", "├── b.py    # B\n└── c.py    # C\n")
)
DEVELOP_README = (
    BASE.replace("| init | UC-1 |\n", "| init | UC-1 |\n| status-line | REQ-6 |\n")
    .replace("`A` (3 edges) and `B` (2)", "`A` (5 edges) and `B` (2)")
    .replace("└── b.py    # B\n", "├── b.py    # B\n└── d.py    # D\n")
)
MERGED_README = (
    BASE.replace("| init | UC-1 |\n", "| init | UC-1 |\n| status-line | REQ-6 |\n| spec impact | UC-10 |\n")
    .replace("`A` (3 edges) and `B` (2)", "`A` (5 edges), `C` (3) and `B` (2)")
    .replace("└── b.py    # B\n", "├── b.py    # B\n├── c.py    # C\n└── d.py    # D\n")
)
HARNESS_FIX = "harness.txt"


def with_remote(main: Path, tracked: Dict[str, str]) -> None:
    """Commit ``tracked`` on ``develop`` and push it to a bare ``remote.git`` beside the checkout."""
    for name, text in tracked.items():
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text(text, encoding="utf-8")
        git(main, "add", name)
    git(main, "commit", "-q", "-m", "the README both sides change")
    git(main.parent, "init", "-q", "--bare", "-b", "develop", str(main.parent / "remote.git"))
    git(main, "remote", "add", "origin", str(main.parent / "remote.git"))
    git(main, "push", "-q", "origin", "develop")


def ticket_at_work(tmp_path: Path, extra: Optional[Dict[str, str]] = None) -> Path:
    """Return a main checkout on the shared branch whose running ticket changed the README, uncommitted."""
    main = make_repo(tmp_path)
    with_remote(main, {README: BASE})
    assert run(main, "prepare").returncode == 0
    (main / README).write_text(TICKET_README, encoding="utf-8")
    for name, text in (extra or {}).items():
        (main / name).write_text(text, encoding="utf-8")
    return main


def develop_moves(tmp_path: Path, files: Dict[str, str]) -> str:
    """Commit ``files`` on develop in another clone, as another ticket's merge does, push it and return its sha."""
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
    for name, text in {**files, HARNESS_FIX: "fixed\n"}.items():
        (other / name).parent.mkdir(parents=True, exist_ok=True)
        (other / name).write_text(text, encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "another ticket merged")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")


def own_home(main: Path) -> Path:
    return main.parent / f"{main.name}-tickets" / OTHER


def plan(main: Path, ticket: str, name: str) -> None:
    """Write a plan whose one task changes the README and a file of its own."""
    task = {"id": "K01", "title": "Add", "agent": "implementer", "depends_on": [], "files": [README, f"src/{name}.py"]}
    (main / "docs" / "tickets" / ticket / "PLAN.md").write_text(
        f"# {ticket}: Plan\n\n```json\n{json.dumps([task])}\n```\n", encoding="utf-8"
    )


def second_ticket_at_work(tmp_path: Path) -> Path:
    """Return a main checkout whose second ticket, sharing the README, works in its own worktree and changed it."""
    main = make_repo(tmp_path)
    with_remote(main, {README: BASE})
    add_ticket(main, OTHER)
    plan(main, TICKET, "jira")
    plan(main, OTHER, "linear")
    assert run(main, "prepare").returncode == 0
    prepared = run(main, "prepare", ticket=OTHER)
    assert prepared.returncode == 0, prepared.stderr
    assert json.loads(prepared.stdout)["home"] == str(own_home(main))
    (own_home(main) / README).write_text(TICKET_README, encoding="utf-8")
    return main


def ticket_ready_to_finish(tmp_path: Path, extra: Optional[Dict[str, str]] = None) -> Path:
    """Return a main checkout whose ticket integrated its change of the README, documented and ready to finish."""
    main = make_repo(tmp_path)
    with_remote(main, {README: BASE})
    assert run(main, "prepare").returncode == 0
    worker_writes(main, "w1", "K01", {README: TICKET_README, **(extra or {})})
    assert run(main, "integrate", "--task", "K01").returncode == 0
    assert documents_problems(main, "", "") == ""
    return main
