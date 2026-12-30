from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.module.board.branch.repository.repository import BranchRepository


class BranchForward:
    """Fast-forward the checked-out branch to the base when it holds no commit of its own (REQ-T13-01, D63).

    Attributes:
        FORWARDED (ClassVar[str]): The line printed for a fast-forwarded branch.
        CURRENT (ClassVar[str]): The line printed for a branch that already holds the base.
        OWN_COMMITS (ClassVar[str]): The line printed for a branch with commits of its own.
        REFUSED (ClassVar[str]): The line printed when Git refuses the fast-forward.
        SETTINGS (ClassVar[List[str]]): The Git settings that keep uncommitted work from being stashed.
        repository (BranchRepository): The repository the branch is in.
        console (TerminalConsole): Where the lines are printed.
        logger (Logger): The logger of the fast-forward.

    Notes:
        - **A protected branch is never moved**, and nothing is reset, rebased, stashed or pushed.
        - **Uncommitted work is never discarded**: ``merge --ff-only`` refuses to overwrite it.
        - A skipped branch is no failure.
    """

    FORWARDED: ClassVar[str] = "Fast-forwarded {branch} to {base}."
    CURRENT: ClassVar[str] = "{branch} already holds {base}."
    OWN_COMMITS: ClassVar[str] = "Left {branch} as it is: it holds commits of its own."
    REFUSED: ClassVar[str] = "Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work."
    SETTINGS: ClassVar[List[str]] = ["-c", "merge.autoStash=false"]

    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the fast-forward.

        Args:
            repository (BranchRepository): The repository the branch is in.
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

    ############################
    # Publicly Exposed Methods #
    ############################

    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool:
        """Fast-forward the branch checked out in the repository's folder, and print what happened.

        Args:
            protected (List[str]): The branches that are never moved.
            base (str): The base, as the lines name it.
            base_reference (str): What the branch is fast-forwarded to.

        Returns:
            bool: ``False`` when Git is missing, fails or times out, else ``True``.
        """
        git = self.repository.git
        root = self.repository.root
        try:
            branch = (await git.call(["branch", "--show-current"], root)).strip()
            if not branch or branch in protected:
                self.logger.debug("No branch to fast-forward, the checkout is on %r.", branch)
                return True
            if await self.repository.ancestor(base_reference, "HEAD"):
                self.logger.debug("%s already holds %s.", branch, base_reference)
                self._say(LineKind.INFORMATION, self.CURRENT, branch, base)
                return True
            if not await self.repository.ancestor("HEAD", base_reference):
                self.logger.debug("%s holds commits of its own.", branch)
                self._say(LineKind.SKIPPED, self.OWN_COMMITS, branch, base)
                return True
            code, _ = await git.probe([*self.SETTINGS, "merge", "--ff-only", "--no-edit", base_reference], root)
        except SEGitError as error:
            self.logger.warning("The checked-out branch was not fast-forwarded (%s).", type(error).__name__)
            return False
        if code != 0:
            self.logger.warning("Git refused to fast-forward %s with exit code %d.", branch, code)
            self._say(LineKind.SKIPPED, self.REFUSED, branch, base)
            return True
        self.logger.info("Fast-forwarded %s to %s.", branch, base_reference)
        self._say(LineKind.DONE, self.FORWARDED, branch, base)
        return True
