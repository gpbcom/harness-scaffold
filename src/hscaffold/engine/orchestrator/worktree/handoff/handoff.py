from __future__ import annotations

# Standard library imports
import os
import re
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.handoff.exception import (
    SEHandoffCommittedError,
    SEHandoffMissingError,
    SEHandoffUnreadableError,
)
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.handoff.exception import SEInvalidHandoffException
from hscaffold.model.engine.orchestrator.worktree.handoff.handoff import Handoff
from hscaffold.model.engine.orchestrator.worktree.integration.forward.forward import ForwardedChange
from hscaffold.model.engine.orchestrator.worktree.integration.result.result import IntegrationResult
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class HandoffFile:
    """The hand-offs of one ticket, in the shared Git directory, outside every worktree (E-F5-04).

    Attributes:
        ENGINE_FOLDER (ClassVar[str]): The folder of the engine in the Git directory.
        PENDING_FOLDER (ClassVar[str]): The folder of the pending hand-offs of a ticket.
        COMMITTED_ACTION (ClassVar[str]): The action a moved HEAD suggests.
        MISSING_ACTION (ClassVar[str]): The action a missing record suggests.
        UNREADABLE_ACTION (ClassVar[str]): The action an unreadable record suggests.
        DELETE_PREFIX (ClassVar[str]): The start of a deletion line of ``git apply --summary``.
        RENAME_PREFIX (ClassVar[str]): The start of a rename line of ``git apply --summary``.
        checkout (Path): The resolved checkout, main or worktree.
        ticket (str): The identifier of the ticket.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the file.

    Notes:
        - **Nothing here commits, and HEAD never moves.** The patch holds only the changes of the worktree since its
          base tree.
        - The patch is written as bytes, the record through a temporary file and a rename.
        - Every method that reads the Git directory is a coroutine, because each Git call is one ``GitCommand``
          awaited through ``GitProcess``: ``folder()``, ``patch_path()`` and ``record_path()`` included.
        - A wave is integrated in task order, its patches applied with ``git apply``, never with ``--index``,
          ``--cached`` or ``--3way``, so nothing is staged.
        - Paths are compared as posix strings relative to the checkout.
        - **A change to an existing file of another task is never applied from the handing task's patch.** Its section
          of the patch is returned for the owner, and the rest is applied with ``--exclude``. A rename or a copy
          cannot be split that way, so one that reaches outside its task refuses the whole hand-off.
    """

    ENGINE_FOLDER: ClassVar[str] = "hscaffold"
    PENDING_FOLDER: ClassVar[str] = "pending"
    COMMITTED_ACTION: ClassVar[str] = "Discard the worktree's commits and hand the work off again, uncommitted."
    MISSING_ACTION: ClassVar[str] = "Run the task again so that it hands its work off."
    UNREADABLE_ACTION: ClassVar[str] = "Remove the record and run the task again."
    DELETE_PREFIX: ClassVar[str] = "delete mode"
    RENAME_PREFIX: ClassVar[str] = "rename "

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

    def _conflict_files(self, files: List[str], stderr: str) -> List[str]:
        """Pick the files that the ``error:`` lines of Git name.

        Args:
            files (List[str]): The files of the patch.
            stderr (str): The error output of ``git apply --check``.

        Returns:
            List[str]: The named files, or every file when none is named.
        """
        lines = [line for line in stderr.splitlines() if line.startswith("error:")]
        named = [name for name in files if any(name in line for line in lines)]
        self.logger.debug("Git names %d of %d files.", len(named), len(files))
        return named if named else list(files)

    def _unquote(self, name: str) -> str:
        """Undo the quoting Git gives a path with special characters.

        Args:
            name (str): The path as the summary prints it.

        Returns:
            str: The plain path.
        """
        if not (len(name) >= 2 and name.startswith('"') and name.endswith('"')):
            return name
        self.logger.debug("Unquoting the path %s.", name)
        raw = name[1:-1].encode("latin-1", errors="replace").decode("unicode_escape")
        return raw.encode("latin-1", errors="replace").decode("utf-8", errors="replace")

    def _rename_source(self, text: str) -> str:
        """Read the path a rename line of ``git apply --summary`` moves away from.

        Args:
            text (str): The line after ``rename``, such as ``a/{b => c}/d (100%)``.

        Returns:
            str: The source path.
        """
        body = text.strip().rpartition(" (")[0] or text.strip()
        self.logger.debug("Reading the rename %s.", body)
        if "{" in body and " => " in body:
            head, _, rest = body.partition("{")
            old, _, tail = rest.partition(" => ")
            suffix = tail.partition("}")[2]
            return self._unquote((head + old + suffix).replace("//", "/"))
        return self._unquote(body.partition(" => ")[0])

    def _escape(self, name: str) -> str:
        """Escape a path so that ``git apply --exclude`` reads it literally.

        Args:
            name (str): The relative posix path.

        Returns:
            str: The path with a backslash before each backslash and glob character.
        """
        return "".join(f"\\{char}" if char in "\\*?[" else char for char in name)

    def _sections(self, patch: Path) -> Dict[str, str]:
        """Split a patch into the ``diff --git`` section of each of its files.

        Args:
            patch (Path): The patch file.

        Returns:
            Dict[str, str]: Each section, its header included, keyed by the file's ``b/`` path.

        Raises:
            OSError: If the patch cannot be read.
        """
        text = patch.read_bytes().decode("utf-8", errors="surrogateescape")
        sections: Dict[str, str] = {}
        for section in re.split(r"(?m)^(?=diff --git )", text):
            if not section.startswith("diff --git "):
                continue
            header = section.partition("\n")[0][len("diff --git ") :]
            moved = re.search(r"(?m)^(?:rename|copy) to (.*)$", section)
            if moved:
                name = self._unquote(moved.group(1))
            elif header.endswith('"'):
                name = self._unquote(header[header.rfind(' "') + 1 :])[2:]
            else:
                name = header[(len(header) + 1) // 2 + 2 :]
            sections[name] = section
        self.logger.debug("Patch %s holds %d sections.", patch.name, len(sections))
        return sections

    async def _patch_files(self, patch: Path) -> List[str]:
        """Read the files a patch touches, both paths of a rename.

        Args:
            patch (Path): The patch file.

        Returns:
            List[str]: The distinct relative posix paths, in the order met.

        Raises:
            SEGitError: If Git cannot run or cannot read the patch.
        """
        if patch.stat().st_size == 0:
            return []
        output = await self.git.call(["apply", "--numstat", "-z", str(patch)], self.checkout)
        parts = output.split("\0")
        files: List[str] = []
        index = 0
        while index < len(parts):
            entry = parts[index]
            index += 1
            if not entry:
                continue
            fields = entry.split("\t", 2)
            if len(fields) < 3:
                continue
            if fields[2]:
                names = [fields[2]]
            else:
                names = parts[index : index + 2]
                index += 2
            for name in names:
                if name and name not in files:
                    files.append(name)
        self.logger.debug("Patch %s touches %d files.", patch.name, len(files))
        return files

    async def _is_new(self, name: str) -> bool:
        """Tell whether a path is absent from HEAD and from the working tree.

        Args:
            name (str): The relative posix path.

        Returns:
            bool: ``True`` when the file is new.

        Raises:
            SEGitError: If Git cannot run.
        """
        self.logger.debug("Checking whether %s is new.", name)
        if (self.checkout / name).exists():
            return False
        code, _ = await self.git.probe(["cat-file", "-e", f"HEAD:{name}"], self.checkout)
        return code != 0

    async def _is_appended(self, task: str, name: str, ownership: Dict[str, List[str]], owned: FileOwnership) -> bool:
        """Tell whether a new file sits beside an owned file and is owned by no other task.

        Args:
            task (str): The task identifier.
            name (str): The relative posix path.
            ownership (Dict[str, List[str]]): The plan entries of each task.
            owned (FileOwnership): The one reading of the entries.

        Returns:
            bool: ``True`` when the file may be appended to the task.

        Raises:
            SEGitError: If Git cannot run.
        """
        folder = name.rpartition("/")[0]
        self.logger.debug("Checking whether %s may be appended to task %s.", name, task)
        if not any(entry.rpartition("/")[0] == folder for entry in ownership.get(task, [])):
            return False
        if any(other != task for other in owned.owners(name)):
            return False
        return await self._is_new(name)

    async def _removed_files(self, patch: Path) -> List[str]:
        """Read the paths a patch deletes or renames away, with Git.

        Args:
            patch (Path): The patch file.

        Returns:
            List[str]: The distinct relative posix paths, in the order met.

        Raises:
            SEGitError: If Git cannot run or cannot read the patch.
        """
        if patch.stat().st_size == 0:
            return []
        removed: List[str] = []
        summary = await self.git.call(["apply", "--summary", str(patch)], self.checkout)
        for line in summary.splitlines():
            text = line.strip()
            if text.startswith(self.DELETE_PREFIX):
                removed.append(self._unquote(text[len(self.DELETE_PREFIX) :].strip().split(" ", 1)[-1].strip()))
            elif text.startswith(self.RENAME_PREFIX):
                removed.append(self._rename_source(text[len(self.RENAME_PREFIX) :]))
        distinct = [name for position, name in enumerate(removed) if name and name not in removed[:position]]
        self.logger.debug("Patch %s removes %d paths.", patch.name, len(distinct))
        return distinct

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
                f"The worktree of task {worktree.task} has "
                "a HEAD that moved from its start commit. "  # noqa: E501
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

    async def integrate(
        self,
        tasks: List[str],
        ownership: Dict[str, List[str]],
        protected: Optional[Sequence[str]] = None,
    ) -> IntegrationResult:
        """Integrate the hand-offs of a wave, stopping at the first patch that does not apply.

        Args:
            tasks (List[str]): The task identifiers of the wave, in task order.
            ownership (Dict[str, List[str]]): Each task mapped to its plan entries (paths, folders or globs).
            protected (Optional[Sequence[str]]): The paths or globs of the tests written first.

        Returns:
            IntegrationResult: The tasks integrated, refused and pending, the changes forwarded to other owners, and
                the conflict if any.

        Raises:
            SEHandoffMissingError: If a task has no saved hand-off.
            SEHandoffUnreadableError: If a hand-off record cannot be read.
            SEGitError: If Git cannot run.
            OSError: If a patch cannot be read.

        Notes:
            - A task whose patch deletes or renames away a protected path is refused before anything is applied.
            - The path a rename moves away from is held to the ownership rules too, which ``git apply --numstat`` does
              not name.
            - The changes a conflicting task made to other tasks' files are forwarded too, so that whoever resolves
              the conflict leaves those files alone.
        """
        reading = FileOwnership(ownership)
        integrated: List[str] = []
        refused: Dict[str, List[str]] = {}
        appended: Dict[str, List[str]] = {}
        conflict_task: Optional[str] = None
        conflict_owners: Dict[str, str] = {}
        pending: List[str] = []
        forwarded: List[ForwardedChange] = []
        for position, task in enumerate(tasks):
            await self.load(task)
            patch = await self.patch_path(task)
            files = await self._patch_files(patch)
            if protected:
                lost = sorted(
                    name
                    for name in await self._removed_files(patch)
                    if any(reading.matches(pattern, name) for pattern in protected)
                )
                if lost:
                    refused[task] = lost
                    self.logger.warning(
                        "Refused task %s, which removes tests written first: %s.", task, ", ".join(lost)
                    )
                    continue
            files += [name for name in await self._removed_files(patch) if name not in files]
            foreign: List[str] = []
            newly: List[str] = []
            others: Dict[str, str] = {}
            sections: Dict[str, str] = {}
            for name in files:
                if reading.owns(task, name):
                    continue
                if await self._is_appended(task, name, ownership, reading):
                    newly.append(name)
                    self.logger.info("Appended %s to task %s.", name, task)
                    continue
                owner = reading.owner(name)
                sections = sections or self._sections(patch)
                section = sections.get(name, "")
                whole = section and not re.search(r"(?m)^(?:rename|copy) from ", section)
                if owner and whole and not await self._is_new(name):
                    others[name] = owner
                else:
                    foreign.append(name)
            if foreign:
                refused[task] = sorted(foreign)
                self.logger.warning("Refused the hand-off of task %s: %s.", task, ", ".join(sorted(foreign)))
                continue
            if newly:
                appended[task] = newly
            for name, owner in others.items():
                forwarded.append(ForwardedChange(task=task, owner=owner, file=name, diff=sections[name]))
                self.logger.info("Forwarded the change of task %s to %s to task %s.", task, name, owner)
            applied = [name for name in files if name not in others]
            if applied:
                excluded = [f"--exclude={self._escape(name)}" for name in others]
                arguments = ["--binary", *excluded, str(patch)]
                code, stderr = await self.git.probe(["apply", "--check", *arguments], self.checkout)
                if code != 0:
                    conflict_task = task
                    conflict_owners = {
                        name: reading.owner(name) or task for name in self._conflict_files(applied, stderr)
                    }
                    pending = list(tasks[position + 1 :])
                    self.logger.warning("The patch of task %s does not apply: %s.", task, sorted(conflict_owners))
                    break
                await self.git.call(["apply", *arguments], self.checkout)
            integrated.append(task)
            await self.remove(task)
            self.logger.info("Integrated task %s.", task)
        return IntegrationResult(
            integrated=integrated,
            refused=[ListEntry(key=task, values=names) for task, names in refused.items()],
            appended=[ListEntry(key=task, values=names) for task, names in appended.items()],
            conflict_task=conflict_task,
            conflict_owners=[TextEntry(key=name, value=owner) for name, owner in conflict_owners.items()],
            pending=pending,
            forwarded=forwarded,
        )
