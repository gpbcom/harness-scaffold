from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from os.path import relpath
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.draft.draft import TicketDraft
from hscaffold.model.module.ticket.draft.exception import SEInvalidTicketDraftException
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import (
    SETicketAgentAnswerInvalid,
    SETicketCheckFailed,
    SETicketItemUnknown,
    SETicketUnspecified,
)
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.opening.check.check import TicketCheck
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.progress.progress import TicketProgressFile


class TicketOpening(TicketFlow):
    """The flow of ``hscaffold ticket open``: the page of a ticket, written from its roadmap row (UC-F5-01).

    Attributes:
        FILE_NAME (ClassVar[str]): The page of the ticket, in its folder.
        REJECTED_NAME (ClassVar[str]): The page that failed its check, in the ticket's folder.
        TEMP_NAME (ClassVar[str]): The file a page is written to before it replaces ``FILE_NAME``.
        PAGE_TEMPLATE (ClassVar[str]): The template of the page, in ``conf/templates/ticket``.
        TEMPLATE_OWNER (ClassVar[str]): The folder of the templates below ``conf/templates``.
        PROMPT_FILE (ClassVar[str]): The prompt of the ticket-writer, in ``conf/templates/ticket``.
        NONE (ClassVar[str]): The text of an empty part of the page.
        NO_SPECS (ClassVar[str]): The assumption recorded when the specs module is off.
        SECTION_LINK (ClassVar[str]): What a link of the sections holds.
        adapter (Optional[AiToolAdapter]): The adapter of the agent, or ``None`` for the configured tool.
        icons (DocumentIcons): The document icon list, filled into the page.
        text_file (TextFile): The reader and writer of the pages.
        logger (Logger): The logger of the flow.

    Notes:
        - The order is: the ID, the configuration, the row, a sound page already there, the items, the agent, the
          draft, the page, its check, then the files.
        - **Nothing is written before the check**, but a page that fails it, kept as ``TICKET.md.rejected``.
        - **No ticket text is logged**, only the ID, paths and counts.
    """

    FILE_NAME: ClassVar[str] = "TICKET.md"
    REJECTED_NAME: ClassVar[str] = "TICKET.md.rejected"
    TEMP_NAME: ClassVar[str] = "TICKET.md.tmp"
    PAGE_TEMPLATE: ClassVar[str] = "ticket.md"
    PROMPT_FILE: ClassVar[str] = "ticket-writer.md"
    TEMPLATE_OWNER: ClassVar[str] = "ticket"
    NONE: ClassVar[str] = "none"
    NO_SPECS: ClassVar[str] = "The specs module is off, so the ticket links its roadmap row only."
    SECTION_LINK: ClassVar[str] = "]("

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        icons: Optional[DocumentIcons] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter of the agent, the first configured tool when ``None``.
            icons (Optional[DocumentIcons]): The icon list to use, the shipped one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.icons = icons if icons else DocumentIcons()
        self.text_file = TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _link(self, target: Path, folder: Path) -> str:
        """Write the link of a file, relative to the ticket's folder.

        Args:
            target (Path): The file to link.
            folder (Path): The ticket's folder.

        Returns:
            str: The relative path, written with ``/``.
        """
        return Path(relpath(target, folder)).as_posix()

    def _items(self, row: RoadmapTicketRow, specs: Path, folder: Path) -> Dict[str, str]:
        """Find the items the row cites, each with its link.

        Args:
            row (RoadmapTicketRow): The roadmap row.
            specs (Path): The specifications folder.
            folder (Path): The ticket's folder.

        Returns:
            Dict[str, str]: Each cited ID with the link of its page.

        Raises:
            SETicketItemUnknown: When an item has no page.
        """
        check = TicketCheck(specs)
        cited = check.cited(row.delivers + "\n" + row.done_when)
        absent = check.missing(cited)
        if absent:
            self.logger.error("%d items of %s have no page.", len(absent), row.id)
            raise SETicketItemUnknown(
                f"No specification page holds {', '.join(absent)}.",
                "Write the page of each item, or correct the roadmap row.",
            )
        items: Dict[str, str] = {}
        for item in cited:
            page = check.page(item)
            if page is not None:
                items[item] = self._link(page, folder)
        self.logger.debug("%s cites %d items.", row.id, len(items))
        return items

    def _values(self, row: RoadmapTicketRow, items: Dict[str, str]) -> Dict[str, str]:
        """Give the placeholders of the ticket-writer's prompt.

        Args:
            row (RoadmapTicketRow): The roadmap row.
            items (Dict[str, str]): Each item with its link.

        Returns:
            Dict[str, str]: The value of each placeholder.
        """
        listed = "\n".join(f"- {item}: {link}" for item, link in items.items())
        folder = self.folder(row.id)
        specs = self._link(self.root.joinpath(*self.SPECS_FOLDER.split("/")), folder)
        self.logger.debug("Built the prompt values of %s.", row.id)
        return {
            "ticket": row.id,
            "title": row.title,
            "delivers": row.delivers,
            "where": row.where,
            "done-when": row.done_when,
            "items": listed if listed else "none",
            "specs-folder": specs,
        }

    def _draft(self, answer: Dict[str, JsonValue], ticket_id: str) -> TicketDraft:
        """Validate the answer of the agent.

        Args:
            answer (Dict[str, JsonValue]): The JSON object the agent answered.
            ticket_id (str): The ticket.

        Returns:
            TicketDraft: The draft.

        Raises:
            SETicketAgentAnswerInvalid: When the draft is refused.

        Notes:
            - A list of criteria is written as one bullet per criterion.
        """
        data = dict(answer)
        criteria = data.get("criteria")
        if isinstance(criteria, list) and all(isinstance(item, str) for item in criteria):
            data["criteria"] = "\n".join(f"- {item}" for item in criteria)
        try:
            return TicketDraft.model_validate(data)
        except SEInvalidTicketDraftException as error:
            self.logger.error("The draft of %s is refused: %s.", ticket_id, type(error).__name__)
            raise SETicketAgentAnswerInvalid(
                f"The draft of {ticket_id} is refused: {error.cause}", error.action
            ) from error
        except ValidationError as error:
            first = error.errors()[0]
            field = ".".join(str(part) for part in first["loc"]) or "answer"
            self.logger.error("The draft of %s is refused in the field %s.", ticket_id, field)
            raise SETicketAgentAnswerInvalid(
                f"The draft of {ticket_id} is refused in the field {field}: {first['msg']}.",
                "Run the command again.",
            ) from error

    def _replace(self, folder: Path, text: str) -> None:
        """Write the page so that ``TICKET.md`` is never half written, keeping an unsound page as rejected.

        Args:
            folder (Path): The ticket's folder.
            text (str): The sound page.
        """
        path = folder / self.FILE_NAME
        if path.exists():
            old = self.text_file.read(path)
            self.text_file.write(folder / self.REJECTED_NAME, old)
            self.logger.warning("Kept the unsound %s as %s.", self.FILE_NAME, self.REJECTED_NAME)
        temp = folder / self.TEMP_NAME
        self.text_file.write(temp, text)
        temp.replace(path)
        self.logger.info("Wrote %s.", path)

    def _done(self, ticket_id: str, folder: Path) -> ExitCode:
        """Print the path of the page and the next command.

        Args:
            ticket_id (str): The ticket.
            folder (Path): The ticket's folder.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.
        """
        self.logger.debug("Opened %s.", ticket_id)
        self.console.write(self.relative(folder / self.FILE_NAME))
        self.console.write(f"hscaffold ticket plan {ticket_id}")
        return ExitCode.SUCCESS

    def _sound(self, folder: Path, check: TicketCheck, config: HarnessConfig) -> bool:
        """Tell whether the page already there passes its check.

        Args:
            folder (Path): The ticket's folder.
            check (TicketCheck): The check.
            config (HarnessConfig): The configuration.

        Returns:
            bool: ``True`` when ``TICKET.md`` exists and has no problem.
        """
        path = folder / self.FILE_NAME
        if not path.exists():
            return False
        problems = check.problems(self.text_file.read(path), folder, config.modules.specs)
        self.logger.debug("The page already there has %d problems.", len(problems))
        return not problems

    async def _ask(self, config: HarnessConfig, row: RoadmapTicketRow, items: Dict[str, str]) -> TicketDraft:
        """Ask the ticket-writer for the draft.

        Args:
            config (HarnessConfig): The configuration.
            row (RoadmapTicketRow): The roadmap row.
            items (Dict[str, str]): Each item with its link.

        Returns:
            TicketDraft: The validated draft.
        """
        self.logger.debug("Asking the ticket-writer for %s.", row.id)
        agent = TicketAgent(self.root, self.adapter)
        answer = await agent.ask(config, AgentKind.TICKET_WRITER, row.id, self.prompt_path(), self._values(row, items))
        return self._draft(answer, row.id)

    ############################
    # Publicly Exposed Methods #
    ############################

    def prompt_path(self) -> Path:
        """Give the prompt of the ticket-writer.

        Returns:
            Path: The prompt file.
        """
        return AppConfigFile().templates(self.TEMPLATE_OWNER) / self.PROMPT_FILE

    def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str:
        """Write the page of a ticket.

        Args:
            row (RoadmapTicketRow): The roadmap row of the ticket.
            roadmap_link (str): The link of the row's sprint, relative to the ticket's folder.
            items (Dict[str, str]): Each specification item with its link, relative to the ticket's folder.
            draft (TicketDraft): The prose the ticket-writer answered.

        Returns:
            str: The page, its sections in order.
        """
        specifications: List[str] = [f"- [{item}]({link})" for item, link in items.items()]
        if draft.sections:
            specifications.append(draft.sections)
        values = {
            "ticket": row.id,
            "title": row.title,
            "phase": row.phase_title,
            "phase-link": roadmap_link,
            "sprint": row.sprint,
            "epic": row.epic if row.epic else self.NONE,
            "where": row.where,
            "prerequisites": ", ".join(row.prerequisites) if row.prerequisites else self.NONE,
            "delivers": draft.delivers,
            "specifications": "\n".join(specifications) if specifications else self.NONE,
            "criteria": f"- {row.done_when}\n{draft.criteria}",
            "out-of-scope": draft.out_of_scope if draft.out_of_scope else self.NONE,
        }
        self.logger.debug("Rendering the page of %s with %d items.", row.id, len(items))
        template = AppConfigFile().templates(self.TEMPLATE_OWNER) / self.PAGE_TEMPLATE
        return self.icons.fill(TemplateRenderer().fill(template, values))

    async def open_ticket(self, ticket_id: str) -> ExitCode:
        """Write the ``TICKET.md`` of a roadmap ticket.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``, after printing the path of the page and the next command.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketUnknown: When the roadmap has no row for the ticket.
            SETicketRoadmapUnreadable: When the roadmap cannot be read.
            SETicketItemUnknown: When an item of the row has no page.
            SETicketUnspecified: When nothing in the specifications settles the ticket.
            SETicketAgentAnswerInvalid: When the draft is refused.
            SETicketCheckFailed: When the page fails its check.
        """
        identifier = self.ticket_id(ticket_id)
        config = self.harness()
        row = Roadmap(self.root).find(identifier)
        folder = self.folder(identifier)
        specs = self.root.joinpath(*self.SPECS_FOLDER.split("/"))
        with_specs = config.modules.specs
        check = TicketCheck(specs)
        if self._sound(folder, check, config):
            self.logger.info("%s has a sound page already.", identifier)
            return self._done(identifier, folder)
        items = self._items(row, specs, folder) if with_specs else {}
        draft = await self._ask(config, row, items)
        if not with_specs:
            draft = draft.model_copy(update={"sections": ""})
        elif not items and self.SECTION_LINK not in draft.sections:
            self.logger.error("Nothing in the specifications settles %s.", identifier)
            raise SETicketUnspecified(
                f"The row of {identifier} names no item and the draft links no specification section.",
                "Name the items in the roadmap row, then open the ticket again.",
            )
        roadmap_link = self._link(self.root / row.phase_page, folder) + "#" + row.sprint.lower()
        text = self.render(row, roadmap_link, items, draft)
        problems = check.problems(text, folder, with_specs)
        if problems:
            self.text_file.write(folder / self.REJECTED_NAME, text)
            self.logger.error("The page of %s fails its check with %d problems.", identifier, len(problems))
            raise SETicketCheckFailed(
                f"The page of {identifier} fails its check: {' '.join(problems)}",
                f"Read {self.REJECTED_NAME} in {self.relative(folder)}, then open the ticket again.",
            )
        self._replace(folder, text)
        progress = TicketProgressFile(folder)
        progress.create()
        progress.add_assumptions([*draft.assumptions, *([] if with_specs else [self.NO_SPECS])])
        return self._done(identifier, folder)
