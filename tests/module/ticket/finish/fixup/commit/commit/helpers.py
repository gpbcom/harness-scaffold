from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.finish.finish import TicketFinish
from hscaffold.module.ticket.finish.fixup.commit.commit import FixupCommit
from tests.module.ticket.finish.finish.helpers import BRANCH, a_project, origin_of
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import TICKET, a_console, git

SUBJECT = "Pin the clock"
MESSAGE = f"{TICKET}: {SUBJECT}"


def a_finished_ticket(
    tmp_path: Path,
    base_files: Optional[Dict[str, str]] = None,
    ticket_files: Optional[Dict[str, str]] = None,
) -> Path:
    """Build the checkout of ``T1.01``, finished: ``feature/T1.01`` is committed and pushed.

    ``base_files`` are on ``develop`` before the ticket, and ``ticket_files`` are changed by the ticket.
    """
    changes = dict(ticket_files) if ticket_files is not None else {}
    root, config = a_project(tmp_path, extra_files=list(changes))
    if base_files is not None:
        for name, text in base_files.items():
            (root / name).write_bytes(text.encode("utf-8"))
        git(root, "add", "--", *base_files)
        git(root, "commit", "-q", "-m", "Base of the ticket")
        git(root, "push", "-q", "origin", "develop")
    for name, text in changes.items():
        (root / name).write_bytes(text.encode("utf-8"))
    host = StandInHost(config.git, root)
    finish = TicketFinish(root, TICKET, a_console(), host, StandInMergeable([]))
    asyncio.run(finish.execute())
    return root


def a_fixup(root: Path, checkout: Optional[Path] = None, entries: Optional[List[MergeableFile]] = None) -> FixupCommit:
    """Build the fix-up commit of ``T1.01``, in the main checkout unless ``checkout`` is given."""
    mergeable = StandInMergeable(entries if entries is not None else [])
    return FixupCommit(root, checkout if checkout is not None else root, TICKET, BRANCH, "develop", mergeable)


def a_ticket_worktree(root: Path) -> Path:
    """Add the ticket's own worktree, on its branch, beside the main checkout."""
    folder = root.parent / "ticket-worktree"
    git(root, "worktree", "add", "-q", str(folder), BRANCH)
    return folder


def push_on_develop(root: Path, files: Dict[str, str]) -> str:
    """Commit ``files`` on ``develop`` from another clone, push it and fetch it in ``root``, giving its sha."""
    clone = root.parent / "colleague"
    git(root.parent, "clone", "-q", str(origin_of(root)), str(clone))
    for key, value in (
        ("user.name", "Other Author"),
        ("user.email", "other@example.com"),
        ("commit.gpgsign", "false"),
        ("core.autocrlf", "false"),
    ):
        git(clone, "config", key, value)
    for name, text in files.items():
        (clone / name).write_bytes(text.encode("utf-8"))
    git(clone, "add", "--", *files)
    git(clone, "commit", "-q", "-m", "Work of a colleague")
    git(clone, "push", "-q", "origin", "develop")
    git(root, "fetch", "-q", "origin")
    return git(root, "rev-parse", "origin/develop")


def sha_of(root: Path, reference: str) -> str:
    """Give the full sha of ``reference``."""
    return git(root, "rev-parse", reference)


def parents_of(root: Path, reference: str) -> List[str]:
    """List the parents of the commit at ``reference``."""
    return git(root, "show", "-s", "--format=%P", reference).split()


def bytes_of(root: Path, reference: str, path: str) -> bytes:
    """Read the raw bytes of ``path`` in the commit at ``reference``."""
    command = ["git", "cat-file", "blob", f"{reference}:{path}"]
    return subprocess.run(command, cwd=root, check=True, capture_output=True).stdout


def state_of(root: Path) -> List[str]:
    """Describe the HEAD, the index, the status and the files of the checkout at ``root``."""
    files = sorted(path for path in root.rglob("*") if path.is_file() and ".git" not in path.parts)
    return [
        git(root, "symbolic-ref", "HEAD"),
        git(root, "rev-parse", "HEAD"),
        git(root, "ls-files", "--stage"),
        git(root, "status", "--porcelain", "--untracked-files=all"),
        *[f"{path.relative_to(root).as_posix()} {path.read_bytes()!r}" for path in files],
    ]
