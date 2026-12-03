from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from bootstrap_harness.plans.rendering.plan_view import PlanView


class PlanPage:
    """The rendering of a whole ``PLAN.md``: its json block folded at the end, and its readable view (TKT-3).

    Attributes:
        FOLD_OPEN (str): What opens the fold of the json block.
        FOLD_CLOSE (str): What closes it.
        OLD_FOLD_OPEN (re.Pattern[str]): The opening of a fold written before, just above the block.
        OLD_FOLD_CLOSE (re.Pattern[str]): The closing of a fold written before, just below the block.
        OLD_WAVES (re.Pattern[str]): A waves section written by hand, before the view had its markers.
        TASK_GRAPH (re.Pattern[str]): The heading the view goes above when the page has no markers.
        reader (PlanReader): Reads the task graph.
        view (PlanView): Writes the readable view.
        logger (Logger): Logger instance.

    Notes:
        **Rendering never changes the task graph**: the page rendered is read again, and a graph that differs from the
        one read first is refused, so that nothing is written.
    """

    FOLD_OPEN: ClassVar[str] = (
        "<details>\n<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>\n\n"
    )
    FOLD_CLOSE: ClassVar[str] = "\n\n</details>"
    OLD_FOLD_OPEN: ClassVar[re.Pattern[str]] = re.compile(r"<details>\n<summary>[^\n]*</summary>\n\n$")
    OLD_FOLD_CLOSE: ClassVar[re.Pattern[str]] = re.compile(r"^\n\n</details>")
    OLD_WAVES: ClassVar[re.Pattern[str]] = re.compile(r"^## Waves\n.*?(?=^## )", re.DOTALL | re.MULTILINE)
    TASK_GRAPH: ClassVar[re.Pattern[str]] = re.compile(r"^## Task graph", re.MULTILINE)

    def __init__(
        self, reader: Optional[PlanReader] = None, view: Optional[PlanView] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the rendering.

        Args:
            reader (Optional[PlanReader]): Reads the task graph. Defaults to a new one.
            view (Optional[PlanView]): Writes the readable view. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = reader if reader else PlanReader()
        self.view = view if view else PlanView()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self, text: str) -> str:
        """Return the page with its json block folded and its readable view written from the block.

        Args:
            text (str): The page.

        Returns:
            str: The page rendered.

        Raises:
            SEPlanError: When the block cannot be read, or rendering would change the task graph.
        """
        block, graph = self.reader.read_graph(text)
        pretty = json.dumps(graph, indent=2, ensure_ascii=False)
        folded = f"{self.FOLD_OPEN}```json\n{pretty}\n```{self.FOLD_CLOSE}"
        before, after = text[: block.start()], text[block.end() :]
        before = self.OLD_FOLD_OPEN.sub("", before)
        after = self.OLD_FOLD_CLOSE.sub("", after)
        text = before + folded + after
        view = self.view.render_view(graph)
        start, end = self.view.START, self.view.END
        if start in text and end in text:
            text = text[: text.index(start)] + view + text[text.index(end) + len(end) :]
        else:
            text = self.OLD_WAVES.sub("", text, count=1)
            heading = self.TASK_GRAPH.search(text)
            position = heading.start() if heading else len(text)
            text = text[:position] + view + "\n\n" + text[position:]
        self.logger.debug("Rendered a page of %d tasks.", len(graph))
        _, again = self.reader.read_graph(text)
        if again != graph:
            self.logger.error("Rendering would change the task graph.")
            raise SEPlanError("rendering changed the task graph; nothing was written")
        return text
