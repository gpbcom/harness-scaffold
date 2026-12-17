from __future__ import annotations

import asyncio
import io
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.done.check.fixed_pack_set import FixedPackSet
from tests.module.ticket.done.check.stand_in_pack import StandInPack
from tests.module.ticket.plan.helpers import a_task

TICKET_ID = "T1.01"
PLANTED = "x = 1\n# planted error\n"
CLEAN = "x = 1\n"
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: %s
"""


def git(folder: Path, *arguments: str) -> str:
    """Run Git in a folder and give its output, which Git writes in UTF-8 on every system."""
    done = subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, encoding="utf-8")
    return done.stdout


def write(root: Path, name: str, text: str) -> None:
    """Write a file below the root, with its folders."""
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def a_project(
    tmp_path: Path,
    remote: bool = True,
    tickets: str = "true",
    config: bool = True,
    plan: bool = True,
    files: Optional[List[str]] = None,
) -> Path:
    """Build a repository on ``feature/tickets`` with ``develop`` pushed to a bare ``origin``, and a ticket ``T1.01``.

    The first task owns ``files`` (``src/feature.py`` by default) and a second owns
    ``tests/test_feature.py``, unless ``files`` already lists it.
    The plan is left uncommitted, as the ticket's own work is.
    """
    root = SampleRepository().create(tmp_path)
    git(root, "branch", "-M", "develop")
    if config:
        write(root, "harness.yaml", HARNESS_YAML % tickets)
        git(root, "add", "harness.yaml")
        git(root, "commit", "-q", "-m", "Add harness.yaml")
    if remote:
        origin = tmp_path / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True, capture_output=True)
        git(root, "remote", "add", "origin", str(origin))
        git(root, "push", "-q", "-u", "origin", "develop")
    git(root, "checkout", "-q", "-b", "feature/tickets")
    if plan:
        folder = root / "docs" / "tickets" / TICKET_ID
        folder.mkdir(parents=True)
        first = files if files is not None else ["src/feature.py"]
        tasks = [a_task("K01", files=first)]
        if "tests/test_feature.py" not in first:
            tasks.append(a_task("K02", files=["tests/test_feature.py"]))
        TicketPlanFile(folder).write("Sample ticket", tasks)
    return root


def push_to_origin(tmp_path: Path, files: Dict[str, str]) -> None:
    """Push one commit that writes the given files to the ``develop`` of ``origin``, from another clone."""
    clone = tmp_path / "other-clone"
    subprocess.run(
        ["git", "clone", "-q", "-b", "develop", str(tmp_path / "origin.git"), str(clone)],
        check=True,
        capture_output=True,
    )
    git(clone, "config", "user.name", "Other Author")
    git(clone, "config", "user.email", "other@example.com")
    for name, text in files.items():
        write(clone, name, text)
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", "Change develop")
    git(clone, "push", "-q", "origin", "develop")


def a_done_check(root: Path, stream: Optional[io.StringIO] = None, lint_program: Optional[str] = None) -> DoneCheck:
    """Build the done check on the stand-in pack, its console printing plain text on a stream."""
    console = TerminalConsole(ModeProbe(plain=True, stdout=stream if stream else io.StringIO()))
    return DoneCheck(root, console, FixedPackSet([StandInPack(lint_program)]))


def run_check(check: DoneCheck, own_files: Optional[Sequence[str]] = None) -> DoneReport:
    """Run the done check of the ticket to its end."""
    return asyncio.run(check.check(TICKET_ID, own_files))


def worktrees(root: Path) -> List[Path]:
    """Give the paths ``git worktree list`` shows, which Git writes with ``/`` on every system."""
    return [
        Path(line.split(" ", 1)[1])
        for line in git(root, "worktree", "list", "--porcelain").splitlines()
        if line.startswith("worktree ")
    ]


def state(root: Path) -> Tuple[str, str]:
    """Give the commit HEAD points to and the staged changes."""
    return git(root, "rev-parse", "HEAD"), git(root, "diff", "--cached")
