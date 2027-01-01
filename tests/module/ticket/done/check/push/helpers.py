from __future__ import annotations

import asyncio
import io
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Optional

import yaml

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.done.check.fixed_pack_set import FixedPackSet
from tests.module.ticket.done.check.helpers import TICKET_ID, git, write
from tests.module.ticket.done.check.push.suite_pack import SuitePack
from tests.module.ticket.done.check.reuse.helpers import a_clean_project

CI_FILE = ".github/workflows/ci.yml"
SUITE_FILE = "tests/convention/test_sample.py"
PASSING_SUITE = "# a convention suite that holds\n"
FAILING_SUITE = "# a broken convention\n"
UNRELATED = {"docs/page.md": "# A page\n"}
ROOT_FILES = {"uv.lock": "version = 1\n", "pyproject.toml": '[project]\nname = "demo"\n'}


def a_pack(lint_program: Optional[str] = None) -> SuitePack:
    """Give the stand-in pack whose test command can run a convention suite."""
    return SuitePack(lint_program)


def a_push_check(root: Path, lint_program: Optional[str] = None) -> DoneCheck:
    """Build the done check on the stand-in pack of the push tests."""
    console = TerminalConsole(ModeProbe(plain=True, stdout=io.StringIO()))
    return DoneCheck(root, console, FixedPackSet([a_pack(lint_program)]))


def run_full(root: Path) -> DoneReport:
    """Run the ordinary done check of the ticket."""
    return asyncio.run(a_push_check(root).check(TICKET_ID))


def run_push(root: Path, lint_program: Optional[str] = None) -> DoneReport:
    """Run the done check of the ticket as the push run."""
    return asyncio.run(a_push_check(root, lint_program).check(TICKET_ID, push=True))


def pack_test_command() -> str:
    """Give the test command of the pack, as a CI job writes it."""
    return " ".join(next(command.arguments for command in a_pack().commands("default") if command.name == "test"))


def a_workflow(command: str) -> str:
    """Give a GitHub workflow with one job that runs the command."""
    job = {"runs-on": "ubuntu-latest", "steps": [{"name": "Check", "run": command}]}
    return yaml.safe_dump({"name": "CI", "on": ["push"], "jobs": {"check": job}}, sort_keys=False)


def commit_on_develop(tmp_path: Path, files: Dict[str, Optional[str]]) -> str:
    """Push one commit to the ``develop`` of ``origin`` from a fresh clone, and give it.

    A file with the text ``None`` is deleted.
    """
    clone = Path(tempfile.mkdtemp(prefix="clone-", dir=tmp_path))
    subprocess.run(
        ["git", "clone", "-q", "-b", "develop", str(tmp_path / "origin.git"), str(clone)],
        check=True,
        capture_output=True,
    )
    git(clone, "config", "user.name", "Other Author")
    git(clone, "config", "user.email", "other@example.com")
    for name, text in files.items():
        if text is None:
            (clone / name).unlink()
        else:
            write(clone, name, text)
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", "Change develop")
    git(clone, "push", "-q", "origin", "develop")
    return git(clone, "rev-parse", "HEAD").strip()


def move_base(tmp_path: Path, root: Path, files: Optional[Dict[str, Optional[str]]] = None) -> str:
    """Commit on ``develop``, an unrelated page by default, move the ticket's branch onto it, and give the commit."""
    commit = commit_on_develop(tmp_path, dict(files if files is not None else UNRELATED))
    git(root, "fetch", "-q", "origin")
    git(root, "merge", "-q", "--ff-only", "origin/develop")
    return commit


def a_covered_project(tmp_path: Path, ci: bool = True, command: Optional[str] = None, convention: bool = True) -> Path:
    """Build the sample project whose ``develop`` holds the root files, a CI workflow and a convention suite.

    The workflow runs ``command``, the test command of the pack by default.
    """
    root = a_clean_project(tmp_path)
    files: Dict[str, Optional[str]] = dict(ROOT_FILES)
    if ci:
        files[CI_FILE] = a_workflow(command if command is not None else pack_test_command())
    if convention:
        files[SUITE_FILE] = PASSING_SUITE
    move_base(tmp_path, root, files)
    return root


def last_event(root: Path) -> str:
    """Give the last event of the ticket's progress file."""
    return TicketProgressFile(TicketFlow(root).folder(TICKET_ID)).events()[-1]
