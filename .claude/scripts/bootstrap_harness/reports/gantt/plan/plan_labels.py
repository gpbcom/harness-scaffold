from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional


class PlanLabels:
    """The words and dates the parallel plan's outputs show.

    Attributes:
        SCENARIO_NAMES (Dict[str, str]): The title of each known scenario.
        MONTHS (List[str]): The short names of the months.
        GROUP_TITLES (Dict[str, str]): The title, with its icon, of each known group of external items.
        logger (Logger): Logger instance.
    """

    SCENARIO_NAMES: ClassVar[Dict[str, str]] = {
        "serial": "One ticket at a time",
        "k2": "2 tickets at once",
        "k3": "3 tickets at once",
        "k4": "4 tickets at once",
        "k4_light": "4 at once, lighter review",
        "k6_light": "6 at once, lighter review",
    }
    MONTHS: ClassVar[List[str]] = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    GROUP_TITLES: ClassVar[Dict[str, str]] = {
        "partners": "🤝 Partners and providers",
        "companies": "🏢 Real companies",
        "certifications": "📜 Certifications",
        "milestones": "🏆 Milestones",
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the labels.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def scenario_name(self, name: str) -> str:
        """Return the title of a scenario, or its own name when it has none.

        Args:
            name (str): The scenario's name in the graph.

        Returns:
            str: Its title.
        """
        return self.SCENARIO_NAMES.get(name, name)

    def group_title(self, group: str) -> str:
        """Return the title of a group of external items, with its icon.

        Args:
            group (str): The group's name in the graph.

        Returns:
            str: Its title.
        """
        return self.GROUP_TITLES.get(group, f"📌 {group.replace('_', ' ').replace('-', ' ').capitalize()}")

    def human_date(self, iso: str, year: bool = False) -> str:
        """Write an ISO date as ``7 Dec`` or ``7 Dec 2026``.

        Args:
            iso (str): The date, ``YYYY-MM-DD``.
            year (bool): Whether to add the year.

        Returns:
            str: The date for a reader.
        """
        self.logger.debug("Writing an ISO date as ``7 Dec`` or ``7 Dec 2026``.")
        y, m, d = (int(part) for part in iso.split("-"))
        return f"{d} {self.MONTHS[m - 1]}" + (f" {y}" if year else "")
