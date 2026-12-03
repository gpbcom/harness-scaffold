from __future__ import annotations

# Standard library imports
import re
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.tickets.ticket_checker import TicketChecker


class CheckTicketCommand(HarnessCommand):
    """The command ``check_ticket.py <ID> [--root <repo root>]``: check one ``TICKET.md`` (TKT-2, TKT-21).

    Attributes:
        ID_PATTERN (re.Pattern[str]): A ticket ID, such as ``T1.07``.
        ROOT_OPTION (str): The option that names another repository root.
        USAGE (str): What the command prints to stderr when its arguments are wrong.
        root (Path): The root of the repository read when ``--root`` is not given.
        logger (Logger): Logger instance.

    Notes:
        Check one ``TICKET.md`` against its template and the specifications (TKT-2, TKT-21).

        The title and status, the sections of the template in order, the Roadmap lines and their phase page, every
        specification ID (each the ID of a page of ``docs/specs/``), every relative link and anchor, the technical,
        screen
        and budget links, the Given, when, then of each acceptance criterion, and no placeholder or em dash left.

        Usage, from the repository root:
        ``python3 .claude/skills/ticket/scripts/check_ticket.py <ID> [--root <repo root>]``
        prints nothing and exits 0 for a valid ticket, prints each problem and exits 1 otherwise, and exits 2 on wrong
        arguments.

        The command prints nothing and exits 0 for a valid ticket, prints one problem per line and exits 1
        otherwise, and prints its usage to stderr and exits 2 when its arguments are wrong.
    """

    ID_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^T\d{1,2}\.\d{2}$")
    ROOT_OPTION: ClassVar[str] = "--root"
    USAGE: ClassVar[str] = "usage: check_ticket.py <ID> [--root <repo root>]"

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            root (Optional[Path]): The default root of the repository. Defaults to the one that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.root = root if root else self.REPOSITORY

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, argv: List[str]) -> Optional[Tuple[str, Path]]:
        """Return the ticket ID and the root the arguments name.

        Args:
            argv (List[str]): The arguments of the command line.

        Returns:
            Optional[Tuple[str, Path]]: The ID and the root, or ``None`` when the arguments are wrong.
        """
        self.logger.debug("Parse: %d argv.", len(argv))
        root = self.root
        args = list(argv)
        if self.ROOT_OPTION in args:
            index = args.index(self.ROOT_OPTION)
            if index + 1 >= len(args):
                return None
            root = Path(args[index + 1])
            del args[index : index + 2]
        if len(args) != 1 or not self.ID_PATTERN.match(args[0]):
            return None
        return args[0], root

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Check the ticket the arguments name and print its problems.

        Args:
            argv (List[str]): ``<ID> [--root <repo root>]``.

        Returns:
            int: 0 for a valid ticket, 1 when it has problems, 2 when the arguments are wrong.
        """
        parsed = self._parse(argv)
        if parsed is None:
            self.logger.info("Refused the arguments of check_ticket.py: %r.", argv)
            print(self.USAGE, file=sys.stderr)
            return 2
        ticket_id, root = parsed
        problems = TicketChecker(root).check_ticket(ticket_id)
        for problem in problems:
            print(problem)
        return 1 if problems else 0
