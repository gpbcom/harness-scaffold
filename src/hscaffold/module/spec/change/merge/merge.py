from __future__ import annotations

# Standard library imports
from datetime import UTC, date, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.lock.id.lock import IdAllocationLock
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.change.enums import SpecChangeState
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.module.spec.change.archive.archive import SpecChangeArchive
from hscaffold.module.spec.change.check.check import SpecChangeCheck
from hscaffold.module.spec.change.flow import SpecChangeFlow
from hscaffold.module.spec.change.merge.preview.preview import SpecChangePreview
from hscaffold.module.spec.change.page.page import SpecChangePage
from hscaffold.module.spec.change.plan.plan import SpecChangePlan
from hscaffold.module.spec.check.check import SpecCheck


class SpecChangeMerge(SpecChangeFlow):
    """The merge of a change proposal into the living pages, the flow behind ``hscaffold spec change merge``.

    Attributes:
        YES_OPTION (ClassVar[str]): The option that answers the confirmation without a terminal.
        BOTH_QUESTION (ClassVar[str]): The question that offers to show both versions of a stale page.
        MERGE_QUESTION (ClassVar[str]): The confirmation of the merge.
        STALE_LINE (ClassVar[str]): The line that names a stale page and its digest.
        STALE_ADVICE (ClassVar[str]): The line that says how to go on after a stale page.
        LIVING_TITLE (ClassVar[str]): The heading of the living body of a stale page.
        PROPOSED_TITLE (ClassVar[str]): The heading of the proposal's text of a stale page.
        DECLINED (ClassVar[str]): The sentence printed when the person declines.
        UNATTENDED (ClassVar[str]): The sentence printed when there is nobody to confirm.
        CHANGED_LINE (ClassVar[str]): The line that names a file that changed under the lock.
        ARCHIVE_ADVICE (ClassVar[str]): The line printed when the check fails after the write.
        assume_yes (bool): Whether the confirmation is skipped.
        dry_run (bool): Whether the merge stops after the preview.
        text_file (TextFile): The writer of the files.
        page (SpecChangePage): The reader of the bodies of the pages.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written without the person's approval, and the write is all or none** (BR-F3-08).
        - The ID lock is taken after the confirmation, never before the question, and always released.
    """

    YES_OPTION: ClassVar[str] = "--yes"
    BOTH_QUESTION: ClassVar[str] = "Show both versions?"
    MERGE_QUESTION: ClassVar[str] = "Merge these changes into the living pages?"
    STALE_LINE: ClassVar[str] = "FAIL  {page}  changed since the proposal was written. Its digest is now {digest}."
    STALE_ADVICE: ClassVar[str] = (
        "Nothing written. Take the living change into the proposal, "
        "then set the base row of that ID to the digest printed."
    )
    LIVING_TITLE: ClassVar[str] = "Living page {page}:"
    PROPOSED_TITLE: ClassVar[str] = "Proposal's text of {spec_id}:"
    DECLINED: ClassVar[str] = "Nothing written."
    UNATTENDED: ClassVar[str] = "Nothing written: no terminal to confirm. Run the merge again with --yes to write."
    CHANGED_LINE: ClassVar[str] = "FAIL  {path}  changed since the preview. Nothing written."
    ARCHIVE_ADVICE: ClassVar[str] = (
        "The proposal stays merged: fix the findings, then run hscaffold spec change archive."
    )

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        assume_yes: bool = False,
        dry_run: bool = False,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            assume_yes (bool): Whether to skip the confirmation.
            dry_run (bool): Whether to stop after the preview.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.assume_yes = assume_yes
        self.dry_run = dry_run
        self.text_file = TextFile()
        self.page = SpecChangePage()

    ############################
    # Internal Helpers Methods #
    ############################

    def _stale(self, proposal: SpecChangeProposal, checker: SpecChangeCheck) -> bool:
        """Print the stale pages and, on a terminal, offer both versions.

        Args:
            proposal (SpecChangeProposal): The proposal.
            checker (SpecChangeCheck): The check that read the living pages.

        Returns:
            bool: ``True`` when a page is stale, and then nothing is to be written.
        """
        living = checker.tree
        if living is None:
            return False
        stale = SpecChangePlan(self.roots, self.folder).stale(proposal, living)
        if not stale:
            return False
        for _, relative, digest in stale:
            self.console.write(self.STALE_LINE.format(page=f"{self.folder}/{relative}", digest=digest))
        if not self.assume_yes:
            match ConfirmPrompt(self.console, self.BOTH_QUESTION, self.YES_OPTION, default=True).ask():
                case ConfirmAnswer.YES:
                    proposed = {item.id: item.text for item in proposal.modified}
                    for spec_id, relative, _ in stale:
                        holders = living.holders(spec_id)
                        self.console.text(self.LIVING_TITLE.format(page=f"{self.folder}/{relative}"))
                        self.console.write(self.page.body(holders[0]))
                        if spec_id in proposed:
                            self.console.text(self.PROPOSED_TITLE.format(spec_id=spec_id))
                            self.console.write(proposed[spec_id])
                case _:
                    self.logger.debug("Both versions were not shown.")
        self.console.line(LineKind.INFORMATION, self.STALE_ADVICE)
        self.logger.info("Refused the merge: %d stale pages.", len(stale))
        return True

    def _differing(self, previewed: Dict[Path, str], current: Dict[Path, str]) -> List[str]:
        """List the files whose text is not the previewed one.

        Args:
            previewed (Dict[Path, str]): The texts of the preview.
            current (Dict[Path, str]): The texts computed again.

        Returns:
            List[str]: The paths relative to the project root, sorted.
        """
        paths = {path for path in set(previewed) | set(current) if previewed.get(path) != current.get(path)}
        self.logger.debug("Compared the texts: %d differ.", len(paths))
        return sorted(path.relative_to(self.root).as_posix() for path in paths)

    def _write(self, ticket: str, proposal: SpecChangeProposal, previewed: Dict[Path, str]) -> bool:
        """Write every text and the merged proposal under the ID lock, when nothing changed since the preview.

        Args:
            ticket (str): The ticket of the proposal.
            proposal (SpecChangeProposal): The proposal.
            previewed (Dict[Path, str]): The texts of the preview.

        Returns:
            bool: ``True`` when everything was written, ``False`` when a file changed since the preview.
        """
        lock = IdAllocationLock(self.root / self.folder)
        lock.acquire()
        try:
            living = SpecCheck(self.roots, folder=self.folder, console=self.console).read()
            planned = SpecChangePlan(self.roots, self.folder).texts(proposal, living)
            current = {item.path: item.text for item in planned}
            differing = self._differing(previewed, current)
            if differing:
                for name in differing:
                    self.console.write(self.CHANGED_LINE.format(path=name))
                self.logger.warning("Wrote nothing: %d files changed since the preview.", len(differing))
                return False
            path = self.proposal_path(ticket)
            merged_at: date = datetime.now(UTC).date()
            texts = dict(current)
            texts[path] = self.proposals.with_state(self.text_file.read(path), SpecChangeState.MERGED, merged_at)
            self.text_file.replace_all(texts)
            self.logger.info("Wrote %d files: %s.", len(texts), ", ".join(self._relative(texts)))
            return True
        finally:
            lock.release()

    def _relative(self, texts: Dict[Path, str]) -> List[str]:
        """Name the files of a set of texts.

        Args:
            texts (Dict[Path, str]): The texts by absolute path.

        Returns:
            List[str]: The paths relative to the project root.
        """
        return [path.relative_to(self.root).as_posix() for path in texts]

    def _confirmed(self) -> Optional[ExitCode]:
        """Ask for the confirmation, unless ``assume_yes``.

        Returns:
            Optional[ExitCode]: ``None`` to go on, else the code to end with.
        """
        if self.assume_yes:
            self.logger.debug("The confirmation is skipped.")
            return None
        match ConfirmPrompt(self.console, self.MERGE_QUESTION, self.YES_OPTION, default=False).ask():
            case ConfirmAnswer.YES:
                return None
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, self.DECLINED)
                return ExitCode.SUCCESS
            case _:
                self.console.line(LineKind.WARNING, self.UNATTENDED)
                return ExitCode.FAILURE

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(self, ticket: str) -> ExitCode:
        """Merge an open proposal into the living pages, then check and archive it.

        Args:
            ticket (str): The ticket of the proposal.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` when merged and archived, declined or run dry, else ``ExitCode.FAILURE``.

        Raises:
            SESpecChangeFormatOff: When the project does not use the delta format.
            SESpecChangeTicketInvalid: When the ticket is not of the form ``T<phase>.<nn>``.
            SESpecChangeProposalMissing: When there is no proposal.
            SESpecChangeNotOpen: When the proposal is not open.
            SETextFileUnwritable: When a file cannot be written, after every file is back as it was.
        """
        self._change_config(ticket)
        checker = SpecChangeCheck(self.roots, self.folder, self.console)
        if not checker.judge(ticket) or checker.proposal is None or checker.tree is None:
            return ExitCode.FAILURE
        proposal = checker.proposal
        if self._stale(proposal, checker):
            return ExitCode.FAILURE
        plan = SpecChangePlan(self.roots, self.folder)
        SpecChangePreview(self.console).display(plan.changes(proposal, checker.texts, checker.tree))
        if self.dry_run:
            self.logger.info("Dry run of %s: nothing written.", ticket)
            return ExitCode.SUCCESS
        ended = self._confirmed()
        if ended is not None:
            return ended
        previewed = {item.path: item.text for item in checker.texts}
        if not self._write(ticket, proposal, previewed):
            return ExitCode.FAILURE
        if SpecCheck(self.roots, folder=self.folder, console=self.console).check() != ExitCode.SUCCESS:
            self.console.line(LineKind.WARNING, self.ARCHIVE_ADVICE)
            return ExitCode.FAILURE
        return SpecChangeArchive(self.roots, self.folder, self.console).archive(ticket)
