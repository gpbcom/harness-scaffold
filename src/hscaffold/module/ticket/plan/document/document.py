from __future__ import annotations

# Standard library imports
import hashlib
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.model.engine.orchestrator.run.graph.task.exception import SEInvalidPlanTaskException
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.plan.document.page.page import PlanPage


class TicketPlanFile:
    """The ``PLAN.md`` of a ticket: the one class that reads and writes it (E-F5-02, BR-F5-01).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file.
        AWAITING (ClassVar[str]): The status line of a plan the person has not approved.
        APPROVED (ClassVar[str]): The status line of an approved plan.
        PUSH_PREFIX (ClassVar[str]): The start of the push line.
        VIEW_START (ClassVar[str]): The marker that opens the view.
        VIEW_END (ClassVar[str]): The marker that closes the view.
        FINGERPRINT (ClassVar[str]): The line that holds the fingerprint of the task graph the file was written with.
        JSON_BLOCK (ClassVar[re.Pattern[str]]): A fenced json block.
        folder (Path): The folder of the ticket.
        path (Path): The file.
        arrangement (PlanArrangement): The waves of the tasks.
        page (PlanPage): The view of the waves.
        text_file (TextFile): The reader and writer of the text.
        logger (Logger): The logger of the class.

    Notes:
        - The json block is the only source of the graph: the view is generated from it.
        - The fingerprint is written with the graph, so an edit of the view and the block together shows. It catches
          an edit, not a person who computes it again.
    """

    FILE_NAME: ClassVar[str] = "PLAN.md"
    AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    PUSH_PREFIX: ClassVar[str] = "**Push:**"
    VIEW_START: ClassVar[str] = "<!-- plan:view -->"
    VIEW_END: ClassVar[str] = "<!-- /plan:view -->"
    FINGERPRINT: ClassVar[str] = "<!-- plan:fingerprint {digest} -->"
    JSON_BLOCK: ClassVar[re.Pattern[str]] = re.compile(r"```json\n(.*?)\n```", re.DOTALL)

    def __init__(
        self,
        folder: Path,
        arrangement: Optional[PlanArrangement] = None,
        page: Optional[PlanPage] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the file of a ticket's plan.

        Args:
            folder (Path): The folder of the ticket.
            arrangement (Optional[PlanArrangement]): The arrangement to use, a new one when ``None``.
            page (Optional[PlanPage]): The page to use, a new one when ``None``.
            text_file (Optional[TextFile]): The text file to use, a new one when ``None``.
            logger (Optional[Logger]): The logger of the class.
        """
        self.folder = folder
        self.path = folder / self.FILE_NAME
        self.arrangement = arrangement if arrangement else PlanArrangement()
        self.page = page if page else PlanPage()
        self.text_file = text_file if text_file else TextFile()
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

    ############################
    # Publicly Exposed Methods #
    ############################

    def exists(self) -> bool:
        """Say whether the file exists.

        Returns:
            bool: ``True`` when it does.
        """
        return self.path.is_file()

    def write(self, title: str, tasks: List[PlanTask]) -> None:
        """Write the file, awaiting approval, after the task graph is accepted.

        Args:
            title (str): The title of the plan.
            tasks (List[PlanTask]): The tasks, in plan order.

        Raises:
            SEGraphError: When the task graph is refused, and then nothing is written.
        """
        waves = self.arrangement.waves(tasks)
        block = json.dumps(
            [task.model_dump(mode="json", by_alias=True) for task in tasks], indent=2, ensure_ascii=False
        )
        text = "\n".join(
            [
                self.AWAITING,
                "",
                f"# Plan of {self.folder.name}: {title}",
                "",
                self.VIEW_START,
                "",
                self.page.render(waves),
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
            SETicketPlanUnreadable: As ``tasks`` does.
            SEGraphError: When the task graph is refused.
        """
        return self.arrangement.waves(self.tasks())

    def approved(self) -> bool:
        """Say whether the person approved the plan.

        Returns:
            bool: ``True`` when the status line is exactly ``APPROVED``.
        """
        self.logger.debug("Reading the status of %s.", self.path)
        if not self.exists():
            return False
        lines = self._lines()
        return bool(lines) and lines[0] == self.APPROVED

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

    def current(self) -> bool:
        """Say whether the view and the fingerprint are those of the json block now.

        Returns:
            bool: ``True`` when they are, ``False`` when one is not, or when the graph of the block is invalid.

        Raises:
            SETicketPlanUnreadable: As ``tasks`` does.
        """
        try:
            rendered = self.page.render(self.waves())
        except SEGraphError:
            self.logger.warning("The graph of %s is invalid.", self.path)
            return False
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
        self.text_file.write(self.path, self.AWAITING + line_end + rest)
        self.logger.info("Voided the approval of %s.", self.path)
