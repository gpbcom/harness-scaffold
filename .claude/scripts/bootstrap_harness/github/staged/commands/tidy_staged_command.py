from __future__ import annotations

# Standard library imports
import subprocess
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.github.staged.staged_tidier import StagedTidier


class TidyStagedCommand(HarnessCommand):
    """The command ``tidy_staged.py``: the pre-commit step that tidies what a commit holds (TKT-13, TKT-29).

    Attributes:
        USAGE (str): What the command prints to stderr when it is given arguments.
        PREFIX (str): What every line it prints starts with.
        tidier (StagedTidier): Tidies the staged files.
        logger (Logger): Logger instance.

    Notes:
        Run by ``.githooks/pre-commit`` after the GitFlow rules, in the top of the work tree of the current folder,
        with no argument:
            tidy_staged.py

        - It formats the staged Python files with the locked ruff and redraws the stale graph of every README folder
          above the staged files, then stages what it wrote, so that formatting and graphs are right before review.
        - **It never stages unstaged work**: a staged Python file that ruff would reformat and that has unstaged
          changes, or a stale graph whose folder has unstaged or untracked code, refuses the commit (exit 1) with
          the way out, one line each.
        - A missing ``ruff`` or ``uvx``, or a failed graphify, is a note: the commit goes through (exit 0).
        - Everything it prints goes to stderr, as git shows a hook's output; stdout stays empty.
        - ``ticket_tree.py finish`` commits with ``git commit-tree``, which runs no hook: ``DerivedFiles.refresh``
          does the same work in its clean tree.
    """

    USAGE: ClassVar[str] = "Usage: tidy_staged.py (run by .githooks/pre-commit, with no argument)."
    PREFIX: ClassVar[str] = "SimpleERP pre-commit:"

    def __init__(self, tidier: Optional[StagedTidier] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            tidier (Optional[StagedTidier]): Tidies the staged files. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.tidier = tidier if tidier else StagedTidier(logger=self.logger)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Tidy the staged files of the work tree of the current folder.

        Args:
            argv (List[str]): No argument.

        Returns:
            int: 0 when the commit may go on, 1 when it is refused, 2 when arguments are given.
        """
        if argv:
            self.logger.info("Refused the arguments of tidy_staged.py.")
            print(self.USAGE, file=sys.stderr)
            return 2
        try:
            root = self.tidier.top(Path.cwd())
        except (OSError, subprocess.CalledProcessError) as error:
            self.logger.warning("No work tree to tidy (%s).", type(error).__name__)
            print(f"{self.PREFIX} note: no git work tree here, nothing is tidied.", file=sys.stderr)
            return 0
        outcome = self.tidier.tidy(root)
        for name in outcome.formatted:
            print(f"{self.PREFIX} formatted and staged {name}.", file=sys.stderr)
        for folder in outcome.redrawn:
            print(f"{self.PREFIX} redrew and staged the graph of {folder}.", file=sys.stderr)
        for note in outcome.notes:
            print(f"{self.PREFIX} note: {note}", file=sys.stderr)
        if outcome.refusals:
            self.logger.info("Refused the commit: %d files or folders cannot be tidied.", len(outcome.refusals))
            for refusal in outcome.refusals:
                print(f"⛔ {self.PREFIX} {refusal}", file=sys.stderr)
            return 1
        return 0
