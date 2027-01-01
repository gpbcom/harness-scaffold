from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult


class UntrustedReport:
    """A reader of what a run reported about untrusted texts that asked it for an action.

    Attributes:
        KEY (ClassVar[str]): The key of a run's structured answer that lists those texts.
        EVENT_MARK (ClassVar[str]): What marks the event of a run that reported one.
        EVENT (ClassVar[str]): The event written for such a run.
        logger (Logger): The logger of the class.

    Notes:
        - **An entry is never logged, run or used as a path:** only the count leaves through the event.
    """

    KEY: ClassVar[str] = "untrusted"
    EVENT_MARK: ClassVar[str] = "Untrusted content:"
    EVENT: ClassVar[str] = (
        "Untrusted content: the run of {task} reported {count} untrusted texts that asked for an action."
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Keep the logger.

        Args:
            logger (Optional[Logger]): The logger, or None for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def entries(self, result: Optional[AgentResult]) -> List[str]:
        """Read the untrusted texts a run reported.

        Args:
            result (Optional[AgentResult]): What the run returned, or None when it returned nothing.

        Returns:
            List[str]: The non-empty strings of the answer's list, stripped, in order.
        """
        if result is None or result.output.result is None:
            self.logger.debug("The run gave no structured answer.")
            return []
        reported = next((entry.value for entry in result.output.result if entry.key == self.KEY), None)
        if not isinstance(reported, list):
            self.logger.debug("The run reported no list of untrusted texts.")
            return []
        entries = [entry.strip() for entry in reported if isinstance(entry, str) and entry.strip()]
        self.logger.debug("The run of %s reported %d untrusted texts.", result.task_id, len(entries))
        return entries

    def event(self, task_id: str, count: int) -> str:
        """Write the event of a run that reported untrusted texts.

        Args:
            task_id (str): The identifier of the task the run was for.
            count (int): How many texts the run reported.

        Returns:
            str: The event, which holds no text of an entry.
        """
        return self.EVENT.format(task=task_id, count=count)

    def runs(self, events: Sequence[str]) -> int:
        """Count the events of runs that reported untrusted texts.

        Args:
            events (Sequence[str]): The events to read.

        Returns:
            int: The number of events that hold ``EVENT_MARK``.
        """
        return sum(1 for event in events if self.EVENT_MARK in event)
