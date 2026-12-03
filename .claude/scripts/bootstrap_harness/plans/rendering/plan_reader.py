from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError


class PlanReader:
    """The reading of the task graph of a ``PLAN.md``: its one json block, the only source of the graph (TKT-3).

    Attributes:
        JSON_BLOCK (re.Pattern[str]): A fenced json block, its content as its first group.
        TASK_KEYS (Tuple[str, ...]): The fields every task has.
        logger (Logger): Logger instance.

    Notes:
        The readable view of the page is written from the block, never the other way round: the block is what
        ``/ticket-run`` reads.
    """

    JSON_BLOCK: ClassVar[re.Pattern[str]] = re.compile(r"^```json[ \t]*\n(.*?)\n```[ \t]*$", re.DOTALL | re.MULTILINE)
    TASK_KEYS: ClassVar[Tuple[str, ...]] = ("id", "title", "agent", "depends_on", "files", "brief", "done_when", "wave")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_graph(self, text: str) -> Tuple[re.Match[str], List[JsonTypes.Object]]:
        """Return the json block of a ``PLAN.md`` and the task graph it holds, each task with every field.

        Args:
            text (str): The page.

        Returns:
            Tuple[re.Match[str], List[JsonTypes.Object]]: The match of the block, and its tasks in order.

        Raises:
            SEPlanError: When the page holds no block or several, the block does not parse, or a task lacks a field.
        """
        blocks = list(self.JSON_BLOCK.finditer(text))
        if len(blocks) != 1:
            self.logger.error("The plan holds %d json blocks.", len(blocks))
            raise SEPlanError(f"expected exactly one ```json block, found {len(blocks)}")
        try:
            graph = json.loads(blocks[0].group(1))
        except json.JSONDecodeError as error:
            self.logger.error("The json block of the plan does not parse.")
            raise SEPlanError(f"the json block does not parse: {error}") from error
        if not isinstance(graph, list) or not all(isinstance(task, dict) for task in graph):
            self.logger.error("The json block of the plan is not an array of objects.")
            raise SEPlanError("the json block is not an array of task objects")
        for task in graph:
            for key in self.TASK_KEYS:
                if key not in task:
                    self.logger.error("A task of the plan has no %s.", key)
                    raise SEPlanError(f"task {task.get('id', '?')} has no {key!r}")
        return blocks[0], graph
