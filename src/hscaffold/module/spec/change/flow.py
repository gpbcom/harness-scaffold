from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.spec.enums import SpecChangeFormat
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.module.spec.change.exception import (
    SESpecChangeFormatOff,
    SESpecChangeProposalMissing,
    SESpecChangeTicketInvalid,
)
from hscaffold.module.spec.change.proposal.file import SpecChangeProposalFile
from hscaffold.module.spec.flow import SpecFlow


class SpecChangeFlow(SpecFlow):
    """The base of the change flows: the opt-in to the delta format, the ticket and the files of a proposal.

    Attributes:
        CHANGE_KEY (ClassVar[str]): The key of ``harness.yaml`` that switches the delta format on.
        CHANGES_FOLDER (ClassVar[str]): The folder of the open proposals, relative to the project root.
        ARCHIVE_FOLDER (ClassVar[str]): The folder of the archived proposals, relative to the project root.
        SUFFIX (ClassVar[str]): The suffix of a proposal file.
        proposals (SpecChangeProposalFile): The reader of the proposal files.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is read or written before the opt-in but ``harness.yaml``.**
    """

    CHANGE_KEY: ClassVar[str] = "specs.change-format"
    CHANGES_FOLDER: ClassVar[str] = "docs/harness/changes"
    ARCHIVE_FOLDER: ClassVar[str] = "docs/harness/changes/archive"
    SUFFIX: ClassVar[str] = ".md"

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.proposals = SpecChangeProposalFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _change_config(self, ticket: str) -> HarnessConfig:
        """Read the configuration, check the opt-in, normalise the folder and check the form of the ticket.

        Args:
            ticket (str): The ticket as given.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SESpecChangeFormatOff: When ``specs.change-format`` is not ``delta``.
            SESpecChangeTicketInvalid: When the ticket is not of the form ``T<phase>.<nn>``.
        """
        config = self._spec_config()
        if config.specs is None or config.specs.change_format != SpecChangeFormat.DELTA:
            self.logger.error("The key %s is not delta.", self.CHANGE_KEY)
            raise SESpecChangeFormatOff(
                f"The key {self.CHANGE_KEY} is not {SpecChangeFormat.DELTA.value} in {self.CONFIG_FILE}.",
                f"Set {self.CHANGE_KEY} to {SpecChangeFormat.DELTA.value} in {self.CONFIG_FILE}.",
            )
        self.folder = self._normalised_folder(self.folder)
        if not re.fullmatch(SpecChangeProposal.TICKET_PATTERN, ticket):
            self.logger.error("The ticket %r is not usable.", ticket)
            raise SESpecChangeTicketInvalid(
                f"Invalid ticket: {ticket!r}.",
                "Give a ticket of the form T<phase>.<nn>, such as T2.13.",
            )
        self.logger.debug("Using the delta format for %s.", ticket)
        return config

    def _read_proposal(self, ticket: str) -> SpecChangeProposal:
        """Read the proposal of a ticket.

        Args:
            ticket (str): The ticket, already checked.

        Returns:
            SpecChangeProposal: The proposal.

        Raises:
            SESpecChangeProposalMissing: When the proposal file does not exist.
            SESpecChangeProposalInvalid: When the file is refused.
        """
        path = self.proposal_path(ticket)
        if not path.is_file():
            self.logger.error("There is no proposal at %s.", path)
            raise SESpecChangeProposalMissing(
                f"There is no proposal for {ticket}: {path} does not exist.",
                f"Write it with hscaffold spec change new {ticket}.",
            )
        return self.proposals.read(path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def proposal_path(self, ticket: str) -> Path:
        """Return the file of the open proposal of a ticket.

        Args:
            ticket (str): The ticket, as given.

        Returns:
            Path: The file, below the project root.
        """
        return self.root / self.CHANGES_FOLDER / f"{ticket}{self.SUFFIX}"

    def archive_path(self, ticket: str) -> Path:
        """Return the file of the archived proposal of a ticket.

        Args:
            ticket (str): The ticket, as given.

        Returns:
            Path: The file, below the project root.
        """
        return self.root / self.ARCHIVE_FOLDER / f"{ticket}{self.SUFFIX}"
