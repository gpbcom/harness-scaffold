from __future__ import annotations

# Standard library imports
import hashlib
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.engine.orchestrator.run.graph.task.exception import SEInvalidPlanTaskException
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.plan.variant.section.section import PlanVariantSection


class TicketPlanFile:
    """The ``PLAN.md`` of a ticket: the one class that reads, writes, renders and prints it (E-F5-02, BR-F5-01).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file.
        PLAN_PREFIX (ClassVar[str]): The start of the status line.
        AWAITING_ENTRY (ClassVar[str]): The icon list entry of a plan the person has not approved.
        AWAITING_WORD (ClassVar[str]): The word of its status line.
        APPROVED_ENTRY (ClassVar[str]): The icon list entry of an approved plan.
        APPROVED_WORD (ClassVar[str]): The word of its status line.
        TITLE_ENTRY (ClassVar[str]): The icon list entry of the title.
        WAVES_ENTRY (ClassVar[str]): The icon list entry of the waves section.
        GRAPH_ENTRY (ClassVar[str]): The icon list entry of the dependency graph section.
        TASKS_ENTRY (ClassVar[str]): The icon list entry of the tasks section and each task heading.
        PUSH_PREFIX (ClassVar[str]): The start of the push line.
        PUSH_AWAITING_WORD (ClassVar[str]): The word of the push line of a ticket awaiting the code review.
        WORKFLOW_PREFIX (ClassVar[str]): The start of the line that names the workflow pack of the plan.
        WORKFLOW_LINE (ClassVar[re.Pattern[str]]): The name and the version of the workflow line.
        VIEW_START (ClassVar[str]): The marker that opens the view.
        VIEW_END (ClassVar[str]): The marker that closes the view.
        FINGERPRINT (ClassVar[str]): The line that holds the fingerprint of the task graph the file was written with.
        JSON_BLOCK (ClassVar[re.Pattern[str]]): A fenced json block.
        FENCE_LINE (ClassVar[re.Pattern[str]]): A line that opens or closes a fenced block.
        BACKTICKS (ClassVar[re.Pattern[str]]): A run of three backticks or more.
        TILDES (ClassVar[re.Pattern[str]]): A run of tildes.
        ZERO_WIDTH_SPACE (ClassVar[str]): The character that breaks a run of backticks inside a fenced block.
        COMMAND (ClassVar[str]): The command named in the header.
        NARROW_COLS_MAX (ClassVar[int]): At this width or less, a task takes two lines.
        EMPTY (ClassVar[str]): The line printed when the ticket has no plan.
        STALE (ClassVar[str]): The line printed when the view no longer matches the json block.
        folder (Path): The folder of the ticket.
        path (Path): The file.
        arrangement (PlanArrangement): The waves of the tasks.
        text_file (TextFile): The reader and writer of the text.
        console (TerminalConsole): The console the plan is printed to.
        icons (DocumentIcons): The document icon list.
        section (PlanVariantSection): The writer and reader of the personal variant section.
        keeps_variant (bool): Whether ``write`` with no variant keeps the section the file records.
        logger (Logger): The logger of the class.

    Notes:
        - The json block is the only source of the graph: the view is generated from it.
        - The fingerprint is written with the graph, so an edit of the view and the block together shows. It catches
          an edit, not a person who computes it again.
        - The same tasks always give the same text.
        - No text reaches the view with a raw ``<``, and no run of three backticks opens a block of its own.
        - The status printed is always a word, so that colour is never the only signal.
        - ``show`` asks nothing and changes nothing.
        - The workflow line sits outside the view, so the fingerprint and the json block do not hold it.
        - The personal variant section sits outside the view too, before it, so it is read before the approval
          and is outside the fingerprint.
    """

    FILE_NAME: ClassVar[str] = "PLAN.md"
    PLAN_PREFIX: ClassVar[str] = "**Plan:**"
    AWAITING_ENTRY: ClassVar[str] = "awaiting"
    AWAITING_WORD: ClassVar[str] = "Awaiting approval"
    APPROVED_ENTRY: ClassVar[str] = "approved"
    APPROVED_WORD: ClassVar[str] = "Approved"
    TITLE_ENTRY: ClassVar[str] = "ticket"
    WAVES_ENTRY: ClassVar[str] = "wave"
    GRAPH_ENTRY: ClassVar[str] = "dependency-graph"
    TASKS_ENTRY: ClassVar[str] = "task"
    PUSH_PREFIX: ClassVar[str] = "**Push:**"
    PUSH_AWAITING_WORD: ClassVar[str] = "Awaiting code review"
    WORKFLOW_PREFIX: ClassVar[str] = "**Workflow:**"
    WORKFLOW_LINE: ClassVar[re.Pattern[str]] = re.compile(r"\*\*Workflow:\*\* `([^`]+)` version (\S+)")
    VIEW_START: ClassVar[str] = "<!-- plan:view -->"
    VIEW_END: ClassVar[str] = "<!-- /plan:view -->"
    FINGERPRINT: ClassVar[str] = "<!-- plan:fingerprint {digest} -->"
    JSON_BLOCK: ClassVar[re.Pattern[str]] = re.compile(r"```json\n(.*?)\n```", re.DOTALL)
    FENCE_LINE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(```|~~~)")
    BACKTICKS: ClassVar[re.Pattern[str]] = re.compile(r"`{3,}")
    TILDES: ClassVar[re.Pattern[str]] = re.compile(r"~+")
    ZERO_WIDTH_SPACE: ClassVar[str] = "​"
    COMMAND: ClassVar[str] = "ticket"
    NARROW_COLS_MAX: ClassVar[int] = 79
    EMPTY: ClassVar[str] = "No plan yet. Run: hscaffold ticket plan {ticket}"
    STALE: ClassVar[str] = "STALE: render again before approving"

    def __init__(
        self,
        folder: Path,
        arrangement: Optional[PlanArrangement] = None,
        text_file: Optional[TextFile] = None,
        console: Optional[TerminalConsole] = None,
        icons: Optional[DocumentIcons] = None,
        keeps_variant: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the file of a ticket's plan.

        Args:
            folder (Path): The folder of the ticket.
            arrangement (Optional[PlanArrangement]): The arrangement to use, a new one when ``None``.
            text_file (Optional[TextFile]): The text file to use, a new one when ``None``.
            console (Optional[TerminalConsole]): The console to print to, a new one when ``None``.
            icons (Optional[DocumentIcons]): The document icon list, a new one when ``None``.
            keeps_variant (bool): Whether ``write`` with no variant keeps the section the file records.
            logger (Optional[Logger]): The logger of the class.
        """
        self.folder = folder
        self.path = folder / self.FILE_NAME
        self.arrangement = arrangement if arrangement else PlanArrangement()
        self.text_file = text_file if text_file else TextFile()
        self.console = console if console else TerminalConsole()
        self.icons = icons if icons else DocumentIcons()
        self.section = PlanVariantSection()
        self.keeps_variant = keeps_variant
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self) -> str:
        """Read the file.

        Returns:
            str: The normalised text.

        Raises:
            SETicketPlanUnreadable: When the file cannot be read.
        """
        try:
            return self.text_file.read(self.path)
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read the plan %s.", self.path)
            raise SETicketPlanUnreadable(
                f"Cannot read the plan {self.path}.",
                "Plan the ticket again.",
            ) from error

    def _task(self, index: int, item: JsonValue) -> PlanTask:
        """Build one task from its json value.

        Args:
            index (int): The position of the task in the block, from 1.
            item (JsonValue): The value read from the block.

        Returns:
            PlanTask: The task.

        Raises:
            SETicketPlanUnreadable: When the task is refused, naming the task and the field.
        """
        label = item.get("id", f"number {index}") if isinstance(item, dict) else f"number {index}"
        try:
            return PlanTask.model_validate(item)
        except SEInvalidPlanTaskException as error:
            self.logger.error("Refused task %s of %s: %s.", label, self.path, type(error).__name__)
            raise SETicketPlanUnreadable(
                f"The task {label} is refused: {error.cause}",
                "Edit the json block of the plan, then render it again.",
            ) from error
        except ValidationError as error:
            first = error.errors()[0]
            field = ".".join(str(part) for part in first["loc"]) or "task"
            self.logger.error("Refused task %s of %s in the field %s.", label, self.path, field)
            raise SETicketPlanUnreadable(
                f"The task {label} is refused in the field {field}: {first['msg']}.",
                "Edit the json block of the plan, then render it again.",
            ) from error

    def _view(self, text: str) -> str:
        """Return the text between the two markers.

        Args:
            text (str): The text of the file.

        Returns:
            str: The text between the markers, stripped, or an empty text when a marker is missing.
        """
        self.logger.debug("Reading the view of %s.", self.path)
        _head, start, tail = text.partition(self.VIEW_START)
        if not start or self.VIEW_END not in tail:
            return ""
        return tail.partition(self.VIEW_END)[0].strip()

    def _digest(self, tasks: List[PlanTask]) -> str:
        """Fingerprint a task graph.

        Args:
            tasks (List[PlanTask]): The tasks, in plan order.

        Returns:
            str: The hexadecimal SHA-256 of the tasks as canonical json.
        """
        self.logger.debug("Fingerprinting the %d tasks of %s.", len(tasks), self.path)
        data = [task.model_dump(mode="json", by_alias=True) for task in tasks]
        canonical = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def _lines(self) -> List[str]:
        """Return the lines of the file outside its view, which hold the status and the push lines.

        Returns:
            List[str]: The lines before the view, then the lines after it.
        """
        self.logger.debug("Reading the lines of %s outside its view.", self.path)
        head, start, tail = self._text().partition(self.VIEW_START)
        lines = head.splitlines()
        if start and self.VIEW_END in tail:
            lines.extend(tail.partition(self.VIEW_END)[2].splitlines())
        return lines

    def _span(self, lines: List[str]) -> Optional[Tuple[int, int]]:
        """Find the personal variant section outside the view.

        Args:
            lines (List[str]): Every line of the file.

        Returns:
            Optional[Tuple[int, int]]: The index of the head line and the index after the last part line,
                ``None`` when the file holds no section.
        """
        self.logger.debug("Looking for the variant section of %s.", self.path)
        in_view = False
        for start, line in enumerate(lines):
            in_view = in_view or self.VIEW_START in line
            if not in_view and line.startswith(self.section.PREFIX):
                end = start + 1
                while end < len(lines) and self.section.PART_LINE.fullmatch(lines[end].rstrip()):
                    end += 1
                return start, end
            if self.VIEW_END in line:
                in_view = False
        return None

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
            self.icons.heading(3, self.TASKS_ENTRY, f"{task.id}: {self._cell(task.title)}"),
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

    def _show_task(self, task: PlanTask, narrow: bool) -> None:
        """Print one task, on one line or on two.

        Args:
            task (PlanTask): The task.
            narrow (bool): Whether the console is narrow.
        """
        head = f"  {task.id}  {task.agent}  {task.title}"
        tail = "  ".join(
            part
            for part in (f"after {' '.join(task.depends_on)}" if task.depends_on else "", ", ".join(task.files))
            if part
        )
        self.logger.debug("Printing the task %s.", task.id)
        if narrow:
            self.console.text(head)
            self.console.text(f"    {tail}".rstrip())
        else:
            self.console.text(f"{head}  {tail}".rstrip())

    ############################
    # Publicly Exposed Methods #
    ############################

    def awaiting_line(self) -> str:
        """Return the status line of a plan the person has not approved.

        Returns:
            str: The line, as ``**Plan:** 🟡 Awaiting approval``, its icon taken from the list.
        """
        return f"{self.PLAN_PREFIX} {self.icons.badge(self.AWAITING_ENTRY, self.AWAITING_WORD)}"

    def approved_line(self) -> str:
        """Return the status line of an approved plan.

        Returns:
            str: The line, as ``**Plan:** 🟢 Approved``, its icon taken from the list.
        """
        return f"{self.PLAN_PREFIX} {self.icons.badge(self.APPROVED_ENTRY, self.APPROVED_WORD)}"

    def push_awaiting_line(self) -> str:
        """Return the push line of a ticket awaiting the code review.

        Returns:
            str: The line, as ``**Push:** 🟡 Awaiting code review``, its icon taken from the list.
        """
        return f"{self.PUSH_PREFIX} {self.icons.badge(self.AWAITING_ENTRY, self.PUSH_AWAITING_WORD)}"

    def push_approved_line(self) -> str:
        """Return the push line of an approved push.

        Returns:
            str: The line, as ``**Push:** 🟢 Approved``, its icon taken from the list.
        """
        return f"{self.PUSH_PREFIX} {self.icons.badge(self.APPROVED_ENTRY, self.APPROVED_WORD)}"

    def exists(self) -> bool:
        """Say whether the file exists.

        Returns:
            bool: ``True`` when it does.
        """
        return self.path.is_file()

    def write(
        self,
        title: str,
        tasks: List[PlanTask],
        pack: Optional[WorkflowPack] = None,
        variant: Optional[PersonalVariant] = None,
    ) -> None:
        """Write the file, awaiting approval, after the task graph is accepted.

        Args:
            title (str): The title of the plan.
            tasks (List[PlanTask]): The tasks, in plan order.
            pack (Optional[WorkflowPack]): The workflow pack the plan records, none when ``None``.
            variant (Optional[PersonalVariant]): The personal variant that applies, none when ``None``. With
                ``keeps_variant``, ``None`` keeps the section the file already records.

        Raises:
            SEGraphError: When the task graph is refused, and then nothing is written.
            SETicketPlanUnreadable: When ``keeps_variant`` reads a file that exists but cannot be read.
        """
        waves = self.arrangement.waves(tasks)
        block = json.dumps(
            [task.model_dump(mode="json", by_alias=True) for task in tasks], indent=2, ensure_ascii=False
        )
        workflow = [f"{self.WORKFLOW_PREFIX} `{pack.name}` version {pack.version}", ""] if pack else []
        recorded = self.variant_lines() if self.keeps_variant and variant is None else []
        text = "\n".join(
            [
                self.awaiting_line(),
                "",
                self.icons.heading(1, self.TITLE_ENTRY, f"Plan of {self.folder.name}: {title}"),
                "",
                *workflow,
                *(recorded or self.section.lines(variant)),
                "",
                self.VIEW_START,
                "",
                self.render(waves),
                "",
                self.VIEW_END,
                "",
                self.FINGERPRINT.format(digest=self._digest(tasks)),
                "",
                "<details>",
                "<summary>Task graph, as json</summary>",
                "",
                "```json",
                block,
                "```",
                "",
                "</details>",
                "",
            ]
        )
        self.text_file.write(self.path, text)
        self.logger.info("Wrote the plan of %d tasks to %s.", len(tasks), self.path)

    def tasks(self) -> List[PlanTask]:
        """Read the tasks from the json block.

        Returns:
            List[PlanTask]: The tasks, in file order.

        Raises:
            SETicketPlanUnreadable: When the file is missing, has no single json block,
                or is not json, or when a task is refused.
        """
        blocks = self.JSON_BLOCK.findall(self._text())
        if len(blocks) != 1:
            self.logger.error("Refused the plan %s.", self.path)
            raise SETicketPlanUnreadable(
                f"The plan {self.path} holds {len(blocks)} JSON blocks instead of one.",
                "Keep one json block in the plan.",
            )
        try:
            data = json.loads(blocks[0])
        except json.JSONDecodeError as error:
            self.logger.error("Refused the plan %s.", self.path)
            raise SETicketPlanUnreadable(
                f"The json block of {self.path} is not json: {error.msg} at line {error.lineno}.",
                "Fix the json block.",
            ) from error
        if not isinstance(data, list):
            self.logger.error("Refused the plan %s.", self.path)
            raise SETicketPlanUnreadable(
                f"The json block of {self.path} is not an array.",
                "Write the tasks as one array.",
            )
        tasks = [self._task(index, item) for index, item in enumerate(data, start=1)]
        self.logger.debug("Read %d tasks from %s.", len(tasks), self.path)
        return tasks

    def waves(self) -> List[List[PlanTask]]:
        """Split the tasks of the file into waves.

        Returns:
            List[List[PlanTask]]: The waves.

        Raises:
            SETicketPlanUnreadable: As ``tasks`` does, or when the task graph is refused, naming why.
        """
        tasks = self.tasks()
        try:
            return self.arrangement.waves(tasks)
        except SEGraphError as error:
            self.logger.error("Refused the task graph of %s.", self.path)
            raise SETicketPlanUnreadable(
                f"The task graph of {self.path} is refused: {error.cause}",
                "Edit the json block of the plan, then render it again.",
            ) from error

    def approved(self) -> bool:
        """Say whether the person approved the plan.

        Returns:
            bool: ``True`` when the status line is exactly ``APPROVED``.
        """
        self.logger.debug("Reading the status of %s.", self.path)
        if not self.exists():
            return False
        lines = self._lines()
        return bool(lines) and lines[0] == self.approved_line()

    def push(self) -> str:
        """Read the push line.

        Returns:
            str: ``-`` with no push line, else its words in capitals, as ``AWAITING CODE REVIEW``.
        """
        self.logger.debug("Reading the push line of %s.", self.path)
        for line in self._lines()[1:]:
            if line.startswith(self.PUSH_PREFIX):
                return " ".join(re.findall(r"[A-Za-z]+", line[len(self.PUSH_PREFIX) :])).upper()
        return "-"

    def workflow(self) -> Optional[Tuple[str, str]]:
        """Read the workflow pack the plan records.

        Returns:
            Optional[Tuple[str, str]]: The name and the version of the first workflow line outside the view,
                ``None`` when the file does not exist or holds no such line.

        Raises:
            SETicketPlanUnreadable: When the file exists but cannot be read.
        """
        self.logger.debug("Reading the workflow of %s.", self.path)
        if not self.exists():
            return None
        line = next((line for line in self._lines() if line.startswith(self.WORKFLOW_PREFIX)), None)
        if line is None:
            return None
        match = self.WORKFLOW_LINE.fullmatch(line.rstrip())
        if match is None:
            self.logger.warning("The workflow line of %s names no pack and version.", self.path)
            return None
        return match.group(1), match.group(2)

    def variant_digest(self) -> str:
        """Read the digest of the personal variant the plan records.

        Returns:
            str: The recorded digest, ``PlanVariantSection.NONE_DIGEST`` when the file does not exist or records
                no variant.

        Raises:
            SETicketPlanUnreadable: When the file exists but cannot be read.
        """
        self.logger.debug("Reading the variant digest of %s.", self.path)
        if not self.exists():
            return self.section.NONE_DIGEST
        return self.section.recorded(self._lines())

    def variant_lines(self) -> List[str]:
        """Read the lines of the personal variant section.

        Returns:
            List[str]: The head line and the part lines, empty when the file does not exist or holds no section.

        Raises:
            SETicketPlanUnreadable: When the file exists but cannot be read.
        """
        self.logger.debug("Reading the variant section of %s.", self.path)
        if not self.exists():
            return []
        lines = self._text().splitlines()
        span = self._span(lines)
        return [line.rstrip() for line in lines[span[0] : span[1]]] if span else []

    def write_variant(self, variant: Optional[PersonalVariant]) -> None:
        """Replace the personal variant section, and change nothing else.

        Args:
            variant (Optional[PersonalVariant]): The variant to record, ``None`` when none applies.

        Raises:
            SETicketPlanUnreadable: When the file cannot be read.

        Notes:
            - A file with no section gets one before the view.
        """
        lines = self._text().splitlines(keepends=True)
        section = [f"{line}\n" for line in self.section.lines(variant)]
        span = self._span(lines)
        if span:
            lines[span[0] : span[1]] = section
        else:
            view = next((index for index, line in enumerate(lines) if self.VIEW_START in line), len(lines))
            lines[view:view] = [*section, "\n"]
        self.text_file.write(self.path, "".join(lines))
        self.logger.info("Wrote the personal variant of %s.", self.path)

    def current(self) -> bool:
        """Say whether the view and the fingerprint are those of the json block now.

        Returns:
            bool: ``True`` when they are, ``False`` when one is not.

        Raises:
            SETicketPlanUnreadable: As ``waves`` does.
        """
        rendered = self.render(self.waves())
        if self.FINGERPRINT.format(digest=self.digest()) not in self._lines():
            self.logger.warning("The tasks of %s are not those it was written with.", self.path)
            return False
        return self._view(self._text()) == rendered.strip()

    def digest(self) -> str:
        """Fingerprint the task graph of the json block.

        Returns:
            str: The hexadecimal SHA-256 of the tasks as canonical json, the same for the same graph.

        Raises:
            SETicketPlanUnreadable: As ``tasks`` does.
        """
        return self._digest(self.tasks())

    def void(self) -> None:
        """Write ``AWAITING`` in place of the status line, and change nothing else."""
        _, line_end, rest = self._text().partition("\n")
        self.text_file.write(self.path, self.awaiting_line() + line_end + rest)
        self.logger.info("Voided the approval of %s.", self.path)

    def approve(self) -> None:
        """Write ``APPROVED`` in place of the status line, and change nothing else.

        Notes:
            - Only the person's confirmation leads to it: ``hscaffold ticket approve`` calls it once they confirm.
        """
        _, line_end, rest = self._text().partition("\n")
        self.text_file.write(self.path, self.approved_line() + line_end + rest)
        self.logger.info("Approved the plan %s.", self.path)

    def write_push(self, line: str) -> None:
        """Write the push line right after the plan status line, and change nothing else.

        Args:
            line (str): The push line, replacing any push line of the file.

        Notes:
            - A line that starts with the push prefix inside the view is part of the view and stays.
        """
        kept: List[str] = []
        in_view = False
        for text in self._text().splitlines(keepends=True):
            if self.VIEW_START in text:
                in_view = True
            if in_view or not text.startswith(self.PUSH_PREFIX):
                kept.append(text)
            if self.VIEW_END in text:
                in_view = False
        first = kept[0].rstrip("\r\n") if kept else ""
        self.text_file.write(self.path, first + "\n" + line + "\n" + "".join(kept[1:]))
        self.logger.info("Wrote the push line of %s.", self.path)

    def render(self, waves: List[List[PlanTask]]) -> str:
        """Render the view of a plan: its waves, its dependency graph and one section per task.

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
            self.icons.heading(2, self.WAVES_ENTRY, "Waves"),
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
        lines += ["", self.icons.heading(2, self.GRAPH_ENTRY, "Dependency graph"), "", "```mermaid", "flowchart LR"]
        for number, wave in enumerate(waves, start=1):
            lines += [f'  subgraph W{number}["Wave {number}"]', "    direction TB"]
            lines += [f"    {task.id}[{self._label(task)}]" for task in wave]
            lines.append("  end")
        for task in tasks:
            lines += [f"  {dependency} --> {task.id}" for dependency in task.depends_on]
        lines += ["```", "", self.icons.heading(2, self.TASKS_ENTRY, "Tasks"), ""]
        for number, wave in enumerate(waves, start=1):
            for task in wave:
                lines += self._section(task, number, unblocks)
        self.logger.debug("Rendered %d tasks in %d waves.", len(tasks), len(waves))
        return "\n".join(lines).rstrip("\n")

    def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None:
        """Print the plan, as S-F5-02 draws it.

        Args:
            title (str): The ticket's title.
            location (str): The path of ``PLAN.md`` relative to the project root, with ``/``.
            held_by (List[str]): The tickets that hold files this plan needs.
            assumptions (List[str]): The assumptions of the plan.

        Raises:
            SETicketPlanUnreadable: When the plan cannot be read, or its task graph is refused.
        """
        ticket_id = self.folder.name
        self.console.header(self.COMMAND, f"Plan of {ticket_id} {title}")
        if not self.exists():
            self.logger.warning("The ticket %s has no plan.", ticket_id)
            self.console.text(self.EMPTY.format(ticket=ticket_id))
            return
        waves = self.waves()
        approved = self.approved()
        status = "APPROVED" if approved else "AWAITING APPROVAL"
        self.console.text(f"Plan: {status}   Push: {self.push()}")
        workflow = self.workflow()
        if workflow:
            self.console.text(f"Workflow: {workflow[0]} {workflow[1]}")
        recorded = self.variant_lines()
        head = recorded[0].removeprefix(self.section.PREFIX).strip() if recorded else self.section.NONE_TEXT
        self.console.text(f"Personal variant: {head}")
        for part in recorded[1:]:
            self.console.text(f"  {part.removeprefix('- ')}")
        if not self.current():
            self.console.text(self.STALE)
        width = self.console.probe.width()
        narrow = width is not None and width <= self.NARROW_COLS_MAX
        for number, wave in enumerate(waves, start=1):
            self.console.text(f"Wave {number}")
            for task in wave:
                self._show_task(task, narrow)
        count = sum(len(wave) for wave in waves)
        widest = max((len(wave) for wave in waves), default=0)
        agents = min(widest, OrchestratorConfig().max_agents)
        holders = ", ".join(held_by) if held_by else "nothing"
        self.console.text(f"{count} tasks, {len(waves)} waves, up to {agents} agents at once. Held by: {holders}.")
        if assumptions:
            self.console.text("Assumptions:")
            for assumption in assumptions:
                self.console.text(f"  {assumption}")
        else:
            self.console.text("Assumptions: none.")
        if not approved:
            self.console.text(f"To approve: set the line `{self.approved_line()}` in {location}")
            self.console.text(f"Then run: hscaffold {self.COMMAND} run {ticket_id}")
        self.logger.info("Printed the plan of %s, %d tasks.", ticket_id, count)
