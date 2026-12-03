from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, TextIO

# First-party imports
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict


class BranchPrinter:
    """What ``tickets.py branches`` and ``prune`` write for the person: standard output and standard error (TKT-25).

    Attributes:
        ICON (Dict[BranchKind, str]): The icon of each kind of verdict.
        FOLDER_ICON (str): The icon of a leftover ticket folder.
        stdout (Optional[TextIO]): Where the lines go, ``sys.stdout`` when it is ``None``.
        stderr (Optional[TextIO]): Where the notes and errors go, ``sys.stderr`` when it is ``None``.
        logger (Logger): Logger instance.

    Notes:
        - Only a command prints, so the classes that judge and clean the branches write their lines through this one.
        - The streams are read when a line is written, so that a test or a caller that replaces ``sys.stdout`` sees it.
    """

    ICON: ClassVar[Dict[BranchKind, str]] = {
        BranchKind.PROTECTED: "🔒",
        BranchKind.OPEN: "🔄",
        BranchKind.MERGED: "🧹",
        BranchKind.INTEGRATED: "🧹",
        BranchKind.SUPERSEDED: "🧹",
        BranchKind.LIVE: "🌱",
    }
    FOLDER_ICON: ClassVar[str] = "📁"

    def __init__(
        self, stdout: Optional[TextIO] = None, stderr: Optional[TextIO] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the printer.

        Args:
            stdout (Optional[TextIO]): Where the lines go. Defaults to ``sys.stdout``.
            stderr (Optional[TextIO]): Where the notes go. Defaults to ``sys.stderr``.
            logger (Optional[Logger]): Logger instance.
        """
        self.stdout = stdout
        self.stderr = stderr
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def out(self, line: str) -> None:
        """Write one line to standard output.

        Args:
            line (str): The line, without its newline.
        """
        (self.stdout if self.stdout else sys.stdout).write(f"{line}\n")

    def err(self, line: str) -> None:
        """Write one line to standard error.

        Args:
            line (str): The line, without its newline.
        """
        (self.stderr if self.stderr else sys.stderr).write(f"{line}\n")

    def show(self, verdicts: List[BranchVerdict], ref: str) -> None:
        """Write one line per branch, with its icon and what to do, then the count of each kind.

        Args:
            verdicts (List[BranchVerdict]): The verdicts.
            ref (str): The reference of ``develop`` they were judged against.
        """
        self.out(f"🌿 Branches against {ref}")
        for verdict in verdicts:
            icon = self.FOLDER_ICON if verdict.folder is not None else self.ICON[verdict.kind]
            where = f" · 📂 {verdict.worktree}" if verdict.worktree is not None else ""
            self.out(f"  {icon} {verdict.label} · {verdict.kind}: {verdict.reason}{where}")
        counts: Dict[BranchKind, int] = {}
        for verdict in verdicts:
            counts[verdict.kind] = counts.get(verdict.kind, 0) + 1
        self.out("  " + " · ".join(f"{self.ICON[kind]} {kind} {count}" for kind, count in sorted(counts.items())))
        self.logger.debug("Showed %d verdicts against %s.", len(verdicts), ref)
