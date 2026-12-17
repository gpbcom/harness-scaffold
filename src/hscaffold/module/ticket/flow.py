from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import compile as compile_pattern
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.module.ticket.exception import SETicketConfigRefused, SETicketIdInvalid, SETicketModuleOff


class TicketFlow:
    """What every tickets command shares: the project root, its configuration and its paths.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, below the root.
        SPECS_FOLDER (ClassVar[str]): The folder of the specifications, below the root.
        ID_PATTERN (ClassVar[str]): The form of a ticket ID.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the flow.

    Notes:
        - **No ticket text is logged**, only paths, IDs and counts.
        - The folder of the tickets is a constant: ``tickets.folder`` is Proposed and no key holds it yet.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    SPECS_FOLDER: ClassVar[str] = "docs/specs"
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, ticket_id: str) -> Path:
        """Give the folder of a ticket.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            Path: ``<root>/docs/tickets/<ID>``.
        """
        return self.root.joinpath(*self.TICKETS_FOLDER.split("/"), ticket_id)

    def harness(self) -> HarnessConfig:
        """Load ``harness.yaml`` of the project.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SETicketConfigRefused: When the file is missing, unreadable, unparsable or invalid.
            SETicketModuleOff: When ``modules.tickets`` is false.
        """
        path = self.root / self.CONFIG_FILE
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SETicketConfigRefused(f"Cannot use {self.CONFIG_FILE}: {error.cause}", error.action) from error
        if not config.modules.tickets:
            self.logger.error("The tickets module is off.")
            raise SETicketModuleOff(
                "The tickets module is off.",
                f"Set modules.tickets to true in {self.CONFIG_FILE}.",
            )
        self.logger.debug("Loaded %s.", path)
        return config

    def relative(self, path: Path) -> str:
        """Write a path relative to the project root.

        Args:
            path (Path): A path below the root.

        Returns:
            str: The relative path, written with ``/``.
        """
        return path.relative_to(self.root).as_posix()

    def ticket_id(self, text: str) -> str:
        """Check a ticket ID.

        Args:
            text (str): The text given by the person.

        Returns:
            str: The ID, stripped.

        Raises:
            SETicketIdInvalid: When the text is not of the form ``T<phase>.<nn>``.
        """
        stripped = text.strip()
        if not compile_pattern(self.ID_PATTERN).fullmatch(stripped):
            self.logger.error("A ticket ID is not valid.")
            raise SETicketIdInvalid(
                "A ticket ID is not valid.",
                "Write it as T<phase>.<nn>, for example T5.06.",
            )
        self.logger.debug("Checked the ID %s.", stripped)
        return stripped
