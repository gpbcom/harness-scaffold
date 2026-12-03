from __future__ import annotations

# Standard library imports
import argparse
import json
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.models.exceptions import SETeamError
from bootstrap_harness.team.worktrees.team_worktrees import TeamWorktrees


class WorkerWorktreesCommand(HarnessCommand):
    """The command ``worker_worktrees.py <start|status>``: the worktrees and branches of a ticket's team.

    Attributes:
        PROGRAM (str): The name of the command in its usage.
        worktrees (TeamWorktrees): Makes and reads the team's worktrees.
        logger (Logger): Logger instance.

    Notes:
        Give each working role of a ticket's team its own worktree and branch, from the contract's starting commit.

        Applies BR-F25-24 (one role, one worktree, one starting commit), UC-F25-31 (build in isolated worktrees),
        FL-F25-08 and D567. ``start`` reads the facts of an approved work contract, creates one worktree and one branch
        per role that has tasks, all at the starting commit and never at the latest head, and writes the team record. A
        second run with the same contract keeps everything (TKT-23).

        Usage:
            worker_worktrees.py start --ticket <ID> --contract <path>
            worker_worktrees.py status --ticket <ID>

        It prints its JSON answer, or its error on standard error with exit code 1.
    """

    PROGRAM: ClassVar[str] = "worker_worktrees.py"

    def __init__(self, worktrees: Optional[TeamWorktrees] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            worktrees (Optional[TeamWorktrees]): Makes the worktrees. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.worktrees = worktrees if worktrees else TeamWorktrees()

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser of the two commands.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        self.logger.debug("Build the parser of the two commands.")
        parser = argparse.ArgumentParser(prog=self.PROGRAM, description="Worktrees and branches of a ticket's team.")
        commands = parser.add_subparsers(dest="command", required=True)
        start_parser = commands.add_parser("start", help="Create one worktree and branch per role with tasks.")
        start_parser.add_argument("--ticket", required=True)
        start_parser.add_argument("--contract", required=True)
        status_parser = commands.add_parser("status", help="Print the team record.")
        status_parser.add_argument("--ticket", required=True)
        return parser

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Create or read the team's worktrees and print the JSON answer.

        Args:
            argv (List[str]): The arguments of the command line.

        Returns:
            int: 0, or 1 when the team cannot be made or read.
        """
        args = self._parser().parse_args(argv)
        result: JsonTypes.Object
        try:
            if args.command == "start":
                result = self.worktrees.create(Path.cwd(), args.ticket, args.contract)
            else:
                result = self.worktrees.status(Path.cwd(), args.ticket)
        except (SETeamError, OSError) as error:
            self.logger.info("The command is refused: %s", type(error).__name__)
            print(f"error: {error}", file=sys.stderr)
            return 1
        print(json.dumps(result, indent=2))
        return 0
