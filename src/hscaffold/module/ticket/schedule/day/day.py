from __future__ import annotations

# Standard library imports
from datetime import date, timedelta
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan


class WorkingDays:
    """The working days of a schedule, Monday to Friday.

    Attributes:
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the calendar of working days.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def days(self, start: date, count: int) -> List[str]:
        """Return the first working days from a day, that day included when it is one.

        Args:
            start (date): The first day looked at.
            count (int): How many days.

        Returns:
            List[str]: The days as ISO dates.
        """
        found: List[str] = []
        day = start
        while len(found) < count:
            if day.weekday() < 5:
                found.append(day.isoformat())
            day += timedelta(days=1)
        self.logger.debug("Listed %d working days from %s.", len(found), start)
        return found

    def day(self, plan: RoadmapPlan, hours: float) -> str:
        """Return the working day an hour of a plan falls on.

        Args:
            plan (RoadmapPlan): The plan, whose calendar is not empty.
            hours (float): The hour, counted from the start of the schedule.

        Returns:
            str: The day as an ISO date, the last of the calendar at most.
        """
        return plan.calendar[min(len(plan.calendar) - 1, int(hours / plan.graph.hours.per_day_h + 1e-6))]
