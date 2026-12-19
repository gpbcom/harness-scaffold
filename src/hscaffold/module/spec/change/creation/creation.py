from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.change.exception import SESpecChangeProposalExists
from hscaffold.module.spec.change.flow import SpecChangeFlow
from hscaffold.module.spec.change.page.page import SpecChangePage
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap


class SpecChangeCreation(SpecChangeFlow):
    """The creation of a change proposal with the digest of every living page, behind ``hscaffold spec change new``.

    Attributes:
        pages (SpecChangePage): The operations on the text of a page.
        text_file (TextFile): The writer of the proposal.
        logger (Logger): Logger instance.

    Notes:
        - **Every refusal comes before anything is written.**
        - It asks nothing, as ``spec new`` does.
    """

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
        self.pages = SpecChangePage()
        self.text_file = TextFile()

    ############################
    # Publicly Exposed Methods #
    ############################

    def new(self, ticket: str) -> ExitCode:
        """Write the open proposal of a ticket.

        Args:
            ticket (str): The ticket of the roadmap.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SESpecChangeFormatOff: When the project does not use the delta format.
            SESpecChangeTicketInvalid: When the ticket is not of the form ``T<phase>.<nn>``.
            SETicketUnknown: When the roadmap has no such ticket.
            SESpecChangeProposalExists: When a proposal or an archive exists for the ticket.
        """
        self._change_config(ticket)
        Roadmap(self.root).find(ticket)
        path = self.proposal_path(ticket)
        for existing in (path, self.archive_path(ticket)):
            if existing.exists():
                self.logger.error("A proposal exists at %s.", existing)
                raise SESpecChangeProposalExists(
                    f"A proposal exists for {ticket}: {existing.relative_to(self.root).as_posix()}.",
                    "Edit it, or archive it, instead of writing a new one.",
                )
        tree = SpecCheck(self.roots, folder=self.folder, console=self.console).read()
        digests: Dict[str, str] = {}
        for document in tree.pages():
            spec_id = tree.id_of(document)
            if spec_id is not None:
                digests[spec_id] = self.pages.digest(document)
        self.text_file.replace_text(path, self.proposals.new_text(ticket, digests))
        self.console.write(path.relative_to(self.root).as_posix())
        self.logger.info("Wrote the proposal of %s with %d base rows.", ticket, len(digests))
        return ExitCode.SUCCESS
