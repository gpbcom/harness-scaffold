from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.importer.ticket_areas import TicketAreas


class AdoptionReach:
    """What a file given by ``adopt`` inside the ticket's areas brings with it, so that it stops no run (TKT-19).

    Attributes:
        README_PROBLEM (re.Pattern[str]): The problem ``check_plan.py`` names when no task owns a README, with its path.
        DOC_AGENT (str): The agent that writes the READMEs.
        areas (TicketAreas): The areas of the ticket.
        logger (Logger): Logger instance.

    Notes:
        - A file inside the areas is the ticket's to change, so no person judges its adoption. A file outside them
          keeps the stop for a plan change (TKT-11).
        - The one new problem an adoption inside the areas brings most often is the README of the folder it now
          touches: it is given to a doc-writer of the plan, or to the blocked task, so that the plan still passes
          ``check_plan.py``.
    """

    README_PROBLEM: ClassVar[re.Pattern[str]] = re.compile(r"^no task owns (\S+README\.md), ")
    DOC_AGENT: ClassVar[str] = "doc-writer"

    def __init__(self, areas: Optional[TicketAreas] = None, logger: Optional[Logger] = None) -> None:
        """Create the reach of an adoption.

        Args:
            areas (Optional[TicketAreas]): The areas of the ticket. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.areas = areas if areas else TicketAreas()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def inside(self, top: Path, ticket: str, names: Dict[str, str]) -> List[str]:
        """Return the files given that lie inside the ticket's areas.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            names (Dict[str, str]): Each file given, with its task.

        Returns:
            List[str]: The files inside the areas, sorted.
        """
        areas = self.areas.areas(top, ticket)
        found = sorted(name for name in names if self.areas.holds(areas, name))
        self.logger.debug("%d of %d files given lie inside the areas of %s.", len(found), len(names), ticket)
        return found

    def readmes(self, problems: List[str]) -> List[str]:
        """Return the READMEs the problems of a plan ask an owner for.

        Args:
            problems (List[str]): The problems of ``check_plan.py``.

        Returns:
            List[str]: The README paths.
        """
        found = [match.group(1) for match in map(self.README_PROBLEM.match, problems) if match]
        self.logger.debug("%d READMEs need an owner.", len(found))
        return found

    def writer(self, tasks: List[JsonTypes.Object], task: str) -> str:
        """Return the task that writes a README an adoption brought: a doc-writer of the plan, or the blocked task.

        Args:
            tasks (List[JsonTypes.Object]): The tasks of the plan.
            task (str): The blocked task.

        Returns:
            str: The task ID.
        """
        found = next((str(item.get("id")) for item in tasks if item.get("agent") == self.DOC_AGENT), task)
        self.logger.debug("A README brought by an adoption of %s goes to %s.", task, found)
        return found
