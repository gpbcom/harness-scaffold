from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.group.done_tickets import DoneTickets
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class PlanStaleWaits:
    """A task brief that waits for a ticket already done is caught before its wave runs (TKT-3, TKT-23).

    Attributes:
        TICKET (str): The pattern of a ticket ID in a sentence.
        WAITS (Tuple[re.Pattern[str], ...]): The sentences that say a ticket still holds a file or is not merged yet,
            each with the ticket ID as its group.
        ORDERED (re.Pattern[str]): A sentence that says the ticket itself starts after the other, so that its worker
            finds the file free: no wait of the task.
        SENTENCE (re.Pattern[str]): Where a brief's sentences end.
        done (DoneTickets): The one definition of done.
        states (TicketStates): Reads the tasks already integrated, which are never run again.
        logger (Logger): Logger instance.

    Notes:
        - Read in the ``brief`` of each task not yet integrated; the plan's own ticket is left out.
        - A sentence that says a ticket *built* or *merged* something (``T1.06's <path>``, ``once T1.06 merged``) is
          no wait. Nor is one that names the start rule or says the ticket starts once the other is done, or that the
          task starts from its version, or works on the file as the other leaves it: the worker waits for nothing.
        - A plan whose own ticket is done is never run again, so it is not judged.
        - Without git, or with no done ticket, nothing is flagged (TKT-24).
    """

    TICKET: ClassVar[str] = r"(?:(?:the )?(?:open )?ticket )?(T\d{1,2}\.\d{2})"
    WAITS: ClassVar[Tuple[re.Pattern[str], ...]] = tuple(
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

    ORDERED: ClassVar[re.Pattern[str]] = re.compile(
        r"\bstarts? (?:only )?(?:once|after|from|when)\b|\bstart rule\b|\bas \S+ leaves (?:it|them)\b", re.IGNORECASE
    )
    SENTENCE: ClassVar[re.Pattern[str]] = re.compile(r"(?<=[.!?])\s+")

    def __init__(
        self,
        done: Optional[DoneTickets] = None,
        states: Optional[TicketStates] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            done (Optional[DoneTickets]): The definition of done. Defaults to a new one.
            states (Optional[TicketStates]): Reads the integrated tasks. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.done = done if done else DoneTickets()
        self.states = states if states else TicketStates()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _waits(self, brief: str) -> List[Tuple[str, str]]:
        """Return each ticket a brief waits for, with the words that say it.

        Args:
            brief (str): The brief of a task.

        Returns:
            List[Tuple[str, str]]: The ticket ID and the words, one per ticket.
        """
        text = " ".join(brief.replace("`", "").split())
        found: Dict[str, str] = {}
        for sentence in self.SENTENCE.split(text):
            if self.ORDERED.search(sentence):
                continue
            for pattern in self.WAITS:
                for match in pattern.finditer(sentence):
                    found.setdefault(match.group(1).upper(), match.group(0))
        return sorted(found.items())

    def _integrated(self, root: Path, ticket: str) -> Set[str]:
        """Return the tasks of the ticket already integrated.

        Args:
            root (Path): The repository root.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: Their IDs, none without git.
        """
        try:
            integrated = self.states.load_state(root, ticket).get("integrated")
        except (SETicketTreeError, OSError, ValueError) as error:
            self.logger.debug("No state of %s: %s.", ticket, type(error).__name__)
            integrated = []
        return {str(task) for task in integrated} if isinstance(integrated, list) else set()

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_waits(
        self, root: Path, ticket: str, tasks: List[JsonTypes.Object], only: Optional[Set[str]] = None
    ) -> List[str]:
        """Check that no brief of a task still to run waits for a ticket already done.

        Args:
            root (Path): The repository root.
            ticket (str): The ticket ID.
            tasks (List[JsonTypes.Object]): The plan's tasks.
            only (Optional[Set[str]]): The tasks to judge, such as a wave's. Every task by default.

        Returns:
            List[str]: One problem per task and done ticket it waits for.
        """
        waiting = [
            (str(task.get("id")), other, words)
            for task in tasks
            if only is None or str(task.get("id")) in only
            for other, words in self._waits(str(task.get("brief") or ""))
            if other != ticket
        ]
        if not waiting:
            self.logger.debug("No brief of %s waits for a ticket.", ticket)
            return []
        try:
            done = self.done.done_tickets(root)
        except (SETicketTreeError, OSError) as error:
            self.logger.warning("The done tickets are not known (%s): the waits are not judged.", type(error).__name__)
            return []
        if ticket in done:
            self.logger.debug("%s is done: its plan is never run again.", ticket)
            return []
        integrated = self._integrated(root, ticket)
        problems = [
            f"task {task}: its brief says {words!r}, and {other} is done ({done[other]}): nothing holds or delays the "
            "file any more, so write what the task does now, then have the person approve the change (TKT-11)."
            for task, other, words in waiting
            if other in done and task not in integrated
        ]
        self.logger.info("Checked the waits of %s: %d problems.", ticket, len(problems))
        return problems
