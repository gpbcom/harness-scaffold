from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.reports.progress.report.report_commands import ReportCommands
from tests.harness.tickets.helpers import git


class VanishingTree(ReportCommands):
    """Runs the report's commands, and removes one worktree with git right after ``git worktree list`` names it."""

    def __init__(self, main: Path, gone: Path) -> None:
        super().__init__()
        self.main = main
        self.gone = gone

    def output(self, args: List[str], cwd: Optional[Path] = None, any_exit: bool = False) -> str:
        out = super().output(args, cwd, any_exit)
        if args[-3:] == ["worktree", "list", "--porcelain"] and self.gone.is_dir():
            git(self.main, "worktree", "remove", "--force", str(self.gone))
        return out
