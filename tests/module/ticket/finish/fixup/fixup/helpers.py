from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.finish.finish import TicketFinish
from hscaffold.module.ticket.finish.fixup.fixup import TicketFixup
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet
from tests.module.ticket.done.check.fixed_pack_set import FixedPackSet
from tests.module.ticket.finish.finish.helpers import BRANCH, a_project, a_stand_in, origin_of
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import TICKET, a_console, git

SUBJECT = "Fix the test"
MESSAGE = f"{TICKET}: {SUBJECT}"
FIXED = "tests/test_new.py"
FIXED_TEXT = "def test_new() -> None:\n    assert 1 == 1\n"


def a_finished(tmp_path: Path, extra_files: Optional[List[str]] = None) -> Tuple[Path, HarnessConfig, StandInHost]:
    """Build a project whose ticket ``T1.01`` is committed, pushed and has an open pull request."""
    root, config = a_project(tmp_path, extra_files=extra_files)
    host = a_stand_in(root, config)
    finish = TicketFinish(root, TICKET, a_console(), host, StandInMergeable([]), packs=FixedPackSet([]))
    asyncio.run(finish.execute())
    return root, config, host


def write_fix(checkout: Path, name: str = FIXED, text: str = FIXED_TEXT) -> None:
    """Write the person's fix of one file in a checkout, uncommitted."""
    (checkout / name).write_text(text, encoding="utf-8")


def a_fixup(
    root: Path,
    host: StandInHost,
    subject: str = SUBJECT,
    paths: Sequence[str] = (FIXED,),
    dry_run: bool = False,
    console: Optional[TerminalConsole] = None,
    mergeable: Optional[MergeableFileSet] = None,
    packs: Optional[PackSet] = None,
) -> TicketFixup:
    """Build the fix-up of ``T1.01``, with a person's console, no mergeable file and no language pack."""
    return TicketFixup(
        root,
        TICKET,
        subject,
        paths,
        dry_run=dry_run,
        console=console if console is not None else a_console(),
        host=host,
        mergeable=mergeable if mergeable is not None else StandInMergeable([]),
        packs=packs if packs is not None else FixedPackSet([]),
    )


def heads(root: Path) -> Dict[str, str]:
    """Give the sha of the ticket's branch in the checkout and on origin, empty where the branch is missing."""
    local = git(root, "for-each-ref", "--format=%(objectname)", f"refs/heads/{BRANCH}")
    remote = git(origin_of(root), "for-each-ref", "--format=%(objectname)", f"refs/heads/{BRANCH}")
    return {"local": local, "origin": remote}


def push_from_clone(root: Path, branch: str, files: Dict[str, str]) -> str:
    """Push one commit writing ``files`` to ``branch`` of origin from another clone, and give its sha."""
    clone = root.parent / "other-clone"
    subprocess.run(
        ["git", "clone", "-q", "-b", branch, str(origin_of(root)), str(clone)], check=True, capture_output=True
    )
    for arguments in (
        ["config", "user.name", "Other Author"],
        ["config", "user.email", "other@example.com"],
        ["config", "core.autocrlf", "false"],
    ):
        git(clone, *arguments)
    for name, text in files.items():
        (clone / name).write_text(text, encoding="utf-8")
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", "Change from another clone")
    git(clone, "push", "-q", "origin", branch)
    return git(clone, "rev-parse", "HEAD")


def merge_the_ticket(root: Path, host: StandInHost) -> None:
    """Bring the ticket's commit into the development branch of origin."""
    git(root, "push", "-q", "origin", f"{BRANCH}:develop")


def delete_the_remote_branch(root: Path, host: StandInHost) -> None:
    """Remove the ticket's branch from origin, as if it had never been pushed."""
    git(origin_of(root), "branch", "-q", "-D", BRANCH)


def close_the_pull_request(root: Path, host: StandInHost) -> None:
    """Close the pull request of the ticket without a merge."""
    host.requests[BRANCH] = host.requests[BRANCH].model_copy(update={"state": PullRequestState.CLOSED})
