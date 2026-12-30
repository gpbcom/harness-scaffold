from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.done.pack.pack import DonePack
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.factory.factory import DoneGateFactory
from hscaffold.module.ticket.done.check.link.link import DocumentLinkCheck
from hscaffold.module.ticket.done.check.selection.selection import DoneSelection
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from hscaffold.module.ticket.done.check.tree.tree import DoneTree
from hscaffold.module.ticket.exception import SETicketPlanMissing
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.verdict.exception import SEVerdictFileUnreadable
from hscaffold.module.ticket.verdict.fingerprint.fingerprint import CodeFingerprint
from hscaffold.module.ticket.verdict.record.record import VerdictRecordBuilder
from hscaffold.module.ticket.verdict.verdict import VerdictFile


class DoneCheck(TicketFlow):
    """The flow of the done check of a ticket: its own changes merged onto the development branch, then checked.

    Attributes:
        EVIDENCE_FOLDER (ClassVar[str]): The folder of the evidence files, in the ticket's folder.
        MERGE_CHECK (ClassVar[str]): The name of the verdict of the merge onto the development branch.
        EVENT (ClassVar[str]): The event written to ``PROGRESS.md``.
        REUSED_EVENT (ClassVar[str]): The event written to ``PROGRESS.md`` when the verdict was reused.
        SLOT_FOLDER (ClassVar[str]): The folder of the heavy-work slots, below the common Git directory.
        packs (Optional[PackSet]): The pack set, or ``None`` for the default one.
        logger (Logger): The logger of the flow.

    Notes:
        - The order is: the ID, the configuration, the own files, the tree, the merge verdict, the checks of each
          pack, the documents, the verdict file, the event, then the report.
        - The verdict of the last passing run is reused while the code files and the commit the tree starts at are
          unchanged (BR-F5-07). Then no check runs, and only the documents are checked again.
        - The code files are the own files outside the ticket's folder.
        - **A failing check raises nothing**: it is a verdict of the report.
        - **The tree is removed whatever happens**, and the main checkout is never moved.
    """

    EVIDENCE_FOLDER: ClassVar[str] = "tests-evidences"
    MERGE_CHECK: ClassVar[str] = "onto-the-development-branch"
    EVENT: ClassVar[str] = "Done check: {passed} passed, {failed} failed, {skipped} not applicable"
    REUSED_EVENT: ClassVar[str] = (
        "Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable"
    )
    SLOT_FOLDER: ClassVar[str] = "hscaffold/slot"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root, the top of the main checkout.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            packs (Optional[PackSet]): The pack set, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.packs = packs
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _merge(self, tree: DoneTree, evidence: EvidenceFile) -> DoneVerdict:
        """Give the verdict of the merge onto the development branch.

        Args:
            tree (DoneTree): The built tree.
            evidence (EvidenceFile): The writer of the evidence files.

        Returns:
            DoneVerdict: Failed with one failure per conflicting file, not applicable when there is no base, else
                passed.
        """
        if tree.conflicts:
            self.logger.warning("The own files conflict in %d files.", len(tree.conflicts))
            failures = [DoneFailure(file=name, message=f"Conflicts with {tree.base}.") for name in tree.conflicts]
            return DoneVerdict(
                name=self.MERGE_CHECK,
                status=DoneStatus.FAILED,
                reason=f"The own files conflict with {tree.base}.",
                failures=failures,
            )
        if tree.base is None:
            self.logger.debug("The merge check does not apply.")
            evidence.write(self.MERGE_CHECK, [], None, tree.reason)
            return DoneVerdict(
                name=self.MERGE_CHECK,
                status=DoneStatus.NOT_APPLICABLE,
                reason=tree.reason,
                evidence=self.MERGE_CHECK,
            )
        self.logger.debug("The own files merge onto %s.", tree.base)
        evidence.write(self.MERGE_CHECK, [], None, tree.reason or f"The own files merge onto {tree.base}.")
        return DoneVerdict(
            name=self.MERGE_CHECK,
            status=DoneStatus.PASSED,
            reason=tree.reason,
            evidence=self.MERGE_CHECK,
        )

    def _skipped(self, pack: str) -> DoneVerdict:
        """Give the verdict of a pack that no changed path calls for.

        Args:
            pack (str): The ID of the pack.

        Returns:
            DoneVerdict: A not-applicable verdict named after the pack.
        """
        self.logger.debug("No changed path calls for the checks of %s.", pack)
        return DoneVerdict(
            name=pack,
            status=DoneStatus.NOT_APPLICABLE,
            reason=f"No changed path calls for the checks of {pack}.",
        )

    def _ordered(self, selected: List[DonePack], ran: List[DoneVerdict]) -> List[DoneVerdict]:
        """Put the verdicts of the gate in the order of the packs.

        Args:
            selected (List[DonePack]): The steps of each pack.
            ran (List[DoneVerdict]): The verdicts of the gate, one per step, in order.

        Returns:
            List[DoneVerdict]: The verdicts, with one not-applicable verdict for each pack with no step.
        """
        verdicts: List[DoneVerdict] = []
        position = 0
        for item in selected:
            if not item.steps:
                verdicts.append(self._skipped(item.pack))
                continue
            verdicts.extend(ran[position : position + len(item.steps)])
            position += len(item.steps)
        self.logger.debug("Ordered %d verdicts by pack.", len(verdicts))
        return verdicts

    def _count(self, verdicts: Sequence[DoneVerdict], status: DoneStatus) -> int:
        """Count the verdicts of a status.

        Args:
            verdicts (Sequence[DoneVerdict]): The verdicts.
            status (DoneStatus): The status.

        Returns:
            int: The number of verdicts with this status.
        """
        return len([verdict for verdict in verdicts if verdict.status == status])

    def _reusable(self, file: VerdictFile, code: str, files: Sequence[str], commit: str) -> Optional[VerdictRecord]:
        """Give the record of the last run when its verdict can be reused.

        Args:
            file (VerdictFile): The verdict file of the ticket.
            code (str): The fingerprint of the code files as they are now.
            files (Sequence[str]): The code files.
            commit (str): The commit the built tree starts at.

        Returns:
            Optional[VerdictRecord]: The record when it passed on the same code, files and commit, else ``None``.
        """
        if not file.exists():
            self.logger.debug("No reuse: there is no previous verdict.")
            return None
        try:
            record = file.read()
        except SEVerdictFileUnreadable as error:
            self.logger.warning("No reuse: the previous verdict cannot be read (%s).", type(error).__name__)
            return None
        if not record.passed or (record.code, record.files, record.base_commit) != (code, list(files), commit):
            self.logger.debug("No reuse: the last run failed, or the code or its starting commit changed.")
            return None
        self.logger.debug("The last run passed on the same code, so its verdict can be reused.")
        return record

    def _rewritten(self, previous: VerdictRecord, documents: Optional[DoneVerdict], passed: bool) -> VerdictRecord:
        """Give the record of a reused run: the previous one with the documents check replaced.

        Args:
            previous (VerdictRecord): The record reused.
            documents (Optional[DoneVerdict]): The verdict of the documents, ``None`` when there is no document.
            passed (bool): Whether the report passed.

        Returns:
            VerdictRecord: The record, every other check, the code, the files and the commit unchanged.
        """
        checks = [check for check in previous.checks if check.name != DocumentLinkCheck.NAME]
        if documents is not None:
            checks.append(VerdictRecordBuilder().check(documents, [], None))
        self.logger.debug("Kept the reused verdict with %d checks.", len(checks))
        return VerdictRecord(
            ticket=previous.ticket,
            passed=passed,
            checks=checks,
            code=previous.code,
            files=previous.files,
            base_commit=previous.base_commit,
        )

    async def _common(self) -> Path:
        """Give the common Git directory, shared by every run of the repository.

        Returns:
            Path: The common Git directory.

        Raises:
            SEGitError: When Git fails.
        """
        output = await GitProcess().call(["rev-parse", "--git-common-dir"], self.root)
        folder = (self.root / output.strip()).resolve()
        self.logger.debug("The common Git directory is %s.", folder)
        return folder

    async def _verdicts(
        self, config_tree: DoneTree, folder: Path, evidence: EvidenceFile, selected: List[DonePack]
    ) -> List[DoneVerdict]:
        """Run the steps of every pack in one gate.

        Args:
            config_tree (DoneTree): The built tree.
            folder (Path): The folder of the slots.
            evidence (EvidenceFile): The writer of the evidence files.
            selected (List[DonePack]): The steps of each pack.

        Returns:
            List[DoneVerdict]: The verdicts in the order of the packs.
        """
        steps = [step for item in selected for step in item.steps]
        ran: List[DoneVerdict] = []
        self.logger.debug("Running %d steps in one gate.", len(steps))
        if steps:
            gate = DoneGateFactory(
                steps, config_tree.path, evidence, HeavySlot(folder), scratch=config_tree.scratch
            ).create()
            await gate.execute()
            ran = gate.verdicts
        return self._ordered(selected, ran)

    ############################
    # Publicly Exposed Methods #
    ############################

    def own_files(self, ticket_id: str) -> List[str]:
        """Give the files the ticket owns.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            List[str]: The ticket's folder first, then the files of the plan's tasks, each once, in plan order.

        Raises:
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPlanUnreadable: When the plan cannot be read.
        """
        folder = self.folder(ticket_id)
        plan = TicketPlanFile(folder)
        if not plan.exists():
            self.logger.error("The ticket %s has no plan.", ticket_id)
            raise SETicketPlanMissing(
                f"The ticket {ticket_id} has no plan.",
                f"Plan the ticket first: {self.relative(plan.path)} is missing.",
            )
        files = [f"{self.relative(folder)}/"]
        for task in plan.tasks():
            for name in task.files:
                if name not in files:
                    files.append(name)
        self.logger.debug("The ticket %s owns %d files.", ticket_id, len(files))
        return files

    def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]:
        """Give the own files that hold code: those outside the ticket's folder.

        Args:
            ticket_id (str): The ID of the ticket.
            own_files (Sequence[str]): The own files.

        Returns:
            List[str]: The files that are neither the ticket's folder nor below it, in order.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When the configuration cannot be used.
        """
        folder = self.relative(self.folder(ticket_id))
        files = [name for name in own_files if name != folder and not name.startswith(f"{folder}/")]
        self.logger.debug("%d of %d own files of %s hold code.", len(files), len(own_files), ticket_id)
        return files

    def show(self, report: DoneReport) -> None:
        """Print the report: one line per verdict, then each failure.

        Args:
            report (DoneReport): The report.
        """
        self.console.header("ticket", f"done check of {report.ticket}")
        if report.reused:
            self.console.text("The code is unchanged: the verdict of the last passing run was reused.")
        for verdict in report.verdicts:
            text = f"{verdict.name}: {verdict.status.value}"
            match verdict.status:
                case DoneStatus.PASSED:
                    self.console.line(LineKind.DONE, text)
                case DoneStatus.FAILED:
                    self.console.line(LineKind.FAILED, text)
                case DoneStatus.NOT_APPLICABLE:
                    self.console.line(LineKind.SKIPPED, f"{text}. {verdict.reason}")
            for failure in verdict.failures:
                where = (
                    f"{failure.file}:{failure.line} " if failure.line else f"{failure.file} " if failure.file else ""
                )
                self.console.text(f"  {where}{failure.message}", ThemeRole.ERROR)
        folder = self.folder(report.ticket) / self.EVIDENCE_FOLDER
        self.console.text(f"Evidence: {self.relative(folder)}")
        self.logger.debug("Showed %d verdicts.", len(report.verdicts))

    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport:
        """Run the whole done check of a ticket.

        Args:
            ticket_id (str): The ID of the ticket.
            own_files (Optional[Sequence[str]]): The own files, those of the plan when ``None``.

        Returns:
            DoneReport: One verdict per check, the merge first, also written to ``verdict.json``.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When the configuration cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPlanUnreadable: When the plan cannot be read.
            SETicketToolMissing: When a program of a check is not installed.
            SEGitError: When Git fails.
            SEScratchFolderError: When the folder of the temporary files cannot be made.
            SEVerdictFileUnreadable: When the verdict file cannot be written.
        """
        identifier = self.ticket_id(ticket_id)
        config = self.harness()
        files = list(own_files) if own_files is not None else self.own_files(identifier)
        folder = self.folder(identifier)
        evidence = EvidenceFile(folder / self.EVIDENCE_FOLDER)
        tree = DoneTree(self.root, identifier, config.git.development_branch)
        judged = self.code_files(identifier, files)
        code: Optional[str] = None
        previous: Optional[VerdictRecord] = None
        selected: List[DonePack] = []
        try:
            await tree.build(files)
            common = await self._common()
            if not tree.conflicts:
                code = CodeFingerprint(self.root).digest(judged)
                previous = self._reusable(VerdictFile(common, identifier, self.root), code, judged, tree.start_commit)
            if previous is None:
                verdicts = [self._merge(tree, evidence)]
                if not tree.conflicts:
                    selected = DoneSelection(self.packs).select(config, tree.changed, tree.path)
                    verdicts.extend(await self._verdicts(tree, common / self.SLOT_FOLDER, evidence, selected))
            else:
                verdicts = [
                    VerdictRecordBuilder().verdict(check)
                    for check in previous.checks
                    if check.name != DocumentLinkCheck.NAME
                ]
        finally:
            await tree.remove()
        documents = DocumentLinkCheck(self.root).verdict(folder)
        if documents is not None:
            verdicts.append(documents)
        reused = previous is not None
        report = DoneReport(ticket=identifier, base=tree.base, changed=tree.changed, verdicts=verdicts, reused=reused)
        if previous is None:
            commands = {step.name: step.command.arguments for item in selected for step in item.steps}
            outputs = {
                verdict.name: evidence.path(verdict.evidence).relative_to(self.root).as_posix()
                for verdict in report.verdicts
                if verdict.evidence
            }
            record = VerdictRecordBuilder().build(report, commands, outputs, code, judged, tree.start_commit)
            event = self.EVENT
        else:
            self.logger.info("Reused the verdict of the last passing run of %s.", identifier)
            record = self._rewritten(previous, documents, report.passed)
            event = self.REUSED_EVENT
        VerdictFile(common, identifier).write(record)
        passed = self._count(report.verdicts, DoneStatus.PASSED)
        failed = self._count(report.verdicts, DoneStatus.FAILED)
        skipped = self._count(report.verdicts, DoneStatus.NOT_APPLICABLE)
        TicketProgressFile(folder).add_event(event.format(passed=passed, failed=failed, skipped=skipped))
        self.show(report)
        self.logger.info("Checked %s: %d passed, %d failed, %d not applicable.", identifier, passed, failed, skipped)
        return report
