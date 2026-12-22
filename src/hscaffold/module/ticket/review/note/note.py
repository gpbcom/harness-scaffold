from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.document.icon.icon import DocumentIcons


class ReviewNoteFile:
    """The short ``REVIEW.md`` a review writes for the person (UC-F5-06).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file.
        TEMPLATE_OWNER (ClassVar[Tuple[str, ...]]): The folders of the template below ``conf/templates``.
        TEMPLATE_FILE (ClassVar[str]): The template, in ``conf/templates/ticket/review``.
        NONE (ClassVar[str]): The text of an empty follow-up list.
        path (Path): The file.
        text_file (TextFile): The reader and writer of the text.
        icons (DocumentIcons): The document icon list.
        logger (Logger): The logger of the file.

    Notes:
        - **No finding text is logged**, only paths and counts.
    """

    FILE_NAME: ClassVar[str] = "REVIEW.md"
    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review")
    TEMPLATE_FILE: ClassVar[str] = "note.md"
    NONE: ClassVar[str] = "None."

    def __init__(
        self,
        folder: Path,
        text_file: Optional[TextFile] = None,
        icons: Optional[DocumentIcons] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the note file of a ticket.

        Args:
            folder (Path): The folder of the ticket.
            text_file (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            icons (Optional[DocumentIcons]): The icon list to use, the shipped one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.path = folder / self.FILE_NAME
        self.text_file = text_file if text_file else TextFile()
        self.icons = icons if icons else DocumentIcons()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _template(self) -> Path:
        """Find the template in ``conf/templates/ticket/review``.

        Returns:
            Path: The absolute path of the template.
        """
        return AppConfigFile().templates(*self.TEMPLATE_OWNER) / self.TEMPLATE_FILE

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self, record: ReviewRecord) -> str:
        """Fill the template with a record.

        Args:
            record (ReviewRecord): The record to describe.

        Returns:
            str: The text of the note.
        """
        follow_ups = [finding.text.strip() for finding in record.follow_ups]
        values = {
            "ticket": record.ticket,
            "mode": record.mode.value,
            "rounds": str(record.rounds),
            "follow-ups": "\n".join(f"- {text}" for text in follow_ups) if follow_ups else self.NONE,
        }
        self.logger.debug("Rendering the note of %s with %d follow-ups.", record.ticket, len(follow_ups))
        return self.icons.fill(TemplateRenderer().fill(self._template(), values))

    def write(self, record: ReviewRecord) -> None:
        """Write the note beside the ticket's other documents.

        Args:
            record (ReviewRecord): The record to describe.
        """
        self.text_file.write(self.path, self.render(record))
        self.logger.info("Wrote the review note of %s.", record.ticket)
