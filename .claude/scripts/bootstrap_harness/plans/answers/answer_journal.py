from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.tickets.start.live_workflows import LiveWorkflows


class AnswerJournal:
    """The planner's structured answer for a ticket, read from the workflow journals of Claude Code.

    Attributes:
        LABELS (Tuple[str, ...]): The labels of the planner's agents, formatted with the ticket ID.
        workflows (LiveWorkflows): Finds the folders of the transcripts, under ``CLAUDE_CONFIG_DIR`` when it is set.
        logger (Logger): Logger instance.

    Notes:
        - A ``result`` event of a journal holds the agent's whole structured output, so the engine writes
          ``PLAN.md`` from it and no agent does (UC-F5-02, D34).
        - The journals are tried newest first, and the last matching answer of the first journal that has one wins.
    """

    LABELS: ClassVar[Tuple[str, ...]] = ("planner {ticket}", "planner answer {ticket}", "planner fix {ticket}")

    def __init__(self, workflows: Optional[LiveWorkflows] = None, logger: Optional[Logger] = None) -> None:
        """Create the reading of the journals.

        Args:
            workflows (Optional[LiveWorkflows]): Finds the transcripts folders. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.workflows = workflows if workflows else LiveWorkflows()

    ############################
    # Internal Helpers Methods #
    ############################

    def _journals(self, main: Path) -> List[Path]:
        """Return the workflow journals of the main checkout, the most recently modified first.

        Args:
            main (Path): The main checkout.

        Returns:
            List[Path]: The journal files.
        """
        found: List[Path] = []
        for project in self.workflows.claude_projects(main):
            found.extend(project.glob("*/subagents/workflows/*/journal.jsonl"))
        found.sort(key=lambda path: path.stat().st_mtime, reverse=True)
        self.logger.debug("%d workflow journals found.", len(found))
        return found

    def _events(self, journal: Path) -> List[JsonTypes.Object]:
        """Return the events of one journal, skipping the lines that are not JSON objects.

        Args:
            journal (Path): The journal file.

        Returns:
            List[JsonTypes.Object]: The events, in file order.
        """
        events: List[JsonTypes.Object] = []
        try:
            lines = journal.read_text(encoding="utf-8").splitlines()
        except OSError as error:
            self.logger.warning("Journal %s is unreadable: %s.", journal, type(error).__name__)
            return events
        for line in lines:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                self.logger.warning("Journal %s: skipped a line that is not JSON.", journal)
                continue
            if isinstance(event, dict):
                events.append(event)
        return events

    def _answer(self, journal: Path, ticket: str) -> Optional[JsonTypes.Object]:
        """Return the last planner answer of one journal.

        Args:
            journal (Path): The journal file.
            ticket (str): The ticket ID.

        Returns:
            Optional[JsonTypes.Object]: The answer, or None when the journal holds none.
        """
        labels = {label.format(ticket=ticket) for label in self.LABELS}
        events = self._events(journal)
        keys: Set[str] = {
            str(event.get("key")) for event in events if event.get("type") == "started" and event.get("label") in labels
        }
        answer: Optional[JsonTypes.Object] = None
        for event in events:
            result = event.get("result")
            if event.get("type") == "result" and str(event.get("key")) in keys and isinstance(result, dict):
                answer = result
        return answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def latest(self, main: Path, ticket: str) -> JsonTypes.Object:
        """Return the planner's latest structured answer for a ticket.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The last ``result`` of the planner or its fix, from the newest journal that has one.

        Raises:
            SEPlanError: When no journal holds a planner answer for the ticket.
        """
        for journal in self._journals(main):
            answer = self._answer(journal, ticket)
            if answer is not None:
                self.logger.info("Planner answer for %s read from %s.", ticket, journal)
                return answer
        self.logger.error("No planner answer for %s in the workflow journals.", ticket)
        raise SEPlanError(f"No planner answer for {ticket} in the workflow journals.")
