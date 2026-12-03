from __future__ import annotations

# Standard library imports
import argparse
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.models.exceptions import SEVerificationError
from bootstrap_harness.verification.verification_actions import VerificationActions


class VerificationCommand(HarnessCommand):
    """The command ``verification.py <open|sync|run|blocked|guard|verdict|show>``: verify one candidate commit.

    Attributes:
        PROGRAM (str): The name of the command in its usage.
        TIMEOUT_S (int): The longest each check runs by default, in seconds.
        actions (VerificationActions): What each command does.
        logger (Logger): Logger instance.

    Notes:
        - The verification of one candidate commit of an agent team's run (E-F25-22, UC-F25-34, BR-F25-27, D567).
        - One record per candidate commit lives in ``<git common dir>/erp/<ticket>/verifications/<n>.json``, with the
          evidence of its checks in ``.../erp/<ticket>/evidence/<n>/``. Nothing is ever a tracked file. The commands
          are ``open`` and ``sync`` (the release engineer), ``run``, ``blocked`` and ``guard`` (the test engineer),
          ``verdict`` (the code reviewer) and ``show``. The last line of standard output is a JSON object. The exit
          code is 0 when done, 1 when refused (the object then has a ``refused`` key) and 2 on a usage error.
    """

    PROGRAM: ClassVar[str] = "verification.py"
    TIMEOUT_S: ClassVar[int] = 900

    def __init__(self, actions: Optional[VerificationActions] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            actions (Optional[VerificationActions]): What each command does. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.actions = actions if actions else VerificationActions()

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser of the seven commands.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        parser = argparse.ArgumentParser(
            prog=self.PROGRAM, description="Verify one candidate commit of an agent team's run."
        )
        commands = parser.add_subparsers(dest="command", required=True)
        for name in ("open", "run", "blocked", "guard", "verdict", "sync", "show"):
            sub = commands.add_parser(name)
            sub.add_argument("--ticket", required=True)
            if name == "open":
                sub.add_argument("--commit", required=True)
                sub.add_argument("--contract", required=True)
                sub.add_argument("--cycle", default="0")
            elif name == "run":
                sub.add_argument("--contract", required=True)
                sub.add_argument("--timeout", type=int, default=self.TIMEOUT_S)
            elif name == "blocked":
                sub.add_argument("--check", required=True)
                sub.add_argument("--reason", required=True)
            elif name == "verdict":
                sub.add_argument("--commit", required=True)
                sub.add_argument("--verdict", required=True, choices=["PASS", "CHANGES_REQUESTED"])
                sub.add_argument("--findings")
                sub.add_argument("--findings-json")
            elif name == "sync":
                where = sub.add_mutually_exclusive_group(required=True)
                where.add_argument("--head")
                where.add_argument("--branch")
                sub.add_argument("--contract")
        self.logger.debug("Built the parser of the seven commands.")
        return parser

    def _dispatch(self, top: Path, args: argparse.Namespace) -> JsonTypes.Object:
        """Run the command the arguments name.

        Args:
            top (Path): The checkout.
            args (argparse.Namespace): The arguments.

        Returns:
            JsonTypes.Object: The result.
        """
        actions = self.actions
        self.logger.debug("Dispatching the command %s.", args.command)
        match args.command:
            case "open":
                return actions.open_candidate(top, args.ticket, args.commit, args.contract, args.cycle)
            case "run":
                return actions.check_candidate(top, args.ticket, args.contract, args.timeout)
            case "blocked":
                return actions.block(top, args.ticket, args.check, args.reason)
            case "guard":
                return actions.guard_checkout(top, args.ticket)
            case "verdict":
                return actions.verdict(top, args.ticket, args.commit, args.verdict, args.findings, args.findings_json)
            case "sync":
                return actions.sync(top, args.ticket, args.head, args.branch, args.contract)
            case _:
                return actions.show(top, args.ticket)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the command and print its result as the last line of standard output.

        Args:
            argv (List[str]): The arguments of the command line.

        Returns:
            int: 0 when done, 1 when refused.
        """
        args = self._parser().parse_args(argv)
        try:
            top = self.actions.git.top_of(Path.cwd())
            print(json.dumps(self._dispatch(top, args), ensure_ascii=False))
        except SEVerificationError as error:
            self.logger.info("The command is refused: %s", error)
            print(json.dumps({"refused": str(error)}, ensure_ascii=False))
            return 1
        return 0
