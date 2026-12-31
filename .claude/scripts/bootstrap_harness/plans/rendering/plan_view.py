from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, cast

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.icons.models.exceptions import SEIconListUnreadable
from bootstrap_harness.tickets.icons.page_restyler import PageRestyler


class PlanView:
    """The readable view of a task graph, for the person: its waves, its Mermaid graph and one section per task (TKT-3).

    Attributes:
        START (str): The marker that opens the view.
        END (str): The marker that closes it.
        FENCE_LINE (re.Pattern[str]): A line that opens or closes a fenced block.
        HEADING_LINE (re.Pattern[str]): A line a Markdown reader takes for a heading.
        CODE_SPAN (re.Pattern[str]): A code span.
        TILDES (re.Pattern[str]): A run of tildes.
        BACKTICKS (re.Pattern[str]): A run of three backticks or more.
        AGENT_ICONS (Dict[str, str]): The icon of each agent.
        AGENT_STYLES (Dict[str, str]): The Mermaid style of each agent's nodes.
        DEFAULT_ICON (str): The icon of an agent without one.
        DEFAULT_STYLE (str): The style of an agent without one.
        AGENTS_AT_ONCE (int): How many agents run at once (TKT-4).
        restyler (PageRestyler): Gives the listed items of a text the icon of their kind, as the list says.
        logger (Logger): Logger instance.

    Notes:
        - The view is generated from the json block and never edited by hand: ``plan.py check`` fails when it is out
          of date.
        - The Mermaid classes per agent show at a glance which kind of worker does what.
        - A task's values are written as they are: a wave is passed to ``int`` and a list of dependencies or files is
          iterated as read from the block, so that the view of a plan never changes with this class.
    """

    START: ClassVar[str] = "<!-- plan:graph -->"
    END: ClassVar[str] = "<!-- /plan:graph -->"
    FENCE_LINE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(```|~~~)")
    HEADING_LINE: ClassVar[re.Pattern[str]] = re.compile(r"^ {0,3}#{1,6}( |$)")
    CODE_SPAN: ClassVar[re.Pattern[str]] = re.compile(r"(`+)(.+?)\1", re.DOTALL)
    TILDES: ClassVar[re.Pattern[str]] = re.compile(r"~+")
    BACKTICKS: ClassVar[re.Pattern[str]] = re.compile(r"`{3,}")
    AGENT_ICONS: ClassVar[Dict[str, str]] = {
        "test-writer": "🧪",
        "implementer": "🐍",
        "frontend-implementer": "🖥️",
        "doc-writer": "📝",
    }
    AGENT_STYLES: ClassVar[Dict[str, str]] = {
        "test-writer": "fill:#fff4d6,stroke:#b8860b,color:#3d2e00",
        "implementer": "fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d",
        "frontend-implementer": "fill:#e0f2f1,stroke:#0f766e,color:#053b36",
        "doc-writer": "fill:#e5e7eb,stroke:#4b5563,color:#111827",
    }
    DEFAULT_ICON: ClassVar[str] = "🤖"
    DEFAULT_STYLE: ClassVar[str] = "fill:#ffffff,stroke:#333333,color:#000000"
    AGENTS_AT_ONCE: ClassVar[int] = 8

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            root (Optional[Path]): The root of the repository whose list of icons is used. Defaults to the one that
                holds this package.
            logger (Optional[Logger]): Logger instance.
        """
        self.restyler = PageRestyler(IconList(root if root else Path(__file__).resolve().parents[5]))
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _wave(self, task: JsonTypes.Object) -> int:
        """Return the wave of a task.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            int: Its wave, as ``int`` reads it.
        """
        return int(cast(int, task["wave"]))

    def _items(self, task: JsonTypes.Object, key: str) -> List[JsonTypes.Value]:
        """Return the items of a list field of a task, as it is iterated.

        Args:
            task (JsonTypes.Object): The task.
            key (str): ``depends_on`` or ``files``.

        Returns:
            List[JsonTypes.Value]: The items.
        """
        return list(cast(List[JsonTypes.Value], task[key]))

    def _anchor(self, task_id: str) -> str:
        """Return the anchor of a task's section.

        Args:
            task_id (str): The task ID, ``K01``.

        Returns:
            str: The anchor, ``k01``.
        """
        return task_id.lower()

    def _link(self, task_id: str) -> str:
        """Return a Markdown link to a task's section.

        Args:
            task_id (str): The task ID.

        Returns:
            str: The link, ``[K01](#k01)``.
        """
        return f"[{task_id}](#{self._anchor(task_id)})"

    def _links(self, task_ids: List[str]) -> str:
        """Return the links to several tasks, separated by commas.

        Args:
            task_ids (List[str]): The task IDs.

        Returns:
            str: The links, or ``none`` when there is no task.
        """
        return ", ".join(self._link(task_id) for task_id in task_ids) if task_ids else "none"

    def _cell(self, value: str) -> str:
        """Return a text made safe for one cell of a Markdown table.

        Args:
            value (str): The text.

        Returns:
            str: The text with its ``|`` escaped and its new lines written ``<br>``.
        """
        return value.replace("|", "\\|").replace("\n", "<br>")

    def _agent_label(self, agent: str) -> str:
        """Return an agent's name with its icon.

        Args:
            agent (str): The agent, as the task names it.

        Returns:
            str: The icon, 🤖 for an agent without one, then the name.
        """
        return f"{self.AGENT_ICONS.get(agent, self.DEFAULT_ICON)} {agent}"

    def _entities(self, match: re.Match[str]) -> str:
        """Return a run of backticks written as HTML entities.

        Args:
            match (re.Match[str]): The run.

        Returns:
            str: One ``&#96;`` per backtick.
        """
        return "&#96;" * len(match.group(0))

    def _with_icons(self, text: str) -> str:
        """Return a text whose listed items take the icon of their kind in the list.

        Args:
            text (str): A task's brief or done-when.

        Returns:
            str: The text restyled, or as it is when the list of icons cannot be read.
        """
        try:
            return self.restyler.restyle(text, "spec", set())
        except SEIconListUnreadable as error:
            self.logger.warning("The list of icons cannot be read (%s): the items keep no icon.", type(error).__name__)
            return text

    def _prose(self, text: str) -> str:
        """Return a text as Markdown that shows every character, or a fenced block if it would break the page.

        Args:
            text (str): A task's brief or done-when.

        Returns:
            str: The Markdown.

        Notes:
            - A text with a fence line, or a line that would read as a heading (up to three spaces, one to six ``#``,
              then a space or the end of the line), is shown in a fenced block, so that it adds no heading to the page.
            - Inline runs of three backticks (such as "one ```json block") would open a code span that swallows the
              text, and would read as a second json block to a careless parser: they are shown as HTML entities.
            - Outside code spans, an HTML-like ``<ID>`` would be hidden by the Markdown viewer: it is escaped.
            - A listed item that opens with a link to a specification takes the icon of its kind, as ``icons.py``
              would write it.
        """
        if any(self.FENCE_LINE.match(line) or self.HEADING_LINE.match(line) for line in text.splitlines()):
            fence = "~" * max(4, 1 + max((len(m) for m in self.TILDES.findall(text)), default=0))
            self.logger.debug("A text holds a fence or heading line: shown as a fenced block.")
            return f"{fence}text\n{text}\n{fence}"
        text = self.BACKTICKS.sub(self._entities, text)
        text = self._with_icons(text)
        parts: List[str] = []
        last = 0
        for match in self.CODE_SPAN.finditer(text):
            parts.append(text[last : match.start()].replace("<", "&lt;"))
            parts.append(match.group(0))
            last = match.end()
        parts.append(text[last:].replace("<", "&lt;"))
        self.logger.debug("Escaped a text of %d code spans.", len(parts) // 2)
        return "".join(parts)

    def _mermaid_label(self, task: JsonTypes.Object) -> str:
        """Return the label of a task's node in the Mermaid dependency graph.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            str: The quoted label, its ID, agent and title, with the characters Mermaid reads written as entities.
        """
        title = str(task["title"]).replace("`", "").replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;")
        self.logger.debug("Labelled the node of task %s.", task["id"])
        return f'"{task["id"]} \u00b7 {self._agent_label(str(task["agent"]))}<br/>{title}"'

    def _task_section(self, task: JsonTypes.Object, unblocks: Dict[str, List[str]]) -> List[str]:
        """Return the lines of one task's section.

        Args:
            task (JsonTypes.Object): The task.
            unblocks (Dict[str, List[str]]): The tasks each task unblocks.

        Returns:
            List[str]: The lines.
        """
        task_id = str(task["id"])
        depends = self._links([str(d) for d in self._items(task, "depends_on")])
        lines = [
            f'### <a id="{self._anchor(task_id)}"></a>{task_id}: {task["title"]}',
            "",
            "| Agent | Wave | Depends on | Unblocks |",
            "| --- | --- | --- | --- |",
            f"| {self._agent_label(str(task['agent']))} | {task['wave']} | {depends} "
            f"| {self._links(unblocks[task_id])} |",
            "",
            "**Files** (only this task may change them in its wave):",
            "",
        ]
        lines += [f"- `{path}`" for path in self._items(task, "files")] or ["- none"]
        changes = self._items(task, "changes") if "changes" in task else []
        if changes:
            lines += ["", f"**Changes for its callers:** {', '.join(f'`{name}`' for name in changes)}"]
        lines += [
            "",
            f"**Done when:** {self._prose(str(task['done_when']))}",
            "",
            "**Brief:**",
            "",
            self._prose(str(task["brief"])),
            "",
        ]
        self.logger.debug("Wrote the section of task %s: %d lines.", task_id, len(lines))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def render_view(self, graph: List[JsonTypes.Object]) -> str:
        """Return the readable view of a task graph: the waves, the Mermaid graph and one section per task.

        Args:
            graph (List[JsonTypes.Object]): The tasks.

        Returns:
            str: The view, between its ``START`` and ``END`` markers.
        """
        waves = sorted({self._wave(task) for task in graph})
        unblocks: Dict[str, List[str]] = {str(task["id"]): [] for task in graph}
        for task in graph:
            for dependency in self._items(task, "depends_on"):
                unblocks.setdefault(str(dependency), []).append(str(task["id"]))
        lines: List[str] = [self.START, ""]
        lines += [
            "> [!NOTE]",
            "> Generated from the json block at the end of this page by "
            "`python3 .claude/scripts/tickets/plan.py render`.",
            "> To change a task, edit the json block, then render again: never edit this view by hand.",
            "",
            "## 🌊 Waves",
            "",
            "| Wave | Tasks | Agents running at once |",
            "| --- | --- | --- |",
        ]
        for wave in waves:
            in_wave = [task for task in graph if self._wave(task) == wave]
            tasks = ", ".join(self._link(str(task["id"])) for task in in_wave)
            lines.append(f"| {wave} | {tasks} | {min(len(in_wave), self.AGENTS_AT_ONCE)} of {len(in_wave)} |")
        lines += ["", "| Wave | Task | Agent | Depends on | Unblocks |", "| --- | --- | --- | --- | --- |"]
        for task in graph:
            task_id = str(task["id"])
            lines.append(
                f"| {task['wave']} | {self._link(task_id)} {self._cell(str(task['title']))} "
                f"| {self._agent_label(str(task['agent']))} "
                f"| {self._links([str(d) for d in self._items(task, 'depends_on')])} "
                f"| {self._links(unblocks[task_id])} |"
            )
        lines += ["", "## 🕸️ Dependency graph", "", "```mermaid", "flowchart LR"]
        for wave in waves:
            lines.append(f'  subgraph W{wave}["Wave {wave}"]')
            lines.append("    direction TB")
            for task in graph:
                if self._wave(task) == wave:
                    agent_class = str(task["agent"]).replace("-", "_")
                    lines.append(f"    {task['id']}[{self._mermaid_label(task)}]:::{agent_class}")
            lines.append("  end")
        for task in graph:
            for dependency in self._items(task, "depends_on"):
                lines.append(f"  {dependency} --> {task['id']}")
        for agent in sorted({str(task["agent"]) for task in graph}):
            style = self.AGENT_STYLES.get(agent, self.DEFAULT_STYLE)
            lines.append(f"  classDef {agent.replace('-', '_')} {style}")
        lines += ["```", "", "## 🔧 Tasks", ""]
        for task in graph:
            lines += self._task_section(task, unblocks)
        lines.append(self.END)
        self.logger.debug("Rendered the view of %d tasks in %d waves.", len(graph), len(waves))
        return "\n".join(lines)
