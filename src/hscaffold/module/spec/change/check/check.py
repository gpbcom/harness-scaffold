from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.change.contradiction.contradiction import SpecChangeContradiction
from hscaffold.model.module.spec.change.enums import SpecChangeState
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.model.module.spec.change.text.text import SpecChangeText
from hscaffold.module.spec.change.contradiction.search import SpecChangeContradictionSearch
from hscaffold.module.spec.change.exception import SESpecChangeNotOpen
from hscaffold.module.spec.change.flow import SpecChangeFlow
from hscaffold.module.spec.change.plan.plan import SpecChangePlan
from hscaffold.module.spec.change.tree.tree import SpecChangeTree
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.tree.tree import SpecTree


class SpecChangeCheck(SpecChangeFlow):
    """The check of a change proposal as if it were merged, the flow behind ``hscaffold spec change check``.

    Attributes:
        WARNING_LABEL (ClassVar[str]): The start of the line of a contradiction.
        INDENT (ClassVar[str]): The indent of the lines that follow the first one of a contradiction.
        proposal (Optional[SpecChangeProposal]): The proposal read by the last ``judge``.
        tree (Optional[SpecTree]): The living pages read by the last ``judge``.
        texts (List[SpecChangeText]): The new text of each file the merge would write, with its absolute path.
        search (SpecChangeContradictionSearch): The search for contradictions.
        logger (Logger): Logger instance.

    Notes:
        - **It writes no file and changes nothing.**
        - A contradiction is printed, asks for no answer and never changes the result.
    """

    WARNING_LABEL: ClassVar[str] = "WARN  contradiction"
    INDENT: ClassVar[str] = "      "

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
        self.proposal: Optional[SpecChangeProposal] = None
        self.tree: Optional[SpecTree] = None
        self.texts: List[SpecChangeText] = []
        self.search = SpecChangeContradictionSearch()

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_contradiction(self, contradiction: SpecChangeContradiction) -> None:
        """Print the three lines of one contradiction.

        Args:
            contradiction (SpecChangeContradiction): The contradiction.
        """
        self.console.write(f"{self.WARNING_LABEL}  {contradiction.page}:{contradiction.line}  {contradiction.finding}")
        options = "; ".join(
            f"{number} (recommended) {text}" if number == 1 else f"{number} {text}"
            for number, text in enumerate(contradiction.options, start=1)
        )
        self.console.write(f"{self.INDENT}Options: {options}.")
        self.console.write(f"{self.INDENT}Nothing was changed.")
        self.logger.debug("Printed a contradiction on %s.", contradiction.page)

    ############################
    # Publicly Exposed Methods #
    ############################

    def judge(self, ticket: str) -> bool:
        """Check a proposal as if it were merged and print the result.

        Args:
            ticket (str): The ticket of the proposal.

        Returns:
            bool: ``True`` when there is neither a problem nor a finding, contradictions never counting.

        Raises:
            SESpecChangeFormatOff: When the project does not use the delta format.
            SESpecChangeTicketInvalid: When the ticket is not of the form ``T<phase>.<nn>``.
            SESpecChangeProposalMissing: When there is no proposal.
            SESpecChangeProposalInvalid: When the proposal is refused.
            SESpecChangeNotOpen: When the proposal is not open.
        """
        config = self._change_config(ticket)
        proposal = self._read_proposal(ticket)
        self.proposal = proposal
        if proposal.state != SpecChangeState.OPEN:
            self.logger.error("The proposal of %s is %s.", ticket, proposal.state.value)
            raise SESpecChangeNotOpen(
                f"The proposal of {ticket} is {proposal.state.value}, not open.",
                "Check an open proposal, or write a new one.",
            )
        checker = SpecCheck(self.roots, folder=self.folder, console=self.console)
        living = checker.read()
        self.tree = living
        plan = SpecChangePlan(self.roots, self.folder)
        path = self.proposal_path(ticket).relative_to(self.root).as_posix()
        problems = plan.problems(proposal, living)
        for problem in problems:
            self.console.write(f"FAIL  {path}  {problem}")
        if problems:
            self.logger.info("The proposal of %s has %d problems.", ticket, len(problems))
            return False
        self.texts = plan.texts(proposal, living)
        merged = SpecChangeTree(self.root / self.folder, {item.path: item.text for item in self.texts})
        for text_path in merged.paths():
            merged.add(text_path)
        found = checker.findings(merged, config)
        kinds = {kind.code for kind in map(merged.kind_of, merged.pages()) if kind is not None}
        checker.write_report(len(merged.pages()), len(kinds), found)
        changed: List[Path] = []
        for item in list(proposal.added) + list(proposal.modified):
            changed.extend(document.path for document in merged.holders(item.id))
        contradictions = self.search.search(merged, changed)
        for contradiction in contradictions:
            self._write_contradiction(contradiction)
        self.logger.info(
            "Checked the proposal of %s: %d findings, %d contradictions.", ticket, len(found), len(contradictions)
        )
        return not found

    def check(self, ticket: str) -> ExitCode:
        """Check a proposal as if it were merged, and write no file.

        Args:
            ticket (str): The ticket of the proposal.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` when ``judge`` is true, else ``ExitCode.FAILURE``.
        """
        return ExitCode.SUCCESS if self.judge(ticket) else ExitCode.FAILURE
