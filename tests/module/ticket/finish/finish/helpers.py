from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.finish.finish import TicketFinish
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import TICKET, a_config, a_console, a_task, git

BRANCH = f"feature/{TICKET}"
TITLE = "Sample ticket"
GENERATED = "generated.txt"
BASE_FILES = {"README.md": "# Sample\n", "other.py": "OTHER = 1\n", GENERATED: "stale\n"}


def origin_of(root: Path) -> Path:
    """Give the bare repository the checkout ``root`` pushes to."""
    return root.parent / "origin.git"


def a_project(
    tmp_path: Path,
    host: str = "github",
    development_branch: str = "develop",
    extra_files: Optional[List[str]] = None,
    changed: bool = True,
) -> Tuple[Path, HarnessConfig]:
    """Build a bare origin on ``develop`` and a checkout holding the approved plan of ``T1.01``.

    With ``changed`` the own files are modified and uncommitted, else everything is committed and pushed.
    """
    origin = tmp_path / "origin.git"
    root = tmp_path / "checkout"
    origin.mkdir()
    root.mkdir()
    subprocess.run(["git", "init", "-q", "--bare", "-b", "develop"], cwd=origin, check=True, capture_output=True)
    for arguments in (
        ["init", "-q", "-b", "develop"],
        ["config", "user.name", "Sample Author"],
        ["config", "user.email", "sample@example.com"],
        ["config", "commit.gpgsign", "false"],
        ["config", "core.autocrlf", "false"],
        ["remote", "add", "origin", str(origin)],
    ):
        git(root, *arguments)
    config = a_config().model_copy(
        update={"git": GitConfig.model_validate({"host": host, "development-branch": development_branch})}
    )
    HarnessConfigFile().write(config, root / "harness.yaml")
    for name, text in BASE_FILES.items():
        (root / name).write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Initial commit")
    git(root, "push", "-q", "-u", "origin", "develop")
    extras = list(extra_files) if extra_files is not None else []
    folder = root / "docs" / "tickets" / TICKET
    plan = TicketPlanFile(folder)
    plan.write(
        TITLE,
        [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py", *extras]),
        ],
    )
    text = plan.path.read_text(encoding="utf-8")
    plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
    plan.write_push(plan.push_approved_line())
    (folder / "TICKET.md").write_text(f"# 🎫 {TICKET}: {TITLE}\n\nThe body.\n", encoding="utf-8")
    (root / "src").mkdir()
    (root / "tests").mkdir()
    (root / "src" / "new.py").write_text("NEW = 1\n", encoding="utf-8")
    (root / "tests" / "test_new.py").write_text("def test_new() -> None:\n    assert True\n", encoding="utf-8")
    for name in extras:
        (root / name).write_text("changed by the ticket\n", encoding="utf-8")
    if not changed:
        progress = TicketProgressFile(folder)
        progress.create()
        progress.add_event(PushApprovalGate.APPROVED_EVENT)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "Everything")
        git(root, "push", "-q", "origin", "develop")
    return root, config


def a_stand_in(root: Path, config: HarnessConfig, push_failures: int = 0) -> StandInHost:
    """Build the stand-in host on the checkout, so that nothing pushes from the real working directory."""
    return StandInHost(config.git, root, push_failures=push_failures)


def a_finish(
    root: Path,
    host: Optional[GitHostAdapter],
    console: Optional[TerminalConsole] = None,
    entries: Optional[List[MergeableFile]] = None,
) -> TicketFinish:
    """Build the finish of ``T1.01``, with a person's console and the given mergeable files."""
    mergeable = StandInMergeable(entries if entries is not None else [])
    return TicketFinish(root, TICKET, console if console is not None else a_console(), host, mergeable)


def committed_files(root: Path, ref: str) -> List[str]:
    """List the files the commit at ``ref`` changes."""
    return git(root, "show", "--name-only", "--format=", ref).splitlines()


def events(root: Path) -> List[str]:
    """Read the events of the progress file of ``T1.01``."""
    return TicketProgressFile(root / "docs" / "tickets" / TICKET).events()
