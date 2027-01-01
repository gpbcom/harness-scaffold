from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Pattern, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class PlanWaitCheck:
    """Warn about a task brief that waits for a ticket already done (REQ-T06-35 criterion 8, UC-F5-02, D67).

    Attributes:
        TICKET (ClassVar[str]): The pattern of a ticket ID in a sentence, the ID as its group.
        WAITS (ClassVar[Tuple[Pattern[str], ...]]): The sentences that say a ticket still holds a file or is not merged
            yet, each with the ticket ID as group 1.
        ORDERED (ClassVar[Pattern[str]]): A sentence that says the ticket itself starts after the other, which is no
            wait of the task.
        SENTENCE (ClassVar[Pattern[str]]): Where the sentences of a brief end.
        WARNING_LINE (ClassVar[str]): The warning shown with the plan.
        logger (Logger): The logger of the check.

    Notes:
        - A warning, never a refusal.
        - The done tickets are given by the caller: the check runs no git and no process.
        - **A brief is never logged**, only ids and counts.
    """

    TICKET: ClassVar[str] = r"(?:(?:the )?(?:open )?ticket )?(T\d{1,2}\.\d{2})"
    WAITS: ClassVar[Tuple[Pattern[str], ...]] = tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in (
            rf"\bheld by {TICKET}",
            rf"\bopen ticket {TICKET}",
            rf"\b{TICKET} (?:is |stays |being )?(?:still )?open\b",
            rf"\bwait(?:s|ing)? (?:for|on|until) {TICKET}(?!'s)",
            rf"\b(?:until|once|when|after) {TICKET} (?:has |is )?(?:merges|lands|merged into develop first)\b",
            rf"\b(?:until|once|when|after) {TICKET} is merged\b",
            rf"\b{TICKET} (?:has not|is not|not) (?:yet )?(?:been )?merged\b",
        )
    )
    ORDERED: ClassVar[Pattern[str]] = re.compile(
        r"\bstarts? (?:only )?(?:once|after|from|when)\b|\bstart rule\b|\bas \S+ leaves (?:it|them)\b", re.IGNORECASE
    )
    SENTENCE: ClassVar[Pattern[str]] = re.compile(r"(?<=[.!?])\s+")
    WARNING_LINE: ClassVar[str] = "Task {task} waits for {ticket} in its brief, but {ticket} is already done."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def waits(self, brief: str) -> List[str]:
        """List the tickets a brief waits for.

        Args:
            brief (str): The brief of a task.

        Returns:
            List[str]: The ticket IDs in upper case, each once, in the order first found.
        """
        text = " ".join(brief.replace("`", "").split())
        found: List[str] = []
        for sentence in self.SENTENCE.split(text):
            if self.ORDERED.search(sentence):
                continue
            matches = [match for pattern in self.WAITS for match in pattern.finditer(sentence)]
            for match in sorted(matches, key=lambda item: item.start(1)):
                ticket = match.group(1).upper()
                if ticket not in found:
                    found.append(ticket)
        self.logger.debug("A brief waits for %d tickets.", len(found))
        return found

    def warnings(self, ticket_id: str, tasks: Sequence[PlanTask], done: Set[str]) -> List[str]:
        """Warn about each task whose brief waits for a ticket already done.

        Args:
            ticket_id (str): The ID of the plan's own ticket, which is left out.
            tasks (Sequence[PlanTask]): The tasks of the plan.
            done (Set[str]): The IDs of the done tickets.

        Returns:
            List[str]: One warning per task and done ticket it waits for, in plan order.
        """
        warnings = [
            self.WARNING_LINE.format(task=task.id, ticket=other)
            for task in tasks
            for other in self.waits(task.brief)
            if other in done and other != ticket_id
        ]
        self.logger.info("Checked the waits of %s: %d warnings.", ticket_id, len(warnings))
        return warnings
