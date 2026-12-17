from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.model.engine.orchestrator.worktree.integration.result.result import IntegrationResult


class WaveIntegration:
    """Integrates the hand-offs of one wave into the main checkout, in task order, without a commit.

    Attributes:
        checkout (Path): The resolved main checkout.
        ticket (str): The ticket identifier.
        handoffs (HandoffFile): The hand-offs of the ticket.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the integration.

    Notes:
        - Patches are applied with ``git apply``, never with ``--index``, ``--cached`` or ``--3way``.
        - **Nothing is committed or staged, and HEAD never moves.**
        - Paths are compared as posix strings relative to the checkout.
        - ``integrate()`` is a coroutine, because each Git call is one ``GitCommand`` awaited through ``GitProcess``.
    """

    def __init__(self, checkout: Path, ticket: str, logger: Optional[Logger] = None) -> None:
        """Create the integration.

        Args:
            checkout (Path): The main checkout.
            ticket (str): The ticket identifier.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.checkout = checkout.resolve()
        self.ticket = ticket
        self.handoffs = HandoffFile(checkout, ticket)
        self.git = GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _owner(self, name: str, task: str, ownership: Dict[str, List[str]]) -> str:
        """Find the task that owns a file.

        Args:
            name (str): The relative posix path.
            task (str): The task whose patch conflicts.
            ownership (Dict[str, List[str]]): The files each task owns.

        Returns:
            str: The first task listing the file, else ``task``.
        """
        return next((owner for owner, owned in ownership.items() if name in owned), task)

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

    async def _patch_files(self, patch: Path) -> List[str]:
        """Read the files a patch touches, both paths of a rename.

        Args:
            patch (Path): The patch file.

        Returns:
            List[str]: The distinct relative posix paths, in the order met.

        Raises:
            SEWorktreeGitFailedError: If Git cannot run or cannot read the patch.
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
            SEWorktreeGitFailedError: If Git cannot run.
        """
        self.logger.debug("Checking whether %s is new.", name)
        if (self.checkout / name).exists():
            return False
        code, _ = await self.git.probe(["cat-file", "-e", f"HEAD:{name}"], self.checkout)
        return code != 0

    async def _is_appended(self, task: str, name: str, ownership: Dict[str, List[str]]) -> bool:
        """Tell whether a new file sits beside an owned file and is owned by no other task.

        Args:
            task (str): The task identifier.
            name (str): The relative posix path.
            ownership (Dict[str, List[str]]): The files each task owns.

        Returns:
            bool: ``True`` when the file may be appended to the task.

        Raises:
            SEWorktreeGitFailedError: If Git cannot run.
        """
        folder = name.rpartition("/")[0]
        self.logger.debug("Checking whether %s may be appended to task %s.", name, task)
        if not any(owned.rpartition("/")[0] == folder for owned in ownership.get(task, [])):
            return False
        if any(name in owned for other, owned in ownership.items() if other != task):
            return False
        return await self._is_new(name)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def integrate(self, tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult:
        """Integrate the hand-offs of a wave, stopping at the first patch that does not apply.

        Args:
            tasks (List[str]): The task identifiers of the wave, in task order.
            ownership (Dict[str, List[str]]): Each task mapped to the relative posix paths it owns.

        Returns:
            IntegrationResult: The tasks integrated, refused and pending, and the conflict if any.

        Raises:
            SEHandoffMissingError: If a task has no saved hand-off.
            SEHandoffUnreadableError: If a hand-off record cannot be read.
            SEWorktreeGitFailedError: If Git cannot run.
        """
        integrated: List[str] = []
        refused: Dict[str, List[str]] = {}
        appended: Dict[str, List[str]] = {}
        conflict_task: Optional[str] = None
        conflict_owners: Dict[str, str] = {}
        pending: List[str] = []
        for position, task in enumerate(tasks):
            await self.handoffs.load(task)
            patch = await self.handoffs.patch_path(task)
            files = await self._patch_files(patch)
            owned = set(ownership.get(task, []))
            foreign: List[str] = []
            for name in files:
                if name in owned:
                    continue
                if await self._is_appended(task, name, ownership):
                    appended.setdefault(task, []).append(name)
                    self.logger.info("Appended %s to task %s.", name, task)
                else:
                    foreign.append(name)
            if foreign:
                refused[task] = sorted(foreign)
                appended.pop(task, None)
                self.logger.warning("Refused the hand-off of task %s: %s.", task, ", ".join(sorted(foreign)))
                continue
            if files:
                code, stderr = await self.git.probe(["apply", "--check", "--binary", str(patch)], self.checkout)
                if code != 0:
                    conflict_task = task
                    conflict_owners = {
                        name: self._owner(name, task, ownership) for name in self._conflict_files(files, stderr)
                    }
                    pending = list(tasks[position + 1 :])
                    self.logger.warning("The patch of task %s does not apply: %s.", task, sorted(conflict_owners))
                    break
                await self.git.call(["apply", "--binary", str(patch)], self.checkout)
            integrated.append(task)
            await self.handoffs.remove(task)
            self.logger.info("Integrated task %s.", task)
        return IntegrationResult(
            integrated=integrated,
            refused=refused,
            appended=appended,
            conflict_task=conflict_task,
            conflict_owners=conflict_owners,
            pending=pending,
        )
