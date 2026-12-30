from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.module.board.branch.enums import BranchLocation
from hscaffold.model.module.board.branch.report.report import BranchReport
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.backup.backup import BranchBackup
from hscaffold.module.board.branch.forward.forward import BranchForward
from hscaffold.module.board.branch.rebase.rebase import BranchRebase
from hscaffold.module.board.branch.repository.repository import BranchRepository
from hscaffold.module.board.branch.survey.survey import BranchSurvey
from hscaffold.module.board.flow import BoardFlow


class BranchPrune(BoardFlow):
    """Delete the merged and abandoned branches, after a backup (UC-F6-05, BR-F6-04).

    Attributes:
        NOTHING (ClassVar[str]): The line printed when no branch is to be deleted.
        DRY_RUN (ClassVar[str]): The line printed for a dry run.
        WOULD_DELETE (ClassVar[str]): The line printed for a branch a dry run would delete.
        WOULD_REBASE (ClassVar[str]): The line printed for a branch a dry run would rebase.
        DELETED (ClassVar[str]): The line printed for a deleted branch.
        KEPT (ClassVar[str]): The line printed for a branch that stays.
        BUNDLE (ClassVar[str]): The line that names the backup bundle.
        RESTORE (ClassVar[str]): The line that gives the command to restore the branches.
        FORCE_REFUSED (ClassVar[str]): The line printed when ``force`` is given.
        dry_run (bool): Whether nothing is written or deleted.
        rebase_live (bool): Whether the live branches are rebased afterwards, and the checked-out branch
            fast-forwarded.
        force (bool): Whether ``--force`` was given, which changes no verdict.
        host (Optional[GitHostAdapter]): The host given, ``None`` until the survey asks for it.
        logger (Logger): The logger of the flow.

    Notes:
        - **The bundle is written before the first deletion**, and a failed bundle deletes nothing.
        - A failure keeps what is left of the branch and the next branch goes on.
        - **The branch checked out in the main checkout is never deleted**, as the survey keeps a branch in use.
    """

    NOTHING: ClassVar[str] = "There is no branch to delete."
    DRY_RUN: ClassVar[str] = "Dry run: no bundle is written and no branch is deleted."
    WOULD_DELETE: ClassVar[str] = "Would delete {branch} ({reason})."
    WOULD_REBASE: ClassVar[str] = "Would rebase {branch} onto {base}."
    DELETED: ClassVar[str] = "Deleted {branch}."
    KEPT: ClassVar[str] = "Kept {branch}: {cause}"
    BUNDLE: ClassVar[str] = "Backup bundle: {path}"
    RESTORE: ClassVar[str] = "Restore the deleted branches with: {command}"
    FORCE_REFUSED: ClassVar[str] = (
        "Refused: {main} and {development} are never rebased, reset, force-pushed or deleted, even with --force."
    )

    def __init__(
        self,
        root: Path,
        dry_run: bool = False,
        rebase_live: bool = False,
        force: bool = False,
        host: Optional[GitHostAdapter] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            dry_run (bool): Write and delete nothing.
            rebase_live (bool): Rebase the live branches and fast-forward the checked-out branch afterwards.
            force (bool): Whether ``--force`` was given.
            host (Optional[GitHostAdapter]): The Git host, built from the configuration when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.dry_run = dry_run
        self.rebase_live = rebase_live
        self.force = force
        self.host = host
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _keep(self, verdict: BranchVerdict, cause: str) -> None:
        """Log and print that a branch stays.

        Args:
            verdict (BranchVerdict): The branch.
            cause (str): What stopped the deletion.
        """
        self.logger.warning("Kept %s (%s).", verdict.branch, cause)
        self.console.line(LineKind.SKIPPED, self.KEPT.format(branch=verdict.branch, cause=cause))

    def _preview(self, report: BranchReport) -> None:
        """Print what a dry run would delete and rebase.

        Args:
            report (BranchReport): The survey.
        """
        self.logger.debug("Previewing %d branches to delete.", len(report.doomed()))
        self.console.line(LineKind.INFORMATION, self.DRY_RUN)
        for verdict in report.doomed():
            text = self.WOULD_DELETE.format(branch=verdict.branch, reason=verdict.reason.value)
            self.console.line(LineKind.INFORMATION, text)
        if self.rebase_live:
            for verdict in report.live():
                text = self.WOULD_REBASE.format(branch=verdict.branch, base=report.base)
                self.console.line(LineKind.INFORMATION, text)

    async def _host_copy(self, adapter: GitHostAdapter, verdict: BranchVerdict) -> Optional[str]:
        """Delete the host's copy of a branch.

        Args:
            adapter (GitHostAdapter): The Git host.
            verdict (BranchVerdict): The branch.

        Returns:
            Optional[str]: Why the host kept it, ``None`` when it is deleted.
        """
        try:
            outcome = await asyncio.to_thread(adapter.delete_branch, verdict.branch)
        except (SEGitHostError, SECredentialError) as error:
            self.logger.warning("The host refused to delete %s (%s).", verdict.branch, type(error).__name__)
            return f"the host refused to delete it ({type(error).__name__})."
        if isinstance(outcome, Degradation):
            self.logger.warning("The host degraded %s: %s", outcome.operation, outcome.reason)
            return f"the host did not delete it ({outcome.reason})"
        return None

    async def _delete(
        self, adapter: GitHostAdapter, repository: BranchRepository, report: BranchReport, verdict: BranchVerdict
    ) -> bool:
        """Delete one branch, in order, and stop at the first failure.

        Args:
            adapter (GitHostAdapter): The Git host.
            repository (BranchRepository): The repository the branches are in.
            report (BranchReport): The survey.
            verdict (BranchVerdict): The branch.

        Returns:
            bool: ``True`` when everything of the branch is deleted.
        """
        local = verdict.location in (BranchLocation.LOCAL, BranchLocation.BOTH)
        remote = verdict.location in (BranchLocation.REMOTE, BranchLocation.BOTH)
        if remote:
            cause = await self._host_copy(adapter, verdict)
            if cause is not None:
                self._keep(verdict, cause)
                return False
        try:
            if verdict.worktree is not None:
                await repository.remove_worktree(verdict.worktree)
            if local:
                await repository.delete_local(verdict.branch)
            if remote and report.remote:
                await repository.delete_tracked(report.remote, verdict.branch)
        except (SEGitError, OSError) as error:
            self._keep(verdict, f"Git could not finish ({type(error).__name__}).")
            return False
        self.logger.info("Deleted %s.", verdict.branch)
        self.console.line(LineKind.DONE, self.DELETED.format(branch=verdict.branch))
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    async def prune(self) -> ExitCode:
        """Survey, back up, delete, rebase and fast-forward.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when a deletion, a rebase or the fast-forward failed or ``force``
                was given.

        Raises:
            SEBranchBackupFailed: If the bundle cannot be written, nothing having been deleted.
            SEBranchBaseMissing: If neither the development nor the main branch exists.
            SEBranchRepositoryMissing: If the folder is in no Git repository.
            SEBoardConfigRefused: If ``harness.yaml`` cannot be used.
            SEBoardModuleOff: If the board module is off.
        """
        config = self.harness()
        survey = BranchSurvey(self.root, config, self.host)
        report = await survey.survey()
        for note in report.notes:
            self.console.line(LineKind.INFORMATION, note)
        succeeded = True
        if self.force:
            text = self.FORCE_REFUSED.format(main=config.git.main_branch, development=config.git.development_branch)
            self.console.line(LineKind.REFUSED, text)
            succeeded = False
        doomed = report.doomed()
        if self.dry_run:
            self._preview(report)
            return ExitCode.SUCCESS if succeeded else ExitCode.FAILURE
        if not doomed:
            self.console.line(LineKind.INFORMATION, self.NOTHING)
        else:
            backup = BranchBackup(survey.repository)
            bundle = await backup.write(doomed, report.remote)
            adapter = survey.adapter()
            for verdict in doomed:
                deleted = await self._delete(adapter, survey.repository, report, verdict)
                succeeded = succeeded and deleted
            self.console.write(self.BUNDLE.format(path=bundle))
            self.console.write(self.RESTORE.format(command=backup.restore_command(bundle)))
        if self.rebase_live:
            rebase = BranchRebase(survey.repository, self.console)
            rebased = await rebase.rebase(report.live(), report.base, report.base_reference)
            succeeded = succeeded and rebased
            forward = BranchForward(survey.repository, self.console)
            protected = [config.git.main_branch, config.git.development_branch]
            forwarded = await forward.forward(protected, report.base, report.base_reference)
            succeeded = succeeded and forwarded
        self.logger.info("Pruned %d branches.", len(doomed))
        return ExitCode.SUCCESS if succeeded else ExitCode.FAILURE
