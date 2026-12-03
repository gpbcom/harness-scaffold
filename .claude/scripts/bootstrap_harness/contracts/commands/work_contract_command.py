from __future__ import annotations

# Standard library imports
import argparse
import json
import sys
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.contracts.contract_builder import ContractBuilder
from bootstrap_harness.contracts.contract_checker import ContractChecker
from bootstrap_harness.contracts.contract_files import ContractFiles
from bootstrap_harness.contracts.contract_lifecycle import ContractLifecycle
from bootstrap_harness.contracts.contract_renderer import ContractRenderer
from bootstrap_harness.contracts.models.exceptions import SEContractRefusedError, SEContractTransitionRefusedError
from bootstrap_harness.models.json_types import JsonTypes


class WorkContractCommand(HarnessCommand):
    """The command ``work_contract.py <build|check|propose|decide|change|gate|render|...>``: a ticket's work contract.

    Attributes:
        COMMANDS (Dict[str, List[str]]): The required options of each sub-command.
        files (ContractFiles): Reads and writes the json files.
        builder (ContractBuilder): Builds a Draft contract.
        checker (ContractChecker): Checks a contract.
        lifecycle (ContractLifecycle): Moves a contract through its lifecycle.
        renderer (ContractRenderer): Renders a contract as Markdown.
        logger (Logger): Logger instance.

    Notes:
        Command line over the work contract of a ticket (UC-F25-29, UC-F25-30, BR-F25-22, BR-F25-23).

        Usage:
            work_contract.py build --graph <PLAN.md or .json> --ticket <json> --study-note <json> [--roles <json>]
                --starting-commit <sha> --owner <login> --out <file> [--now <ISO time>]
            work_contract.py check --contract <file> [--now <ISO time>]
            work_contract.py propose --contract <file> [--now <ISO time>]
            work_contract.py decide --contract <file> --decision <json> [--now <ISO time>]
            work_contract.py change --contract <file> --revised <file> --actor-role <role> [--now <ISO time>]
            work_contract.py gate --contract <file> --ticket <json with labels and status> [--now <ISO time>]
            work_contract.py render --contract <file> [--now <ISO time>]
            work_contract.py terms
            work_contract.py digest --contract <file>
            work_contract.py read --body <file>
            work_contract.py outcome --contract <file> --decision <json> [--now <ISO time>]
            work_contract.py verdict --contract <file> --ticket <json with labels and status>

        Exit codes: 0 done, 1 refused or flagged, 2 usage error, 3 refused and the run must stop.

        ``terms``, ``digest``, ``read``, ``outcome`` and ``verdict`` print one JSON object on stdout and exit 0 once
        they printed it, whatever the contract's answer, for a caller that cannot import ``bootstrap_harness``
        (``erp_ci``'s ``work_contract_github.py``, which runs this command as a child process):

        - ``terms``: ``marker`` (the line that opens a contract in a comment), ``approval_label``, ``ready`` (the status
          a ticket starts in) and ``approved`` (the state of an approved contract).
        - ``digest``: ``digest``, the SHA-256 of the contract's content.
        - ``read``: ``contract``, the contract a comment's text holds, or ``null``.
        - ``outcome``: the outcome of a decision (``contract``, ``result``, ``stop_run``, ``reasons``), writing nothing.
        - ``verdict``: the gate's answer (``may_start``, ``reasons``).

        Without ``--roles``, the role of each agent comes from ``.claude/roles.json`` (the roles of T1.05), where each
        active role lists its agents. A ``--roles`` file is a flat json object of agent to role and replaces that
        mapping. The work is ``WorkContractCommand`` of ``bootstrap_harness.contracts``.

        - UC-F25-29, UC-F25-30, BR-F25-22, BR-F25-23.
        - Exit codes: 0 done, 1 refused or flagged, 2 usage error, 3 refused and the run must stop.
        - **The JSON sub-commands and ``render`` are the only way ``erp_ci`` reaches the contract's rules**: ``erp_ci``
          never imports ``bootstrap_harness``, so the marker, the label, the Ready status, the approved state, the
          digest, the rendering and the reading of a comment, a decision and the gate are answered here, from the
          classes that own them, never copied into ``erp_ci``.
        - Their stdout is one JSON line, the interface its caller parses: logs only ever go to stderr.
    """

    COMMANDS: ClassVar[Dict[str, List[str]]] = {
        "build": ["graph", "ticket", "study-note", "starting-commit", "owner", "out"],
        "check": ["contract"],
        "propose": ["contract"],
        "decide": ["contract", "decision"],
        "change": ["contract", "revised", "actor-role"],
        "gate": ["contract", "ticket"],
        "render": ["contract"],
        "terms": [],
        "digest": ["contract"],
        "read": ["body"],
        "outcome": ["contract", "decision"],
        "verdict": ["contract", "ticket"],
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.files = ContractFiles(self.REPOSITORY / ".claude" / "roles.json")
        self.builder = ContractBuilder()
        self.checker = ContractChecker()
        self.lifecycle = ContractLifecycle(self.checker)
        self.renderer = ContractRenderer()

    ############################
    # Internal Helpers Methods #
    ############################

    def _say(self, message: str) -> None:
        """Write a message to stderr.

        Args:
            message (str): The message.
        """
        sys.stderr.write(message.rstrip("\n") + "\n")

    def _print_json(self, value: JsonTypes.Object) -> None:
        """Print one JSON object on one line of stdout, non-ASCII kept.

        Args:
            value (JsonTypes.Object): The object.
        """
        sys.stdout.write(json.dumps(value, ensure_ascii=False) + "\n")

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser, one sub-command each, every one with ``--now``.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        self.logger.debug("Build the parser, one sub-command each, every one with ``--now``.")
        parser = argparse.ArgumentParser(prog="work_contract.py", description="Work contract of a ticket.")
        commands = parser.add_subparsers(dest="command", required=True)
        for name, options in self.COMMANDS.items():
            command = commands.add_parser(name)
            for option in options:
                command.add_argument(f"--{option}", required=True)
            if name == "build":
                command.add_argument("--roles")
            command.add_argument("--now")
        return parser

    def _build(self, args: argparse.Namespace) -> int:
        """Build a Draft contract and write it, or write nothing when it is refused.

        Args:
            args (argparse.Namespace): The arguments.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Build a Draft contract and write it, or write nothing when it is refused.")
        graph = self.files.read_graph(args.graph)
        ticket = self.files.read_dict(args.ticket)
        note = self.files.read_dict(args.study_note)
        roles = self.files.read_roles(args.roles)
        try:
            contract = self.builder.build(graph, ticket, note, roles, args.starting_commit, args.owner)
        except SEContractRefusedError as error:
            self._say(str(error))
            return 1
        self.files.write_contract(args.out, contract)
        return 0

    def _check(self, args: argparse.Namespace) -> int:
        """Print each error and flag, and exit 1 on an error or a flag not accepted.

        Args:
            args (argparse.Namespace): The arguments.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Print each error and flag, and exit 1 on an error or a flag not accepted.")
        checked = self.checker.check(self.files.read_dict(args.contract))
        problems = 0
        for error in checked["errors"]:
            sys.stdout.write(f"Error: {error}\n")
            problems += 1
        for flag in checked["flags"]:
            state = "accepted" if flag["accepted"] else "open"
            sys.stdout.write(f"Flag ({flag['kind']}, {state}): {flag['message']}\n")
            if not flag["accepted"]:
                problems += 1
        return 1 if problems else 0

    def _propose(self, args: argparse.Namespace, now: str) -> int:
        """Move the contract to Proposed, in place.

        Args:
            args (argparse.Namespace): The arguments.
            now (str): The time.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Move the contract to Proposed, in place.")
        try:
            proposed = self.lifecycle.propose(self.files.read_dict(args.contract), now)
        except SEContractTransitionRefusedError as error:
            self._say(str(error))
            return 1
        self.files.write_contract(args.contract, proposed)
        return 0

    def _decide(self, args: argparse.Namespace, now: str) -> int:
        """Apply a decision in place, audited even when refused: exit 3 when the run must stop.

        Args:
            args (argparse.Namespace): The arguments.
            now (str): The time.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Apply a decision in place, audited even when refused.")
        outcome = self.lifecycle.decide(self.files.read_dict(args.contract), self.files.read_dict(args.decision), now)
        self.files.write_contract(args.contract, outcome["contract"])
        if outcome["result"] == "applied":
            return 0
        for reason in outcome["reasons"]:
            self._say(str(reason))
        return 3 if outcome["stop_run"] else 1

    def _change(self, args: argparse.Namespace, now: str) -> int:
        """Replace the content of the contract, in place.

        Args:
            args (argparse.Namespace): The arguments.
            now (str): The time.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Replace the content of the contract, in place.")
        try:
            changed = self.lifecycle.change(
                self.files.read_dict(args.contract), self.files.read_dict(args.revised), args.actor_role, now
            )
        except SEContractTransitionRefusedError as error:
            self._say(str(error))
            return 1
        self.files.write_contract(args.contract, changed)
        return 0

    def _gate(self, args: argparse.Namespace) -> int:
        """Exit 0 when workers may start, else 1 with the reasons.

        Args:
            args (argparse.Namespace): The arguments.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Exit 0 when workers may start, else 1 with the reasons.")
        ticket = self.files.read_dict(args.ticket)
        labels = [str(label) for label in ticket.get("labels") or []]
        answer = self.lifecycle.gate(self.files.read_dict(args.contract), labels, str(ticket.get("status") or ""))
        if answer["may_start"]:
            return 0
        for reason in answer["reasons"]:
            self._say(str(reason))
        return 1

    def _render(self, args: argparse.Namespace) -> int:
        """Print the contract as markdown.

        Args:
            args (argparse.Namespace): The arguments.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Print the contract as markdown.")
        sys.stdout.write(self.renderer.render_markdown(self.files.read_dict(args.contract)).rstrip("\n") + "\n")
        return 0

    def _terms(self) -> int:
        """Print the marker of a contract comment, the approval label, the Ready status and the approved state, as JSON.

        Returns:
            int: The exit code, 0.
        """
        self.logger.debug("Print the marker of a contract comment.")
        self._print_json(
            {
                "marker": self.renderer.MARKER,
                "approval_label": self.lifecycle.APPROVAL_LABEL,
                "ready": self.lifecycle.READY,
                "approved": self.lifecycle.APPROVED,
            }
        )
        return 0

    def _digest(self, args: argparse.Namespace) -> int:
        """Print the digest of the contract's content, as JSON.

        Args:
            args (argparse.Namespace): The arguments.

        Returns:
            int: The exit code, 0.
        """
        self.logger.debug("Print the digest of the contract's content, as JSON.")
        self._print_json({"digest": self.lifecycle.digest(self.files.read_dict(args.contract))})
        return 0

    def _read(self, args: argparse.Namespace) -> int:
        """Print the contract that the text of a comment holds, or ``null``, as JSON.

        Args:
            args (argparse.Namespace): The arguments.

        Returns:
            int: The exit code, 0 once printed, 1 when the file cannot be read.
        """
        try:
            text = Path(args.body).read_text(encoding="utf-8")
        except OSError as error:
            self.logger.info("Cannot read the comment file %s: %s.", args.body, type(error).__name__)
            self._say(f"Cannot read the comment file {args.body}: {error}.")
            return 1
        self._print_json({"contract": self.renderer.read_markdown(text)})
        return 0

    def _outcome(self, args: argparse.Namespace, now: str) -> int:
        """Print the outcome of a decision, as JSON, and write nothing.

        Args:
            args (argparse.Namespace): The arguments.
            now (str): The time.

        Returns:
            int: The exit code, 0 once printed, whether the decision is applied or refused.
        """
        self.logger.debug("Print the outcome of a decision, as JSON, and write nothing.")
        outcome = self.lifecycle.decide(self.files.read_dict(args.contract), self.files.read_dict(args.decision), now)
        self._print_json(outcome)
        return 0

    def _verdict(self, args: argparse.Namespace) -> int:
        """Print whether workers may start and why not, as JSON.

        Args:
            args (argparse.Namespace): The arguments.

        Returns:
            int: The exit code, 0 once printed, whether the gate is open or closed.
        """
        self.logger.debug("Print whether workers may start and why not, as JSON.")
        ticket = self.files.read_dict(args.ticket)
        labels = [str(label) for label in ticket.get("labels") or []]
        answer = self.lifecycle.gate(self.files.read_dict(args.contract), labels, str(ticket.get("status") or ""))
        self._print_json(answer)
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the sub-command named on the command line.

        Args:
            argv (List[str]): The arguments of the command line, without the program name.

        Returns:
            int: The exit code.
        """
        self.logger.debug("Run the sub-command named on the command line.")
        try:
            args = self._parser().parse_args(argv)
        except SystemExit as error:
            return int(error.code) if isinstance(error.code, int) else 2
        now = args.now or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            match args.command:
                case "build":
                    return self._build(args)
                case "check":
                    return self._check(args)
                case "propose":
                    return self._propose(args, now)
                case "decide":
                    return self._decide(args, now)
                case "change":
                    return self._change(args, now)
                case "gate":
                    return self._gate(args)
                case "render":
                    return self._render(args)
                case "terms":
                    return self._terms()
                case "digest":
                    return self._digest(args)
                case "read":
                    return self._read(args)
                case "outcome":
                    return self._outcome(args, now)
                case _:
                    return self._verdict(args)
        except ValueError as error:
            self._say(str(error))
            return 1
