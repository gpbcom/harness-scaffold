from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Tuple


class TaskOrder:
    """The order of the task IDs of a plan: ``K01`` to ``K99``, then ``K100`` and on, by their number (TKT-3).

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - **A task ID is ``K`` and two or more digits**, so that a plan can grow past ``K99``: T7.05's plan grew to
          ``K115`` on 2026-12-23. Sorted as text, ``K100`` would come before ``K11``.
        - The key is the ID's length, then its text: IDs of two digits come first, in their order, then those of
          three, and so on. An ID of another shape still gets a key, so that sorting never fails.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the order of the task IDs.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def key(self, task_id: str) -> Tuple[int, str]:
        """Return the sort key of a task ID: ``K99`` before ``K100``.

        Args:
            task_id (str): The task ID.

        Returns:
            Tuple[int, str]: Its length, then its text.
        """
        return len(task_id), task_id
