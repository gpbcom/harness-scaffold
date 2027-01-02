from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CarrySource, CarryStage
from hscaffold.model.module.adoption.ticket.task.task import CarriedTask
from hscaffold.module.adoption.ticket.exception import SECarryUnreadableError


class TicketSourceReader:
    """Reads the ticket folders and the run state of the other harness (UC-F2-10 steps 2 and 3).

    Attributes:
        TICKETS_FOLDER (ClassVar[str]): The folder of the ticket folders.
        HARNESS_FOLDERS (ClassVar[Tuple[Tuple[CarrySource, str], ...]]): The folder that tells each harness.
        STATE_FOLDER (ClassVar[str]): The folder of the run states, in the Git directory.
        STATE_FILE (ClassVar[str]): The run state of one ticket.
        INTEGRATED_KEY (ClassVar[str]): The state's key of the integrated tasks.
        PATHS_KEY (ClassVar[str]): The state's key of the ticket's own files.
        CARRIED_EVENT (ClassVar[str]): The start of the event of a ticket carried over.
        NEXT_COMMANDS (ClassVar[Dict[CarryStage, str]]): The command that continues a ticket at each stage.
        TICKET_PAGE (ClassVar[str]): The file that states the ticket.
        PLAN_PAGE (ClassVar[str]): The file of the plan.
        PROGRESS_PAGE (ClassVar[str]): The file of the events.
        PLAN_PREFIX (ClassVar[str]): The start of the plan's status line.
        PUSH_PREFIX (ClassVar[str]): The start of the push line.
        APPROVED_WORDS (ClassVar[str]): The words of an approved status line.
        REVIEW_WORDS (ClassVar[str]): The words of a push line that waits for the code review.
        FENCE (ClassVar[re.Pattern[str]]): A line that opens or closes a fenced block.
        EVENTS_HEADING (ClassVar[re.Pattern[str]]): The heading of the events section.
        PULL_REQUEST (ClassVar[re.Pattern[str]]): The address of a pull request.
        FIX_PREFIX (ClassVar[str]): The start of the id of a fix round, which the state records beside the tasks.
        root (Path): The project, resolved.
        git_dir (Path): The Git directory that holds the run states.
        text_file (TextFile): The reader of the text files.
        logger (Logger): The logger of the reader.

    Notes:
        - Only files are read: no Git process and no network.
        - **Anything that is not recognised is refused**, naming the file and the line, and never guessed.
    """

    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    HARNESS_FOLDERS: ClassVar[Tuple[Tuple[CarrySource, str], ...]] = (
        (CarrySource.BOOTSTRAP, ".claude/scripts/bootstrap_harness"),
        (CarrySource.ERP, ".claude/scripts/erp_harness"),
    )
    STATE_FOLDER: ClassVar[str] = "erp"
    STATE_FILE: ClassVar[str] = "state.json"
    INTEGRATED_KEY: ClassVar[str] = "integrated"
    PATHS_KEY: ClassVar[str] = "paths"
    CARRIED_EVENT: ClassVar[str] = "Carried over from the {source} harness"
    NEXT_COMMANDS: ClassVar[Dict[CarryStage, str]] = {
        CarryStage.NOT_PLANNED: "hscaffold ticket plan {ticket}",
        CarryStage.AWAITING_APPROVAL: "hscaffold ticket approve {ticket}",
        CarryStage.APPROVED: "hscaffold ticket run {ticket}",
        CarryStage.STOPPED: "hscaffold ticket run {ticket}",
        CarryStage.CODE_REVIEW: "hscaffold ticket diff {ticket}",
        CarryStage.PUSH_APPROVED: "hscaffold ticket run {ticket}",
        CarryStage.PULL_REQUEST: "none, the pull request merges as it is",
    }
    TICKET_PAGE: ClassVar[str] = "TICKET.md"
    PLAN_PAGE: ClassVar[str] = "PLAN.md"
    PROGRESS_PAGE: ClassVar[str] = "PROGRESS.md"
    PLAN_PREFIX: ClassVar[str] = "**Plan:**"
    PUSH_PREFIX: ClassVar[str] = "**Push:**"
    APPROVED_WORDS: ClassVar[str] = "Approved"
    REVIEW_WORDS: ClassVar[str] = "Awaiting code review"
    FENCE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(`{3,}|~{3,})\s*(.*?)\s*$")
    EVENTS_HEADING: ClassVar[re.Pattern[str]] = re.compile(r"^##\s+[^A-Za-z]*Events\s*$")
    PULL_REQUEST: ClassVar[re.Pattern[str]] = re.compile(r"https?://[^\s|()<>]+/pull/\d+")
    FIX_PREFIX: ClassVar[str] = "FIX-"

    def __init__(
        self,
        root: Path,
        git_dir: Optional[Path] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of one project.

        Args:
            root (Path): The project.
            git_dir (Optional[Path]): The Git directory, found from the project's ``.git`` when ``None``.
            text_file (Optional[TextFile]): The reader of the text files, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.

        Raises:
            SECarryUnreadableError: If the ``.git`` file of the project cannot be read.
        """
        self.root = root.resolve()
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)
        self.git_dir = git_dir if git_dir is not None else self._find_git_dir()

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, path: Path, line: int, problem: str, cause: Optional[Exception] = None) -> NoReturn:
        """Log and raise the refusal of a file.

        Args:
            path (Path): The file.
            line (int): The line of the fault, 1 when it has none.
            problem (str): What is wrong, as a phrase without a full stop.
            cause (Optional[Exception]): The error behind the refusal, if any.

        Raises:
            SECarryUnreadableError: Always.
        """
        self.logger.error("Cannot read %s, line %d: %s.", path, line, problem)
        raise SECarryUnreadableError(
            f"Cannot read {path}, line {line}: {problem}.",  # noqa: E501
            "Correct the file, then run the command again.",
        ) from cause

    def _lines(self, path: Path) -> List[str]:
        """Read the lines of a file.

        Args:
            path (Path): The file.

        Returns:
            List[str]: The lines.

        Raises:
            SECarryUnreadableError: If the file is missing, cannot be read or is not UTF-8.
        """
        try:
            return self.text_file.read(path).split(TextFile.LINE_END)
        except SETextFileUnreadable as error:
            self._refuse(path, 1, "it is missing or is not a text file in UTF-8", error)

    def _find_git_dir(self) -> Path:
        """Find the Git directory that holds the run states, from files only.

        Returns:
            Path: ``.git``, or the common directory a ``.git`` file leads to.

        Raises:
            SECarryUnreadableError: If the ``.git`` file names no folder.
        """
        marker = self.root / ".git"
        if not marker.is_file():
            self.logger.debug("The Git directory is %s.", marker)
            return marker
        first = self._lines(marker)[0].strip()
        named = first.removeprefix("gitdir:").strip()
        if not first.startswith("gitdir:") or not named:
            self._refuse(marker, 1, "it names no Git directory")
        own = (self.root / named).resolve()
        pointer = own / "commondir"
        if not pointer.is_file():
            self.logger.debug("The Git directory is %s.", own)
            return own
        common = (own / self._lines(pointer)[0].strip()).resolve()
        self.logger.debug("The common Git directory is %s.", common)
        return common

    def _folder(self, ticket: str) -> Path:
        """Give the folder of a ticket.

        Args:
            ticket (str): The ticket id.

        Returns:
            Path: The folder.
        """
        return self.root / self.TICKETS_FOLDER / ticket

    def _title(self, ticket: str) -> str:
        """Read the title of a ticket from the first heading of its page.

        Args:
            ticket (str): The ticket id.

        Returns:
            str: The title, without its icon and its id.

        Raises:
            SECarryUnreadableError: If the page cannot be read or holds no title.
        """
        path = self._folder(ticket) / self.TICKET_PAGE
        for number, line in enumerate(self._lines(path), start=1):
            if line.startswith("# "):
                title = re.sub(r"^[^\w`]+", "", line[2:]).removeprefix(f"{ticket}:").strip()
                if not title:
                    self._refuse(path, number, "its heading holds no title")
                self.logger.debug("Read the title of %s.", ticket)
                return title
        self._refuse(path, 1, "it holds no title heading")

    def _events(self, ticket: str) -> List[str]:
        """Read the events of a ticket, as table rows or as bullets.

        Args:
            ticket (str): The ticket id.

        Returns:
            List[str]: Each event's text, without its time, oldest first.

        Raises:
            SECarryUnreadableError: If the file cannot be read, or is missing while the ticket has a plan.
        """
        folder = self._folder(ticket)
        path = folder / self.PROGRESS_PAGE
        if not path.exists() and not (folder / self.PLAN_PAGE).exists():
            self.logger.debug("%s has no plan and no progress file.", ticket)
            return []
        events: List[str] = []
        inside = False
        for line in self._lines(path):
            if line.startswith("## "):
                inside = bool(self.EVENTS_HEADING.match(line))
            elif inside and line.startswith("|"):
                cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
                events.append(" | ".join(cells[1:]))
            elif inside and line.startswith("- "):
                events.append(line[2:].partition(" ")[2])
        self.logger.debug("Read %d events of %s.", len(events), ticket)
        return events

    def _state(self, ticket: str) -> Tuple[List[str], Optional[List[str]]]:
        """Read the run state of a ticket.

        Args:
            ticket (str): The ticket id.

        Returns:
            Tuple[List[str], Optional[List[str]]]: The integrated tasks, each once, and the own files if recorded.

        Raises:
            SECarryUnreadableError: If the state cannot be read or is not recognised.
        """
        path = self.git_dir / self.STATE_FOLDER / ticket / self.STATE_FILE
        if not path.exists():
            self.logger.debug("%s has no run state.", ticket)
            return [], None
        try:
            state: JsonValue = json.loads(TextFile.LINE_END.join(self._lines(path)))
        except json.JSONDecodeError as error:
            self._refuse(path, error.lineno, "it is not valid JSON", error)
        if not isinstance(state, dict):
            self._refuse(path, 1, "it is not a JSON object")
        integrated = self._names(path, self.INTEGRATED_KEY, state.get(self.INTEGRATED_KEY, []))
        paths = None
        if self.PATHS_KEY in state:
            paths = self._names(path, self.PATHS_KEY, state[self.PATHS_KEY])
        self.logger.debug("Read the run state of %s.", ticket)
        return list(dict.fromkeys(integrated)), paths

    def _names(self, path: Path, key: str, value: JsonValue) -> List[str]:
        """Check that a value of the run state is a list of names.

        Args:
            path (Path): The state file.
            key (str): The key of the value.
            value (JsonValue): The value.

        Returns:
            List[str]: The names.

        Raises:
            SECarryUnreadableError: If the value is not a list of non-empty strings.
        """
        if isinstance(value, list):
            names = [item for item in value if isinstance(item, str) and item.strip()]
            if len(names) == len(value):
                self.logger.debug("Read %d names under %s.", len(names), key)
                return names
        self._refuse(path, 1, f"its {key} is not a list of names")

    def _scan(self, path: Path) -> Tuple[List[Tuple[int, str]], List[Tuple[int, str, str]]]:
        """Split a Markdown file into its lines outside fences and its fenced blocks.

        Args:
            path (Path): The file.

        Returns:
            Tuple[List[Tuple[int, str]], List[Tuple[int, str, str]]]: The numbered lines outside fences, then each
                block as its opening line number, its language and its text.

        Raises:
            SECarryUnreadableError: If the file cannot be read or a fence is never closed.
        """
        outside: List[Tuple[int, str]] = []
        blocks: List[Tuple[int, str, str]] = []
        fence, language, start = "", "", 0
        content: List[str] = []
        for number, line in enumerate(self._lines(path), start=1):
            found = self.FENCE.match(line)
            if fence:
                if found and found.group(1).startswith(fence) and not found.group(2):
                    blocks.append((start, language, TextFile.LINE_END.join(content)))
                    fence = ""
                else:
                    content.append(line)
            elif found:
                fence, language, start, content = found.group(1), found.group(2), number, []
            else:
                outside.append((number, line))
        if fence:
            self._refuse(path, start, "its fenced block is never closed")
        self.logger.debug("Scanned %s with %d fenced blocks.", path, len(blocks))
        return outside, blocks

    def _status(self, path: Path, lines: List[Tuple[int, str]], prefix: str) -> Optional[Tuple[int, str]]:
        """Find the one status line with a prefix.

        Args:
            path (Path): The plan.
            lines (List[Tuple[int, str]]): The numbered lines outside fences.
            prefix (str): The start of the status line.

        Returns:
            Optional[Tuple[int, str]]: Its line number and its words without the icon, ``None`` when absent.

        Raises:
            SECarryUnreadableError: If the line appears twice.
        """
        found = [(number, line) for number, line in lines if line.startswith(prefix)]
        if len(found) > 1:
            self._refuse(path, found[1][0], f"it holds two {prefix} lines")
        if not found:
            self.logger.debug("%s holds no %s line.", path, prefix)
            return None
        number, line = found[0]
        return number, re.sub(r"^[^A-Za-z]+", "", line.removeprefix(prefix)).strip()

    def _planned_stage(self, ticket: str, integrated: List[str]) -> CarryStage:
        """Tell the stage of a planned ticket from its status lines and its run state.

        Args:
            ticket (str): The ticket id.
            integrated (List[str]): The integrated tasks.

        Returns:
            CarryStage: The stage, a pushed ticket being ``PUSH_APPROVED`` whether or not it has a pull request.

        Raises:
            SECarryUnreadableError: If a status line is missing or not recognised.
        """
        path = self._folder(ticket) / self.PLAN_PAGE
        lines = self._scan(path)[0]
        plan = self._status(path, lines, self.PLAN_PREFIX)
        if plan is None:
            self._refuse(path, 1, "it holds no plan status line")
        push = self._status(path, lines, self.PUSH_PREFIX)
        if push is not None and push[1] not in (self.APPROVED_WORDS, self.REVIEW_WORDS):
            self._refuse(path, push[0], "its push line is not recognised")
        self.logger.debug("Read the status lines of %s.", ticket)
        if plan[1] != self.APPROVED_WORDS:
            return CarryStage.AWAITING_APPROVAL
        if push is None:
            return CarryStage.STOPPED if integrated else CarryStage.APPROVED
        return CarryStage.CODE_REVIEW if push[1] == self.REVIEW_WORDS else CarryStage.PUSH_APPROVED

    ############################
    # Publicly Exposed Methods #
    ############################

    def source(self) -> Optional[CarrySource]:
        """Tell which other harness the project holds.

        Returns:
            Optional[CarrySource]: The first harness of ``HARNESS_FOLDERS`` whose folder exists, ``None`` when none.
        """
        for source, folder in self.HARNESS_FOLDERS:
            if (self.root / folder).is_dir():
                self.logger.debug("Found the %s harness.", source)
                return source
        self.logger.debug("Found no other harness.")
        return None

    def open_tickets(self) -> List[str]:
        """List the tickets that have a folder with a ticket page.

        Returns:
            List[str]: The ticket ids, sorted.
        """
        folder = self.root / self.TICKETS_FOLDER
        found = sorted(
            entry.name
            for entry in (folder.iterdir() if folder.is_dir() else [])
            if re.fullmatch(CarriedTicket.TICKET_PATTERN, entry.name) and (entry / self.TICKET_PAGE).is_file()
        )
        self.logger.info("Found %d ticket folders.", len(found))
        return found

    def plan_tasks(self, ticket: str) -> List[CarriedTask]:
        """Read the task objects of the json block of a ticket's plan.

        Args:
            ticket (str): The ticket id.

        Returns:
            List[CarriedTask]: One task per object, keys in their order, empty when the ticket has no plan.

        Raises:
            SECarryUnreadableError: If the block is missing, doubled, not JSON or not a list of task objects.
        """
        path = self._folder(ticket) / self.PLAN_PAGE
        if not path.exists():
            self.logger.debug("%s has no plan.", ticket)
            return []
        blocks = [(start, text) for start, language, text in self._scan(path)[1] if language == "json"]
        if not blocks:
            self._refuse(path, 1, "it holds no json block")
        if len(blocks) > 1:
            self._refuse(path, blocks[1][0], "it holds two json blocks")
        start, text = blocks[0]
        try:
            data: JsonValue = json.loads(text)
        except json.JSONDecodeError as error:
            self._refuse(path, start + error.lineno, "its json block is not valid JSON", error)
        if not isinstance(data, list):
            self._refuse(path, start, "its json block is not a list of task objects")
        tasks: List[CarriedTask] = []
        for item in data:
            if not isinstance(item, dict):
                self._refuse(path, start, "its json block is not a list of task objects")
            try:
                tasks.append(CarriedTask(entries=[JsonEntry(key=key, value=value) for key, value in item.items()]))
            except SEInvalidJsonEntryException as error:
                self._refuse(path, start, "a task object has an empty key", error)
        self.logger.info("Read %d tasks of %s.", len(tasks), ticket)
        return tasks

    def read(self, ticket: str) -> CarriedTicket:
        """Read one ticket of the other harness.

        Args:
            ticket (str): The ticket id.

        Returns:
            CarriedTicket: The ticket, at the stage its files show.

        Raises:
            SECarryUnreadableError: If a file of the ticket cannot be read or is not recognised.

        Notes:
            - ``integrated`` lists tasks of the plan only: a fix round (``FIX-``) is left out.
            - Any other integrated task the plan does not hold is refused, but for a ticket carried over already,
              whose plan is not checked and whose unknown tasks are left out.
        """
        source = self.source()
        if source is None:
            self._refuse(self.root / self.HARNESS_FOLDERS[0][1], 1, "no other harness is installed")
        title = self._title(ticket)
        events = self._events(ticket)
        marker = self.CARRIED_EVENT.format(source=source.value)
        carried = any(event.startswith(marker) for event in events)
        integrated, paths = self._state(ticket)
        tasks = self.plan_tasks(ticket)
        known = {entry.value for task in tasks for entry in task.entries if entry.key == "id"}
        unknown = [task for task in integrated if task not in known and not task.startswith(self.FIX_PREFIX)]
        if unknown and not carried:
            state = self.git_dir / self.STATE_FOLDER / ticket / self.STATE_FILE
            self._refuse(state, 1, "an integrated task is not in the plan")
        integrated = [task for task in integrated if task in known]
        stage = CarryStage.NOT_PLANNED
        if (self._folder(ticket) / self.PLAN_PAGE).exists():
            stage = self._planned_stage(ticket, integrated)
        pull_request = None
        if stage is CarryStage.PUSH_APPROVED:
            addresses = [found.group(0) for event in events for found in self.PULL_REQUEST.finditer(event)]
            if addresses:
                stage, pull_request = CarryStage.PULL_REQUEST, addresses[-1]
        folder = f"{self.TICKETS_FOLDER}/{ticket}"
        self.logger.info("Read %s at the stage %s.", ticket, stage)
        return CarriedTicket(
            ticket=ticket,
            source=source,
            stage=stage,
            title=title,
            folder=folder,
            tasks=len(tasks),
            integrated=integrated,
            own_files=[folder] if paths is None else paths,
            next_command=self.NEXT_COMMANDS[stage].format(ticket=ticket),
            pull_request=pull_request,
            carried=carried,
        )

    def read_all(self) -> List[CarriedTicket]:
        """Read every open ticket, in order.

        Returns:
            List[CarriedTicket]: One entry per ticket of ``open_tickets``.

        Raises:
            SECarryUnreadableError: If a ticket cannot be read, for the first one only.
        """
        tickets = [self.read(ticket) for ticket in self.open_tickets()]
        self.logger.info("Read %d tickets.", len(tickets))
        return tickets
