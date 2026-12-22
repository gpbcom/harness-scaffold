from __future__ import annotations

# Standard library imports
import asyncio
import shutil
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.ticket.phase.exception import SETicketPhaseGraphFailed, SETicketPhasePublishFailed
from hscaffold.module.ticket.phase.graph.graph import CodeGraphPath


class PhaseGraphDrawing(AsyncRunnable):
    """Draw the code graphs of every README folder when a phase ends, and commit them on a branch of their own.

    Attributes:
        DRAW_COMMAND (ClassVar[Tuple[str, ...]]): The default draw command, ``{folder}`` standing for each folder.
        BRANCH (ClassVar[str]): The branch of the graphs, formatted with the lowercased phase.
        MESSAGE (ClassVar[str]): The commit message, formatted with the phase.
        FOLDER_SUFFIX (ClassVar[str]): The suffix of the worktree folder, beside the main checkout.
        DRAW_TIMEOUT_S (ClassVar[int]): The time one draw may take, in seconds.
        root (Path): The main checkout.
        phase (str): The phase that ended, such as ``P5``.
        development_branch (str): The branch the graphs are drawn from when the graph branch does not exist.
        command (Tuple[str, ...]): The draw command.
        git (GitProcess): The Git runner.
        worktree (Optional[Path]): The clean tree, ``None`` when there is none.
        folders (List[str]): The folders drawn, once ``run`` has listed them.
        changed (bool): Whether a commit was made.
        commit (Optional[str]): The new commit, ``None`` when nothing changed.
        logger (Logger): The logger of the class.

    Notes:
        - The work is done in a detached worktree beside the main checkout: the main checkout is never touched.
        - Nothing is pushed.
        - The commit skips hooks and signing, so the machine's Git settings cannot stop a commit of drawn graphs.
    """

    DRAW_COMMAND: ClassVar[Tuple[str, ...]] = ("graphify", "update", "{folder}", "--force")
    BRANCH: ClassVar[str] = "feature/code-graphs-{phase}"
    MESSAGE: ClassVar[str] = "{phase}: draw the code graphs"
    FOLDER_SUFFIX: ClassVar[str] = "-graphs"
    DRAW_TIMEOUT_S: ClassVar[int] = 600

    def __init__(
        self,
        root: Path,
        phase: str,
        development_branch: str,
        command: Optional[Sequence[str]] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the drawing, not started yet.

        Args:
            root (Path): The main checkout.
            phase (str): The phase that ended.
            development_branch (str): The branch the graphs are drawn from.
            command (Optional[Sequence[str]]): The draw command, ``DRAW_COMMAND`` when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.phase = phase
        self.development_branch = development_branch
        self.command: Tuple[str, ...] = tuple(command) if command is not None else self.DRAW_COMMAND
        self.git = git if git else GitProcess()
        self.worktree: Optional[Path] = None
        self.folders: List[str] = []
        self.changed = False
        self.commit: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _branch(self) -> str:
        """Return the name of the branch of the graphs.

        Returns:
            str: The branch, with the lowercased phase.
        """
        return self.BRANCH.format(phase=self.phase.lower())

    def _readme_folders(self, listing: str) -> List[str]:
        """Pick the folders of the README files of a file listing.

        Args:
            listing (str): The output of ``git ls-files``.

        Returns:
            List[str]: The sorted POSIX folders, without any under a hidden folder.
        """
        folders = set()
        for line in listing.splitlines():
            path = PurePosixPath(line.strip())
            if path.name != "README.md":
                continue
            if any(part.startswith(".") for part in path.parent.parts):
                continue
            folders.add(path.parent.as_posix())
        self.logger.debug("Found %d README folders.", len(folders))
        return sorted(folders)

    def _changed_paths(self, status: str) -> List[str]:
        """Pick the code graph paths of a porcelain status.

        Args:
            status (str): The output of ``git status --porcelain``.

        Returns:
            List[str]: The paths of the code graphs.
        """
        paths = [line[3:].strip().strip('"') for line in status.splitlines() if len(line) > 3]
        self.logger.debug("Read %d changed paths.", len(paths))
        return CodeGraphPath().graph_paths(paths)

    async def _draw(self, folder: str, worktree: Path) -> None:
        """Run the draw command for one folder.

        Args:
            folder (str): The folder, relative to the worktree.
            worktree (Path): The clean tree the command runs in.

        Raises:
            SETicketPhaseGraphFailed: If the command is missing, fails or takes too long.
        """
        arguments = [item.replace("{folder}", folder) for item in self.command]
        self.logger.debug("Drawing the graph of %s.", folder)
        process: Optional[asyncio.subprocess.Process] = None
        try:
            process = await asyncio.create_subprocess_exec(
                *arguments,
                cwd=worktree,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await asyncio.wait_for(process.communicate(), timeout=self.DRAW_TIMEOUT_S)
        except OSError as error:
            self.logger.error("Cannot start the draw command for %s: %s.", folder, type(error).__name__)
            raise SETicketPhaseGraphFailed(
                f"The draw command {arguments[0] if arguments else ''} cannot be started.",
                "Install it, or give the path of an executable file.",
            ) from error
        except TimeoutError as error:
            if process is not None:
                process.kill()
                await process.wait()
            self.logger.error("The draw of %s took more than %d s.", folder, self.DRAW_TIMEOUT_S)
            raise SETicketPhaseGraphFailed(
                f"The draw of {folder} took more than {self.DRAW_TIMEOUT_S} seconds.",
                "Draw the graph of this folder by hand, then run the drawing again.",
            ) from error
        if process.returncode != 0:
            first = next((line.strip() for line in stderr.decode("utf-8", "replace").splitlines() if line.strip()), "")
            self.logger.error("The draw of %s ended with exit code %s.", folder, process.returncode)
            raise SETicketPhaseGraphFailed(
                f"The draw of {folder} ended with exit code {process.returncode}: {first}",
                "Fix the draw command, then run the drawing again.",
            )

    async def _publish(self, worktree: Path, paths: List[str]) -> None:
        """Commit the graph paths on the branch of the graphs.

        Args:
            worktree (Path): The clean tree.
            paths (List[str]): The code graph paths to commit.

        Raises:
            SETicketPhasePublishFailed: If Git fails.
        """
        branch = self._branch()
        try:
            exit_code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], worktree)
            checkout = ["checkout", branch] if exit_code == 0 else ["checkout", "-b", branch]
            await self.git.call(checkout, worktree)
            await self.git.call(["add", "--", *paths], worktree)
            message = self.MESSAGE.format(phase=self.phase)
            await self.git.call(["commit", "-q", "--no-verify", "--no-gpg-sign", "-m", message, "--", *paths], worktree)
            self.commit = (await self.git.call(["rev-parse", "HEAD"], worktree)).strip()
        except SEGitError as error:
            self.logger.error("Cannot commit the code graphs: %s.", type(error).__name__)
            raise SETicketPhasePublishFailed(
                f"The code graphs of {self.phase} cannot be committed on {branch}.",
                "Check the Git repository, then run the drawing again.",
            ) from error
        self.changed = True
        self.logger.info("Committed %d code graph paths on %s.", len(paths), branch)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Add the detached worktree beside the main checkout.

        Raises:
            SETicketPhasePublishFailed: If Git cannot add the worktree.
        """
        path = self.root.parent / (self.root.name + self.FOLDER_SUFFIX)
        branch = self._branch()
        try:
            exit_code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], self.root)
            start = branch if exit_code == 0 else self.development_branch
            self.logger.debug("Adding the worktree %s at %s.", path, start)
            await self.git.call(["worktree", "add", "--detach", str(path), start], self.root)
        except SEGitError as error:
            self.logger.error("Cannot add the worktree %s: %s.", path, type(error).__name__)
            raise SETicketPhasePublishFailed(
                f"The worktree {path} cannot be added.",
                f"Check that the branch {self.development_branch} exists and that the folder is free.",
            ) from error
        self.worktree = path

    async def run(self) -> None:
        """Draw the graph of every README folder, then commit the graphs that changed.

        Raises:
            SETicketPhaseGraphFailed: If a draw fails.
            SETicketPhasePublishFailed: If Git fails.
        """
        worktree = self.worktree
        if worktree is None:
            self.logger.error("The drawing has no worktree.")
            raise SETicketPhasePublishFailed(
                "The drawing has no worktree.",
                "Initialise the drawing before it runs.",
            )
        try:
            listing = await self.git.call(["ls-files"], worktree)
        except SEGitError as error:
            self.logger.error("Cannot list the files of %s: %s.", worktree, type(error).__name__)
            raise SETicketPhasePublishFailed(
                f"The files of {worktree} cannot be listed.",
                "Check the Git repository, then run the drawing again.",
            ) from error
        self.folders = self._readme_folders(listing)
        for folder in self.folders:
            await self._draw(folder, worktree)
        try:
            status = await self.git.call(["status", "--porcelain", "--untracked-files=all"], worktree)
        except SEGitError as error:
            self.logger.error("Cannot read the status of %s: %s.", worktree, type(error).__name__)
            raise SETicketPhasePublishFailed(
                f"The status of {worktree} cannot be read.",
                "Check the Git repository, then run the drawing again.",
            ) from error
        paths = self._changed_paths(status)
        if not paths:
            self.logger.info("The code graphs of %s are up to date.", self.phase)
            return
        await self._publish(worktree, paths)

    async def close(self) -> None:
        """Remove the worktree, safely when there is none."""
        worktree = self.worktree
        if worktree is None:
            return
        try:
            await self.git.call(["worktree", "remove", "--force", str(worktree)], self.root)
        except SEGitError as error:
            self.logger.warning("Cannot remove the worktree %s: %s.", worktree, type(error).__name__)
            shutil.rmtree(worktree, ignore_errors=True)
            try:
                await self.git.call(["worktree", "prune"], self.root)
            except SEGitError:
                self.logger.warning("Cannot prune the worktrees of %s.", self.root)
        self.worktree = None
