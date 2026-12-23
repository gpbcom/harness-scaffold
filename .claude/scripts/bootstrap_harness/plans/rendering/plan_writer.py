from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.answers.answer_waves import AnswerWaves
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_page import PlanPage


class PlanWriter:
    """The writing of a ``PLAN.md`` from the planner's answer, as the scribe agent wrote it (UC-F5-02, TKT-3).

    Attributes:
        PLAN_AWAITING (str): The status line of a plan awaiting the person's approval.
        TITLE (re.Pattern[str]): The title line of a ``TICKET.md``.
        ASSUMPTIONS (re.Pattern[str]): The ``Assumptions`` section of a ``TICKET.md``.
        page (PlanPage): Renders the page.
        waves (AnswerWaves): Computes the waves of the graph.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written when the answer cannot be rendered**: the page is built whole before the file is opened.
    """

    PLAN_AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
    TITLE: ClassVar[re.Pattern[str]] = re.compile(
        r'^# (?:<a id="[^"]*"></a>)?(?:\S+ )?T\d+\.\d{2}: (.+)$', re.MULTILINE
    )
    ASSUMPTIONS: ClassVar[re.Pattern[str]] = re.compile(
        r"^## (?:\S+ )?Assumptions\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL
    )

    def __init__(
        self, page: Optional[PlanPage] = None, waves: Optional[AnswerWaves] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the writer.

        Args:
            page (Optional[PlanPage]): Renders the page. Defaults to a new one.
            waves (Optional[AnswerWaves]): Computes the waves. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.page = page if page else PlanPage()
        self.waves = waves if waves else AnswerWaves()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ticket_assumptions(self, ticket_text: str) -> List[str]:
        """Read the assumptions of a ``TICKET.md``.

        Args:
            ticket_text (str): The ticket page.

        Returns:
            List[str]: The ``- `` bullets of its Assumptions section, a continuation line joined with one space.
        """
        section = self.ASSUMPTIONS.search(ticket_text)
        bullets: List[str] = []
        for line in section.group(1).splitlines() if section else []:
            if line.startswith("- "):
                bullets.append(line[2:].strip())
            elif bullets and line[:1].isspace() and line.strip():
                bullets[-1] = f"{bullets[-1]} {line.strip()}"
        self.logger.debug("Read %d ticket assumptions.", len(bullets))
        return bullets

    ############################
    # Publicly Exposed Methods #
    ############################

    def text(self, ticket: str, title: str, answer: JsonTypes.Object, ticket_assumptions: List[str]) -> str:
        """Return the page of a plan, rendered.

        Args:
            ticket (str): The ticket ID.
            title (str): The ticket title.
            answer (JsonTypes.Object): The planner's answer.
            ticket_assumptions (List[str]): The assumptions of the ticket, listed before the planner's.

        Returns:
            str: The page, with its view and its folded json block.

        Raises:
            SEPlanError: When the dependencies hold a cycle, or rendering would change the graph.
        """
        tasks = answer["tasks"]
        graph = self.waves.graph(tasks if isinstance(tasks, list) else [])  # type: ignore[arg-type]
        planner = answer.get("assumptions") or []
        assumptions = ticket_assumptions + [str(item) for item in planner]  # type: ignore[union-attr]
        bullets = "\n".join(f"- {item}" for item in assumptions) if assumptions else "None."
        block = json.dumps(graph, indent=2, ensure_ascii=False)
        page = (
            f"# 🎫 {ticket}: {title}\n\n{self.PLAN_AWAITING}\n\n## 📑 Summary\n\n{answer['summary']}\n\n"
            f"## 🧐 Assumptions\n\n{bullets}\n\n## 🕸️ Task graph\n\n```json\n{block}\n```\n"
        )
        self.logger.debug("Built the page of %s with %d tasks.", ticket, len(graph))
        return self.page.render(page)

    def write(self, root: Path, ticket: str, answer: JsonTypes.Object) -> List[JsonTypes.Object]:
        """Write the ``PLAN.md`` of a ticket from the planner's answer.

        Args:
            root (Path): The root of the repository.
            ticket (str): The ticket ID.
            answer (JsonTypes.Object): The planner's answer.

        Returns:
            List[JsonTypes.Object]: The graph written: the tasks with their waves.

        Raises:
            SEPlanError: When ``TICKET.md`` is missing or has no title, or the answer cannot be rendered.
        """
        folder = root / "docs" / "tickets" / ticket
        try:
            ticket_text = (folder / "TICKET.md").read_text(encoding="utf-8")
        except OSError as error:
            self.logger.error("Cannot read the TICKET.md of %s (%s).", ticket, type(error).__name__)
            raise SEPlanError(f"docs/tickets/{ticket}/TICKET.md cannot be read: {error}") from error
        found = self.TITLE.search(ticket_text)
        if found is None:
            self.logger.error("The TICKET.md of %s has no title.", ticket)
            raise SEPlanError(f"docs/tickets/{ticket}/TICKET.md has no title line.")
        text = self.text(ticket, found.group(1), answer, self._ticket_assumptions(ticket_text))
        (folder / "PLAN.md").write_text(text, encoding="utf-8")
        self.logger.info("Wrote the plan of %s.", ticket)
        tasks = answer["tasks"]
        return self.waves.graph(tasks if isinstance(tasks, list) else [])  # type: ignore[arg-type]
