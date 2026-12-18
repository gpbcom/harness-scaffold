from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.module.board.branch.enums import BranchAction, BranchLocation
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.repository.repository import BranchRepository


class BranchRebase:
    """Rebase the live branches onto the base, one after the other.

    Attributes:
        REBASED (ClassVar[str]): The line printed for a rebased branch.
        CURRENT (ClassVar[str]): The line printed for a branch that already holds the base.
        REMOTE_ONLY (ClassVar[str]): The line printed for a branch with no local copy.
        DIRTY (ClassVar[str]): The line printed for a worktree with uncommitted work.
        CONFLICT (ClassVar[str]): The line printed for a branch that does not rebase.
        SETTINGS (ClassVar[List[str]]): The Git settings that keep a setting of the person from moving another branch.
        TASK (ClassVar[str]): The name of the folder of the temporary worktrees.
        repository (BranchRepository): The repository the branches are in.
        console (TerminalConsole): Where the lines are printed.
        logger (Logger): The logger of the rebase.

    Notes:
        - Only a verdict whose action is ``REBASE`` is touched, so a long-lived branch is never rebased.
        - A branch with a worktree is rebased there. Another is rebased in a temporary worktree beside the checkout,
          so that the HEAD, the index and the files of the main checkout never change.
        - **Nothing is pushed**: only local branches move.
        - A skipped branch is no failure, and a conflict is aborted and left as it was.
    """

    REBASED: ClassVar[str] = "Rebased {branch} onto {base}."
    CURRENT: ClassVar[str] = "{branch} is already on top of {base}."
    REMOTE_ONLY: ClassVar[str] = "Left {branch} as it is: it has no local copy."
    DIRTY: ClassVar[str] = "Left {branch} as it is: its worktree holds uncommitted work."
    CONFLICT: ClassVar[str] = "Left {branch} as it is: it does not rebase onto {base} without a conflict."
    SETTINGS: ClassVar[List[str]] = ["-c", "rebase.updateRefs=false", "-c", "rebase.autoStash=false"]
    TASK: ClassVar[str] = "rebase"

    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the rebase.

        Args:
            repository (BranchRepository): The repository the branches are in.
            console (TerminalConsole): Where the lines are printed.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.repository = repository
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _say(self, kind: LineKind, template: str, branch: str, base: str) -> None:
        """Print one line.

        Args:
            kind (LineKind): The kind of line.
            template (str): The text, with ``{branch}`` and ``{base}``.
            branch (str): The branch.
            base (str): The base.
        """
        self.console.line(kind, template.format(branch=branch, base=base))

    async def _rebase_in(self, folder: Path, branch: str, base: str, base_reference: str) -> bool:
        """Rebase the branch checked out in a folder, and print what happened.

        Args:
            folder (Path): A worktree with the branch checked out.
            branch (str): The branch.
            base (str): The base, as the lines name it.
            base_reference (str): What Git rebases onto.

        Returns:
            bool: ``True`` unless the rebase failed.
        """
        git = self.repository.git
        status = await git.call(["status", "--porcelain"], folder)
        if status.strip():
            self.logger.info("The worktree of %s holds uncommitted work.", branch)
            self._say(LineKind.SKIPPED, self.DIRTY, branch, base)
            return True
        if await self.repository.ancestor(base_reference, branch):
            self.logger.debug("%s already holds %s.", branch, base_reference)
            self._say(LineKind.INFORMATION, self.CURRENT, branch, base)
            return True
        code, _ = await git.probe([*self.SETTINGS, "rebase", base_reference], folder)
        if code == 0:
            self.logger.info("Rebased %s onto %s.", branch, base_reference)
            self._say(LineKind.DONE, self.REBASED, branch, base)
            return True
        await git.probe(["rebase", "--abort"], folder)
        self.logger.warning("%s does not rebase onto %s without a conflict.", branch, base_reference)
        self._say(LineKind.FAILED, self.CONFLICT, branch, base)
        return False

    async def _rebase_aside(self, branch: str, base: str, base_reference: str) -> bool:
        """Rebase a branch that has no worktree, in a temporary one beside the checkout.

        Args:
            branch (str): The branch.
            base (str): The base, as the lines name it.
            base_reference (str): What Git rebases onto.

        Returns:
            bool: ``True`` unless the rebase failed.
        """
        root = self.repository.root
        folder = WorktreeFolder(root, self.TASK).worktree_path(branch.replace("/", "-"))
        try:
            await self.repository.git.call(["worktree", "add", str(folder), branch], root)
        except SEGitError:
            self.logger.warning("Git cannot give %s a worktree.", branch)
            self._say(LineKind.FAILED, self.CONFLICT, branch, base)
            return False
        try:
            return await self._rebase_in(folder, branch, base, base_reference)
        finally:
            await self.repository.remove_worktree(folder)
            if folder.parent.is_dir() and not any(folder.parent.iterdir()):
                folder.parent.rmdir()

    ############################
    # Publicly Exposed Methods #
    ############################

    async def rebase(self, verdicts: List[BranchVerdict], base: str, base_reference: str) -> bool:
        """Rebase every live branch the verdicts mark, one after the other.

        Args:
            verdicts (List[BranchVerdict]): The verdicts of the branches.
            base (str): The base, as the lines name it.
            base_reference (str): What Git rebases onto.

        Returns:
            bool: ``True`` when no rebase failed, a skipped branch being no failure.
        """
        succeeded = True
        for verdict in verdicts:
            if verdict.action != BranchAction.REBASE:
                self.logger.debug("Ignoring %s, its action is %s.", verdict.branch, verdict.action.value)
                continue
            if verdict.location == BranchLocation.REMOTE:
                self._say(LineKind.SKIPPED, self.REMOTE_ONLY, verdict.branch, base)
                continue
            if verdict.worktree is not None:
                done = await self._rebase_in(verdict.worktree, verdict.branch, base, base_reference)
            else:
                done = await self._rebase_aside(verdict.branch, base, base_reference)
            succeeded = succeeded and done
        return succeeded
