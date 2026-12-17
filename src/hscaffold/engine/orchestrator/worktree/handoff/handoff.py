from __future__ import annotations

# Standard library imports
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.handoff.exception import (
    SEHandoffCommittedError,
    SEHandoffMissingError,
    SEHandoffUnreadableError,
)
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.handoff.exception import SEInvalidHandoffException
from hscaffold.model.engine.orchestrator.worktree.handoff.handoff import Handoff
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class HandoffFile:
    """Reads and writes the hand-offs of one ticket in the shared Git directory, outside every worktree (E-F5-04).

    Attributes:
        ENGINE_FOLDER (ClassVar[str]): The folder of the engine in the Git directory.
        PENDING_FOLDER (ClassVar[str]): The folder of the pending hand-offs of a ticket.
        COMMITTED_ACTION (ClassVar[str]): The action a moved HEAD suggests.
        MISSING_ACTION (ClassVar[str]): The action a missing record suggests.
        UNREADABLE_ACTION (ClassVar[str]): The action an unreadable record suggests.
        checkout (Path): The resolved checkout, main or worktree.
        ticket (str): The identifier of the ticket.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the file.

    Notes:
        - **Nothing here commits.** The patch holds only the changes of the worktree since its base tree.
        - The patch is written as bytes, the record through a temporary file and a rename.
        - Every method that reads the Git directory is a coroutine, because each Git call is one ``GitCommand``
          awaited through ``GitProcess``: ``folder()``, ``patch_path()`` and ``record_path()`` included.
    """

    ENGINE_FOLDER: ClassVar[str] = "hscaffold"
    PENDING_FOLDER: ClassVar[str] = "pending"
    COMMITTED_ACTION: ClassVar[str] = "Discard the worktree's commits and hand the work off again, uncommitted."
    MISSING_ACTION: ClassVar[str] = "Run the task again so that it hands its work off."
    UNREADABLE_ACTION: ClassVar[str] = "Remove the record and run the task again."

    def __init__(self, checkout: Path, ticket: str, logger: Optional[Logger] = None) -> None:
        """Create the hand-off file handle.

        Args:
            checkout (Path): The main checkout or one of its worktrees.
            ticket (str): The identifier of the ticket.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.checkout = checkout.resolve()
        self.ticket = ticket
        self.git = GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_record(self, path: Path, content: str) -> None:
        """Write a record through a temporary file of the same folder and a rename.

        Args:
            path (Path): The record's path.
            content (str): The JSON text to write.

        Raises:
            OSError: If the file cannot be written or renamed.
        """
        descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=f"{path.name}.", suffix=".tmp")
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                stream.write(content)
            os.replace(temporary, path)
        except OSError:
            self.logger.error("Cannot write the record %s.", path)
            Path(temporary).unlink(missing_ok=True)
            raise

    ############################
    # Publicly Exposed Methods #
    ############################

    async def folder(self) -> Path:
        """Return the folder of the ticket's pending hand-offs.

        Returns:
            Path: The common Git directory, then the engine folder, the ticket and the pending folder.
        """
        common = (await self.git.call(["rev-parse", "--git-common-dir"], self.checkout)).strip()
        self.logger.debug("The common Git directory of %s is %s.", self.checkout, common)
        return (self.checkout / common).resolve() / self.ENGINE_FOLDER / self.ticket / self.PENDING_FOLDER

    async def patch_path(self, task: str) -> Path:
        """Return the path of a task's patch.

        Args:
            task (str): The identifier of the task.

        Returns:
            Path: The patch file.
        """
        return (await self.folder()) / f"{task}.patch"

    async def record_path(self, task: str) -> Path:
        """Return the path of a task's record.

        Args:
            task (str): The identifier of the task.

        Returns:
            Path: The JSON record.
        """
        return (await self.folder()) / f"{task}.json"

    async def save(
        self,
        worktree: Worktree,
        status: HandoffStatus,
        blocked_by: Optional[List[str]] = None,
        assumptions: Optional[List[str]] = None,
    ) -> Handoff:
        """Save a worker's changes since its starting tree as an uncommitted patch and a record.

        Args:
            worktree (Worktree): The worker's worktree.
            status (HandoffStatus): How the task ended.
            blocked_by (Optional[List[str]]): What blocks the task, if anything.
            assumptions (Optional[List[str]]): The assumptions the worker made.

        Returns:
            Handoff: The saved hand-off.

        Raises:
            SEHandoffCommittedError: If the HEAD of the worktree moved from its start commit.
        """
        head = (await self.git.call(["rev-parse", "HEAD"], worktree.path)).strip()
        if head != worktree.start_commit:
            self.logger.error("The HEAD of %s moved from %s to %s.", worktree.path, worktree.start_commit, head)
            raise SEHandoffCommittedError(
                f"The worktree of task {worktree.task} has a HEAD that moved from its start commit. "  # noqa: E501
                "An agent committed, merged, rebased or reset.",
                self.COMMITTED_ACTION,
            )
        self.logger.debug("Staging the worktree of task %s.", worktree.task)
        await self.git.call(["add", "-A"], worktree.path)
        tree = (await self.git.call(["write-tree"], worktree.path)).strip()
        patch = await self.git.call_bytes(["diff", "--binary", "--full-index", worktree.base_tree, tree], worktree.path)
        names = await self.git.call_bytes(["diff", "--name-only", "-z", worktree.base_tree, tree], worktree.path)
        files = sorted(name.decode("utf-8", errors="surrogateescape") for name in names.split(b"\0") if name)
        handoff = Handoff(
            task=worktree.task,
            base_tree=worktree.base_tree,
            patch=f"{self.PENDING_FOLDER}/{worktree.task}.patch",
            files=files,
            status=status,
            blocked_by=blocked_by or [],
            assumptions=assumptions or [],
        )
        folder = await self.folder()
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{worktree.task}.patch").write_bytes(patch)
        self._write_record(folder / f"{worktree.task}.json", handoff.model_dump_json())
        self.logger.info("Saved the hand-off of task %s with %d files.", worktree.task, len(files))
        return handoff

    async def load(self, task: str) -> Handoff:
        """Read a task's hand-off record.

        Args:
            task (str): The identifier of the task.

        Returns:
            Handoff: The recorded hand-off.

        Raises:
            SEHandoffMissingError: If no record exists for the task.
            SEHandoffUnreadableError: If the record is not valid JSON or not a valid hand-off.
        """
        path = await self.record_path(task)
        try:
            text = path.read_text(encoding="utf-8")
        except FileNotFoundError as error:
            self.logger.error("No hand-off record for task %s.", task)
            raise SEHandoffMissingError(f"No hand-off record exists for task {task}.", self.MISSING_ACTION) from error
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read the hand-off record of task %s (%s).", task, type(error).__name__)
            raise SEHandoffUnreadableError(
                f"Cannot read the hand-off record of task {task}.", self.UNREADABLE_ACTION
            ) from error
        try:
            handoff = Handoff.model_validate_json(text)
        except (ValidationError, SEInvalidHandoffException) as error:
            self.logger.error("The hand-off record of task %s is invalid (%s).", task, type(error).__name__)
            raise SEHandoffUnreadableError(
                f"The hand-off record of task {task} is not a valid hand-off.", self.UNREADABLE_ACTION
            ) from error
        self.logger.debug("Loaded the hand-off of task %s.", task)
        return handoff

    async def remove(self, task: str) -> None:
        """Delete the patch and the record of a task, whatever is already absent.

        Args:
            task (str): The identifier of the task.
        """
        folder = await self.folder()
        (folder / f"{task}.patch").unlink(missing_ok=True)
        (folder / f"{task}.json").unlink(missing_ok=True)
        self.logger.info("Removed the hand-off of task %s.", task)
