from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class PlanPage:
    """The readable view of a plan for the person: its waves, its Mermaid graph and one section per task (UC-F5-02).

    Attributes:
        FENCE_LINE (ClassVar[re.Pattern[str]]): A line that opens or closes a fenced block.
        BACKTICKS (ClassVar[re.Pattern[str]]): A run of three backticks or more.
        TILDES (ClassVar[re.Pattern[str]]): A run of tildes.
        ZERO_WIDTH_SPACE (ClassVar[str]): The character that breaks a run of backticks inside a fenced block.
        logger (Logger): The logger of the class.

    Notes:
        - The same tasks always give the same text.
        - No text reaches the page with a raw ``<``, and no run of three backticks opens a block of its own.
    """

    FENCE_LINE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(```|~~~)")
    BACKTICKS: ClassVar[re.Pattern[str]] = re.compile(r"`{3,}")
    TILDES: ClassVar[re.Pattern[str]] = re.compile(r"~+")
    ZERO_WIDTH_SPACE: ClassVar[str] = "​"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the page.

        Args:
            logger (Optional[Logger]): The logger of the class.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entities(self, match: re.Match[str]) -> str:
        """Write a run of backticks as HTML entities.

        Args:
            match (re.Match[str]): The run.

        Returns:
            str: One ``&#96;`` per backtick.
        """
        return "&#96;" * len(match.group(0))

    def _broken(self, match: re.Match[str]) -> str:
        """Break a run of backticks with a zero-width space after its first one.

        Args:
            match (re.Match[str]): The run.

        Returns:
            str: The run, no longer a fence.
        """
        return "`" + self.ZERO_WIDTH_SPACE + match.group(0)[1:]

    def _links(self, task_ids: List[str]) -> str:
        """Return several task ids.

        Args:
            task_ids (List[str]): The task ids.

        Returns:
            str: The ids separated by commas, or ``none``.
        """
        return ", ".join(task_id for task_id in task_ids) if task_ids else "none"

    def _cell(self, value: str) -> str:
        """Make a text safe for one cell of a Markdown table.

        Args:
            value (str): The text.

        Returns:
            str: The text with ``|`` escaped, ``<`` written as an entity and line ends written ``<br>``.
        """
        self.logger.debug("Escaping a table cell of %d characters.", len(value))
        text = value.replace("|", "\\|").replace("<", "&lt;")
        return self.BACKTICKS.sub(self._entities, text).replace("\n", "<br>")

    def _label(self, task: PlanTask) -> str:
        """Return the quoted label of a task's node of the Mermaid graph.

        Args:
            task (PlanTask): The task.

        Returns:
            str: The label, with the characters Mermaid reads written as entities.
        """
        self.logger.debug("Labelling the node of task %s.", task.id)
        title = task.title.replace("`", "").replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;")
        title = title.replace("|", "#124;").replace("\n", " ")
        return f'"{task.id} · {task.agent}<br/>{title}"'

    def _prose(self, text: str) -> str:
        """Return a text that shows every character without breaking the page.

        Args:
            text (str): A brief, a done-when or an interface.

        Returns:
            str: The text as Markdown, or as a tilde-fenced block when it holds a fence line.
        """
        if any(self.FENCE_LINE.match(line) for line in text.splitlines()):
            fence = "~" * max(4, 1 + max((len(run) for run in self.TILDES.findall(text)), default=0))
            self.logger.debug("A text holds a fence line: shown as a fenced block.")
            return f"{fence}text\n{self.BACKTICKS.sub(self._broken, text)}\n{fence}"
        return self.BACKTICKS.sub(self._entities, text).replace("<", "&lt;")

    def _section(self, task: PlanTask, number: int, unblocks: Dict[str, List[str]]) -> List[str]:
        """Return the lines of one task's section.

        Args:
            task (PlanTask): The task.
            number (int): The wave of the task, 1-based.
            unblocks (Dict[str, List[str]]): The tasks each task unblocks.

        Returns:
            List[str]: The lines.
        """
        self.logger.debug("Writing the section of task %s.", task.id)
        lines = [
            f"### {task.id}: {self._cell(task.title)}",
            "",
            "| Agent | Wave | Depends on | Unblocks |",
            "| --- | --- | --- | --- |",
            f"| {task.agent} | {number} | {self._links(task.depends_on)} | {self._links(unblocks[task.id])} |",
            "",
            "**Files:**",
            "",
        ]
        lines += [f"- `{path}`" for path in task.files]
        lines += [
            "",
            f"**Done when:** {self._prose(task.done_when)}",
            "",
            "**Brief:**",
            "",
            self._prose(task.brief),
            "",
        ]
        if task.interface:
            lines += ["**Interface:**", "", self._prose(task.interface), ""]
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self, waves: List[List[PlanTask]]) -> str:
        """Render the waves, the dependency graph and one section per task.

        Args:
            waves (List[List[PlanTask]]): The waves, in order, each in plan order.

        Returns:
            str: The Markdown, without a trailing line end.
        """
        tasks = [task for wave in waves for task in wave]
        unblocks: Dict[str, List[str]] = {task.id: [] for task in tasks}
        for task in tasks:
            for dependency in task.depends_on:
                unblocks.setdefault(dependency, []).append(task.id)
        lines: List[str] = [
            "## Waves",
            "",
            "| Wave | Task | Agent | Depends on | Unblocks |",
            "| --- | --- | --- | --- | --- |",
        ]
        for number, wave in enumerate(waves, start=1):
            for task in wave:
                lines.append(
                    f"| {number} | {task.id} {self._cell(task.title)} | {task.agent} "
                    f"| {self._links(task.depends_on)} | {self._links(unblocks[task.id])} |"
                )
        lines += ["", "## Dependency graph", "", "```mermaid", "flowchart LR"]
        for number, wave in enumerate(waves, start=1):
            lines += [f'  subgraph W{number}["Wave {number}"]', "    direction TB"]
            lines += [f"    {task.id}[{self._label(task)}]" for task in wave]
            lines.append("  end")
        for task in tasks:
            lines += [f"  {dependency} --> {task.id}" for dependency in task.depends_on]
        lines += ["```", "", "## Tasks", ""]
        for number, wave in enumerate(waves, start=1):
            for task in wave:
                lines += self._section(task, number, unblocks)
        self.logger.debug("Rendered %d tasks in %d waves.", len(tasks), len(waves))
        return "\n".join(lines).rstrip("\n")
