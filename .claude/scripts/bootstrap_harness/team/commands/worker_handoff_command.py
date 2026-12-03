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
from bootstrap_harness.team.handoffs.handoff_checker import HandoffChecker
from bootstrap_harness.team.handoffs.handoff_store import HandoffStore
from bootstrap_harness.team.models.exceptions import SETeamError
from bootstrap_harness.team.team_git import TeamGit


class WorkerHandoffCommand(HarnessCommand):
    """The command ``worker_handoff.py <submit|check|accepted>``: submit and check a worker's handoff.

    Attributes:
        PROGRAM (str): The name of the command in its usage.
        USAGE (str): The description printed by ``--help``.
        git (TeamGit): Runs git.
        store (HandoffStore): The handoff files.
        checker (HandoffChecker): Gives the verdict on a handoff.
        logger (Logger): Logger instance.

    Notes:
        Submit and check a worker's handoff: Accepted, Refused or Blocked (BR-F25-25, BR-F25-24, BR-F25-22, UC-F25-32).

        The check is deterministic: it reads the team record, the branch and the recorded runs, and never a model's
        word. Integration takes only the handoffs this command lists as Accepted, so nothing of a refused handoff is
        integrated.

        Usage:
            worker_handoff.py submit --ticket <ID> --file <path>
            worker_handoff.py check --ticket <ID> --role <role>
            worker_handoff.py accepted --ticket <ID>

        It prints a JSON object and exits 0 (``check`` exits 1 for a handoff that is not Accepted), or prints the error
        on standard error and exits 2.
    """

    PROGRAM: ClassVar[str] = "worker_handoff.py"
    USAGE: ClassVar[str] = """\
Submit and check a worker's handoff: Accepted, Refused or Blocked (BR-F25-25, BR-F25-24, BR-F25-22, UC-F25-32).

The check is deterministic: it reads the team record, the branch and the recorded runs, and never a model's word.
Integration takes only the handoffs this script lists as Accepted, so nothing of a refused handoff is integrated.

Usage:
    worker_handoff.py submit --ticket <ID> --file <path>
    worker_handoff.py check --ticket <ID> --role <role>
    worker_handoff.py accepted --ticket <ID>
"""

    def __init__(
        self,
        git: Optional[TeamGit] = None,
        store: Optional[HandoffStore] = None,
        checker: Optional[HandoffChecker] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            store (Optional[HandoffStore]): The handoff files. Defaults to a new one.
            checker (Optional[HandoffChecker]): Gives the verdict. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.git = git if git else TeamGit()
        self.store = store if store else HandoffStore()
        self.checker = checker if checker else HandoffChecker()

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser of the three commands.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        self.logger.debug("Build the parser of the three commands.")
        root = argparse.ArgumentParser(
            prog=self.PROGRAM, description=self.USAGE, formatter_class=argparse.RawDescriptionHelpFormatter
        )
        commands = root.add_subparsers(dest="command", required=True)
        for name in ("submit", "check", "accepted"):
            command = commands.add_parser(name)
            command.add_argument("--ticket", required=True)
            if name == "submit":
                command.add_argument("--file", required=True)
            if name == "check":
                command.add_argument("--role", required=True)
        return root

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run one command and return its exit code.

        Args:
            argv (List[str]): The arguments of the command line.

        Returns:
            int: 0, 1 for a handoff that is not Accepted, or 2 when the command is refused.
        """
        args = self._parser().parse_args(argv)
        try:
            top = self.git.top_of(Path.cwd())
            if args.command == "submit":
                print(json.dumps(self.store.submit(top, args.ticket, args.file)))
                return 0
            if args.command == "check":
                result = self.checker.check(top, args.ticket, args.role)
                print(json.dumps(result))
                return 0 if result["state"] == HandoffChecker.ACCEPTED else 1
            print(json.dumps(self.checker.accepted(top, args.ticket)))
            return 0
        except SETeamError as error:
            self.logger.info("The command is refused: %s", type(error).__name__)
            print(str(error), file=sys.stderr)
            return 2
