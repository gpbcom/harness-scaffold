from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.engine.managed.file.template.placeholder.placeholder import PlaceholderFile
from hscaffold.model.module.ticket.draft.draft import TicketDraft
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow


class TicketTemplate:
    """The page template of a ticket and the prompt of the ticket-writer, both shipped beside this file.

    Attributes:
        PAGE_FILE (ClassVar[str]): The page template, beside this file.
        PROMPT_FILE (ClassVar[str]): The prompt of the ticket-writer, beside this file.
        NONE (ClassVar[str]): The text of an empty part.
        placeholder (PlaceholderFile): The filler of the page.
        logger (Logger): The logger of the template.

    Notes:
        - **No ticket text is logged**, only the ID.
    """

    PAGE_FILE: ClassVar[str] = "ticket.md"
    PROMPT_FILE: ClassVar[str] = "ticket-writer.md"
    NONE: ClassVar[str] = "none"

    def __init__(self, placeholder: Optional[PlaceholderFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the template.

        Args:
            placeholder (Optional[PlaceholderFile]): The filler to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.placeholder = placeholder if placeholder else PlaceholderFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def prompt_path(self) -> Path:
        """Give the prompt of the ticket-writer.

        Returns:
            Path: The prompt file, beside this module.
        """
        return Path(__file__).resolve().with_name(self.PROMPT_FILE)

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
        return self.placeholder.fill(Path(__file__).resolve().with_name(self.PAGE_FILE), values)
