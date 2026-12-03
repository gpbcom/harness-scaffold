from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.kinds.code_check import CodeCheck
from bootstrap_harness.checks.kinds.layout.folder_counts import FolderCounts
from bootstrap_harness.checks.ticket_checks import TicketChecks


class StructureChecks(CodeCheck):
    """The folder limit, checked on the code as it will be once every open ticket is merged (TKT-6, TKT-16).

    Attributes:
        NAME (str): The name of the check.
        repository (CheckRepository): Reads the open tickets and their files.
        counts (FolderCounts): Counts the Python files of each folder.
        logger (Logger): Logger instance.

    Notes:
        - Each ticket's checks run in a clean tree with its own files only (TKT-6), so two tickets that each keep a
          folder at five Python files break the limit together, seen only by CI on the shared pull request (T0.18 and
          T0.19).
        - This check takes the files of ``HEAD``, adds every open ticket's own files from the main checkout and counts
          the Python files of each folder as ``tests/conventions/`` does. A folder over the limit fails when this
          ticket and another open ticket both have files in it; the failure goes to this ticket's files there.
        - It reads no changed file: the open tickets' files are its input.
    """

    NAME: ClassVar[str] = "structure with open tickets"

    def __init__(
        self,
        repository: Optional[CheckRepository] = None,
        counts: Optional[FolderCounts] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            repository (Optional[CheckRepository]): Reads the open tickets. Defaults to a new one.
            counts (Optional[FolderCounts]): Counts the Python files. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository else CheckRepository()
        self.counts = counts if counts else FolderCounts()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def apply(self, checks: TicketChecks, changed: List[str]) -> None:
        """Check the folder limit on the code as it will be once every open ticket is merged.

        Args:
            checks (TicketChecks): The checks of the ticket.
            changed (List[str]): The files the ticket changed, unused: the open tickets' files are read instead.
        """
        main = self.repository.main_checkout(checks.root)
        tickets = self.repository.open_ticket_files(main)
        others = sorted(ticket for ticket in tickets if ticket != checks.ticket)
        if not others:
            checks.skip(self.NAME, "no other ticket is open")
            return
        if not (checks.root / self.counts.CONVENTION_RULES).is_file():
            checks.skip(self.NAME, f"no {self.counts.CONVENTION_RULES} in the tree")
            return
        _, listed = checks.runner.run(["git", "ls-tree", "-r", "--name-only", "HEAD"], cwd=main)
        files = set(listed.splitlines())
        owners: Dict[str, List[str]] = {}
        for ticket, paths in tickets.items():
            for path in paths:
                owners.setdefault(path, []).append(ticket)
                if (main / path).is_file():
                    files.add(path)
                else:
                    files.discard(path)
        limit = self.counts.load_convention_rules(checks.root).FOLDER_LIMIT
        report: List[str] = []
        problems: List[Tuple[str, str]] = []
        for folder, paths in sorted(self.counts.python_file_counts(sorted(files), checks.root).items()):
            holders = sorted({ticket for path in paths for ticket in owners.get(path, [])})
            if len(paths) <= limit or checks.ticket not in holders or len(holders) < 2:
                continue
            shares = "; ".join(
                f"{ticket} has {', '.join(Path(p).name for p in paths if ticket in owners.get(p, []))}"
                for ticket in holders
            )
            committed = [Path(p).name for p in paths if p not in owners]
            text = (
                f"{folder} would hold {len(paths)} Python files once the open tickets {', '.join(holders)} are merged. "  # noqa: E501
                f"The limit is {limit} (AGENT.md, File shape): {shares}"
                + (f"; already committed: {', '.join(committed)}." if committed else ".")
            )
            report.append(text)
            problems += [(path, text) for path in paths if checks.ticket in owners.get(path, [])]
        checks.record(
            self.NAME, "\n".join(report) or f"No folder goes over the limit with {', '.join(others)}.", problems
        )
        self.logger.debug("Checked the folder limit with %d other open tickets.", len(others))
