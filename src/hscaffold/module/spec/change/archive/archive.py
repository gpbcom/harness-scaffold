from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.change.enums import SpecChangeState
from hscaffold.module.spec.change.exception import SESpecChangeNotMerged, SESpecChangeProposalExists
from hscaffold.module.spec.change.flow import SpecChangeFlow


class SpecChangeArchive(SpecChangeFlow):
    """The archive of a merged change proposal, the flow behind ``hscaffold spec change archive``.

    Attributes:
        text_file (TextFile): The writer of the archive.
        logger (Logger): Logger instance.

    Notes:
        - The archive is written first and the proposal removed after, so a run that stopped in between is finished
          by the next one.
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
        self.text_file = TextFile()

    ############################
    # Publicly Exposed Methods #
    ############################

    def archive(self, ticket: str) -> ExitCode:
        """Move a merged proposal to its archive, with the state ``archived``.

        Args:
            ticket (str): The ticket of the proposal.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SESpecChangeFormatOff: When the project does not use the delta format.
            SESpecChangeTicketInvalid: When the ticket is not of the form ``T<phase>.<nn>``.
            SESpecChangeProposalMissing: When there is no proposal.
            SESpecChangeNotMerged: When the proposal is not merged.
            SESpecChangeProposalExists: When the archive exists with another text.
        """
        self._change_config(ticket)
        proposal = self._read_proposal(ticket)
        if proposal.state != SpecChangeState.MERGED:
            self.logger.error("The proposal of %s is %s.", ticket, proposal.state.value)
            raise SESpecChangeNotMerged(
                f"The proposal of {ticket} is {proposal.state.value}, not merged.",
                "Merge it before archiving it.",
            )
        path = self.proposal_path(ticket)
        target = self.archive_path(ticket)
        text = self.proposals.with_state(self.text_file.read(path), SpecChangeState.ARCHIVED)
        if target.exists() and self.text_file.read(target) != self.text_file.normalise(text):
            self.logger.error("The archive %s holds another text.", target)
            raise SESpecChangeProposalExists(
                f"The archive of {ticket} exists with another text: {target.relative_to(self.root).as_posix()}.",
                "Check it, then remove one of the two files.",
            )
        self.text_file.replace_text(target, text)
        self.text_file.remove(path)
        self.console.write(target.relative_to(self.root).as_posix())
        self.logger.info("Archived the proposal of %s.", ticket)
        return ExitCode.SUCCESS
