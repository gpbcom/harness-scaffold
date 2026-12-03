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
from bootstrap_harness.repair.models.exceptions import SERepairError, SERepairEscalation
from bootstrap_harness.repair.repair_actions import RepairActions
from bootstrap_harness.verification.models.exceptions import SEVerificationError
from bootstrap_harness.verification.storage.verification_git import VerificationGit


class RepairCommand(HarnessCommand):
    """The command ``repair.py <open|assign|escalate|start|handoff|status>``: repair a rejected candidate commit.

    Attributes:
        PROGRAM (str): The name of the command in its usage.
        actions (RepairActions): What each command does.
        git (VerificationGit): Finds the checkout.
        logger (Logger): Logger instance.

    Notes:
        The repair of a rejected candidate commit of an agent team's run (UC-F25-35, BR-F25-28, BR-F25-23, D567).

        A rejected verification opens at most two repair cycles. Each finding goes to the role that owns its file in the
        work contract, and a finding that no role owns asks for a new contract version. A Blocked verification, a third
        rejection and a finding that contradicts the contract go to the maintainer, never to a worker.

        The state of a ticket lives in ``<git common dir>/erp/<ticket>/repairs.json`` and its escalations in
        ``blockers.json`` beside it. Verification records are only read: the repaired commit is verified by
        ``verification.py open --cycle <n>``. The commands are ``open``, ``assign``, ``escalate``, ``start``,
        ``handoff`` and ``status``. The last line of standard output is a JSON object. The exit code is 0 when done, 1
        when refused (the object then has a ``refused`` key) and 2 on a usage error.
    """

    PROGRAM: ClassVar[str] = "repair.py"

    def __init__(
        self,
        actions: Optional[RepairActions] = None,
        git: Optional[VerificationGit] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            actions (Optional[RepairActions]): What each command does. Defaults to a new one.
            git (Optional[VerificationGit]): Finds the checkout. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.git = git if git else VerificationGit()
        self.actions = actions if actions else RepairActions(self.git)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser of the six commands.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        self.logger.debug("Build the parser of the six commands.")
        parser = argparse.ArgumentParser(
            prog=self.PROGRAM, description="Repair a rejected candidate commit, in at most two cycles."
        )
        commands = parser.add_subparsers(dest="command", required=True)
        for name in ("open", "assign", "escalate", "start", "handoff", "status"):
            sub = commands.add_parser(name)
            sub.add_argument("--ticket", required=True)
            if name in ("open", "start"):
                sub.add_argument("--contract", required=True)
            elif name == "assign":
                sub.add_argument("--finding", required=True)
                sub.add_argument("--file", action="append", required=True)
            elif name == "escalate":
                sub.add_argument("--finding", required=True)
                sub.add_argument("--reason", required=True)
            elif name == "handoff":
                sub.add_argument("--role", required=True)
                sub.add_argument("--base", required=True)
                sub.add_argument("--head", required=True)
        return parser

    def _dispatch(self, top: Path, args: argparse.Namespace) -> JsonTypes.Object:
        """Run the command the arguments name.

        Args:
            top (Path): The checkout.
            args (argparse.Namespace): The arguments.

        Returns:
            JsonTypes.Object: The result.
        """
        self.logger.debug("Run the command the arguments name.")
        actions = self.actions
        match args.command:
            case "open":
                return actions.open_cycle(top, args.ticket, args.contract)
            case "assign":
                return actions.assign(top, args.ticket, args.finding, args.file)
            case "escalate":
                return actions.escalate(top, args.ticket, args.finding, args.reason)
            case "start":
                return actions.start_cycle(top, args.ticket, args.contract)
            case "handoff":
                return actions.handoff(top, args.ticket, args.role, args.base, args.head)
            case _:
                return actions.status(top, args.ticket)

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
            top = self.git.top_of(Path.cwd())
            print(json.dumps(self._dispatch(top, args), ensure_ascii=False))
        except SERepairEscalation as error:
            self.logger.info("The work goes to the maintainer.")
            print(json.dumps({"refused": str(error), **error.blocker}, ensure_ascii=False))
            return 1
        except (SERepairError, SEVerificationError) as error:
            self.logger.info("The command is refused: %s", error)
            print(json.dumps({"refused": str(error)}, ensure_ascii=False))
            return 1
        return 0
