from __future__ import annotations

# Standard library imports
import argparse
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.tickets.ticket_spec_references import TicketSpecReferences


class TicketRefsCommand(HarnessCommand):
    """The command ``ticket_refs.py sync|check --ticket <ID>``: keep the 📚 Specifications of a ticket (TKT-2).

    Attributes:
        DESCRIPTION (str): What the command's help says it does.
        ACTIONS (Tuple[str, ...]): The two actions: write the sections, or check them.
        SYNC (str): The action that writes the sections.
        TICKET_PATTERN (re.Pattern[str]): A ticket ID, such as ``T1.07``.
        DOCUMENTS (Tuple[str, ...]): The documents of the ticket that hold the section.
        root (Path): The resolved root of the repository.
        logger (Logger): Logger instance.

    Notes:
        Keep the specification references of a ticket's documents (TKT-2).

        ``TICKET.md``, ``PLAN.md`` and ``PROGRESS.md`` always refer to the specification: ``sync`` copies the
        specification
        links of ``TICKET.md`` into a generated 📚 Specifications section of ``PLAN.md`` and ``PROGRESS.md``, and
        ``check``
        names every link that does not resolve and every section that is missing or out of date.

        Usage, from the repository root: ``python3 .claude/scripts/tickets/ticket_refs.py sync|check --ticket <ID>``
        prints
        nothing and exits 0 when all is well, prints each problem and exits 1 otherwise.

        - ``sync`` copies the specification links of ``TICKET.md`` into the 📚 Specifications section of
          ``PLAN.md`` and ``PROGRESS.md``, where they exist; ``check`` writes nothing and names each section that is
          missing or out of date. Both name every problem of the links of ``TICKET.md``.
        - The command prints nothing and exits 0 when all is well, prints one problem per line and exits 1 otherwise;
          ``argparse`` exits 2 on wrong arguments.
    """

    DESCRIPTION: ClassVar[str] = "Keep the specification references of a ticket's documents."
    ACTIONS: ClassVar[Tuple[str, ...]] = ("sync", "check")
    SYNC: ClassVar[str] = "sync"
    TICKET_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"T\d{1,2}\.\d{2}")
    DOCUMENTS: ClassVar[Tuple[str, ...]] = ("PLAN.md", "PROGRESS.md")

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            root (Optional[Path]): The root of the repository. Defaults to the one that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.root = (root if root else self.REPOSITORY).resolve()

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, argv: List[str]) -> argparse.Namespace:
        """Read the arguments of the command line.

        Args:
            argv (List[str]): The arguments.

        Returns:
            argparse.Namespace: The action (``command``) and the ticket (``ticket``).

        Notes:
            ``argparse`` prints the usage and exits 2 on wrong arguments, as the command always did.
        """
        parser = argparse.ArgumentParser(description=self.DESCRIPTION)
        parser.add_argument("command", choices=self.ACTIONS)
        parser.add_argument("--ticket", required=True)
        arguments = parser.parse_args(argv)
        if not self.TICKET_PATTERN.fullmatch(arguments.ticket):
            self.logger.info("Refused the ticket of ticket_refs.py: %r.", arguments.ticket)
            parser.error(f"Invalid ticket: {arguments.ticket!r}. Must look like T1.07.")
        return arguments

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Sync or check the 📚 Specifications sections of one ticket, and print the problems.

        Args:
            argv (List[str]): ``sync|check --ticket <ID>``.

        Returns:
            int: 0 when all is well, 1 when a problem was found.
        """
        arguments = self._parse(argv)
        folder = self.root / "docs" / "tickets" / arguments.ticket
        ticket_md = folder / "TICKET.md"
        if not ticket_md.is_file():
            print(f"{ticket_md.relative_to(self.root)}: the file does not exist.")
            return 1
        references = TicketSpecReferences(self.root)
        found = references.references(ticket_md)
        lines = [f"{ticket_md.relative_to(self.root)}: {problem}" for problem in found.problems]
        if found.links:
            block = references.section(found.links)
            for name in self.DOCUMENTS:
                path = folder / name
                if not path.is_file():
                    continue
                current = path.read_text(encoding="utf-8")
                wanted = references.with_section(current, block)
                if wanted == current:
                    continue
                if arguments.command == self.SYNC:
                    path.write_text(wanted, encoding="utf-8")
                    self.logger.info("Wrote the specifications section of %s.", path)
                elif references.START in current:
                    lines.append(
                        f"{path.relative_to(self.root)}: the 📚 Specifications section is out of date. Run sync."
                    )
                else:
                    lines.append(f"{path.relative_to(self.root)}: the 📚 Specifications section is missing. Run sync.")
        for line in lines:
            print(line)
        return 1 if lines else 0
