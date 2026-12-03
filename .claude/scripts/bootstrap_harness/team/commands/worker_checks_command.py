from __future__ import annotations

# Standard library imports
import argparse
import json
import subprocess
import sys
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.team_git import TeamGit
from bootstrap_harness.team.team_record import TeamRecord


class WorkerChecksCommand(HarnessCommand):
    """The command ``worker_checks.py <run|list>``: the checks a team worker runs, with their exit codes.

    Attributes:
        PROGRAM (str): The name of the command in its usage.
        record (TeamRecord): The team record.
        git (TeamGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        Record each check a team worker runs, with its command, exit code and commit (UC-F25-31, UC-F25-32, BR-F25-25).

        Usage, from a team worktree:
            python3 .claude/scripts/team/worker_checks.py run  --ticket T1.10 --command "<string>"
            python3 .claude/scripts/team/worker_checks.py list --ticket T1.10

        ``run`` runs the string through the shell at the worktree root, appends it to the role's ``checks.json`` and
        exits with the command's own exit code, a failed run recorded too. ``list`` prints the role and its recorded
        checks.
    """

    PROGRAM: ClassVar[str] = "worker_checks.py"

    def __init__(
        self, record: Optional[TeamRecord] = None, git: Optional[TeamGit] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the command.

        Args:
            record (Optional[TeamRecord]): The team record. Defaults to a new one.
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.git = git if git else TeamGit()
        self.record = record if record else TeamRecord(self.git)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser of the two commands.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        self.logger.debug("Build the parser of the two commands.")
        root = argparse.ArgumentParser(prog=self.PROGRAM, description="Record the checks a team worker runs.")
        commands = root.add_subparsers(dest="command_name", required=True)
        run = commands.add_parser("run", help="Run a check and record it.")
        run.add_argument("--ticket", required=True)
        run.add_argument("--command", required=True)
        listing = commands.add_parser("list", help="Print the recorded checks.")
        listing.add_argument("--ticket", required=True)
        return root

    def _worktree_role(self, ticket: str) -> Optional[Dict[str, str]]:
        """Return the marker and top of this worktree for the ticket, or print why on stderr.

        Args:
            ticket (str): The ticket ID.

        Returns:
            Optional[Dict[str, str]]: The marker with its ``top``, or ``None`` when this is no worktree of the team.
        """
        code, out = self.git.git(Path.cwd(), "rev-parse", "--show-toplevel", check=False)
        marker = self.record.read_marker(Path(out.strip())) if code == 0 and out.strip() else None
        if marker is None:
            self.logger.info("This folder is not a team worktree.")
            print("This folder is not a team worktree: it has no role marker.", file=sys.stderr)
            return None
        if marker.get("ticket") != ticket:
            self.logger.info("This worktree belongs to another ticket.")
            print(f"This worktree belongs to {marker.get('ticket')}, not to {ticket}.", file=sys.stderr)
            return None
        found: Dict[str, str] = dict(marker)
        found["top"] = out.strip()
        return found

    def _run_check(self, ticket: str, command: str) -> int:
        """Run the command at the worktree root, record it and return its exit code.

        Args:
            ticket (str): The ticket ID.
            command (str): The shell command.

        Returns:
            int: The exit code of the command, or 1 when this is no worktree of the team.
        """
        marker = self._worktree_role(ticket)
        if marker is None:
            return 1
        top = Path(marker["top"])
        completed = subprocess.run(command, shell=True, cwd=top, check=False)
        entry: JsonTypes.Object = {
            "command": command,
            "exit_code": completed.returncode,
            "commit": self.git.git(top, "rev-parse", "HEAD")[1].strip(),
            "at": datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z"),
        }
        self.record.append_entry(self.record.checks_path(top, ticket, marker["role"]), entry)
        self.logger.info("Recorded a check of %s: exit code %d.", marker["role"], completed.returncode)
        return completed.returncode

    def _list_checks(self, ticket: str) -> int:
        """Print the role and its recorded checks as JSON.

        Args:
            ticket (str): The ticket ID.

        Returns:
            int: 0, or 1 when this is no worktree of the team.
        """
        self.logger.debug("Print the role and its recorded checks as JSON.")
        marker = self._worktree_role(ticket)
        if marker is None:
            return 1
        top = Path(marker["top"])
        checks: List[JsonTypes.Object] = self.record.read_entries(self.record.checks_path(top, ticket, marker["role"]))
        print(json.dumps({"role": marker["role"], "checks": checks}, indent=2))
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run one command and return its exit code.

        Args:
            argv (List[str]): The arguments of the command line.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Run one command and return its exit code.")
        args = self._parser().parse_args(argv)
        if args.command_name == "run":
            return self._run_check(args.ticket, args.command)
        return self._list_checks(args.ticket)
