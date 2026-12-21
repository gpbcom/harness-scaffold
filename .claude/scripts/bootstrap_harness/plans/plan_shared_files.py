from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.models.json_types import JsonTypes


class PlanSharedFiles:
    """The owners a plan gives the shared files its tasks change: READMEs and lock files (TKT-4, LV-P0-02).

    Attributes:
        README (str): The name of a folder's README.
        LOCK_PAIRS (Tuple[Tuple[str, str], ...]): Each root manifest with the lock file it rewrites.
        TICKETS (str): The folder of the tickets' own documents, which no README rule covers.
        derived (DerivedFiles): Finds the README folders above the plan's files and the container folders.
        logger (Logger): Logger instance.

    Notes:
        - **Every README folder above the plan's files that holds a project of its own has a task owning its
          ``README.md``** (TKT-29): in P0, five runs stopped for a plan change on a README no task owned.
        - **No task needs to own a graph** (TKT-29, L-144): the graphs are drawn when the phase ends, never by a
          ticket, so a ``.graphify/`` file is derived and a plan that names one holds nothing.
        - A container folder's README is left out: its README text is shared by every ticket below it, so that
          holding it in every plan would run those tickets one at a time (TKT-16). A task blocked by it is given it at
          run time (``ticket_tree.py adopt``).
        - **A root manifest and its lock file belong to the same task, when both are owned**: a task that changes
          ``pyproject.toml`` rewrites ``uv.lock``, and another task's lock would block it.
        - Without a git tree, no README folder is found, and only the lock files are checked.
    """

    README: ClassVar[str] = "README.md"
    LOCK_PAIRS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("pyproject.toml", "uv.lock"),
        ("package.json", "pnpm-lock.yaml"),
    )
    TICKETS: ClassVar[str] = "docs/tickets/"

    def __init__(self, derived: Optional[DerivedFiles] = None, logger: Optional[Logger] = None) -> None:
        """Create the check of a plan's shared files.

        Args:
            derived (Optional[DerivedFiles]): Finds the README and container folders. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.derived = derived if derived else DerivedFiles()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self, task: JsonTypes.Object) -> List[str]:
        """Return the files a task lists.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            List[str]: Its files, without a leading ``./``.
        """
        files = task.get("files")
        if not isinstance(files, list):
            return []
        return [name.strip().removeprefix("./") for name in files if isinstance(name, str) and name.strip()]

    def _covers(self, entry: str, name: str) -> bool:
        """Tell whether a file entry of a task covers a path: the path itself, or a folder above it.

        Args:
            entry (str): The entry, a file or a folder.
            name (str): The path.

        Returns:
            bool: True when the entry covers the path.
        """
        bare = entry.rstrip("/")
        return bare == name or name.startswith(f"{bare}/")

    def _owners(self, tasks: List[JsonTypes.Object], name: str) -> List[str]:
        """Return the IDs of the tasks whose files cover a path.

        Args:
            tasks (List[JsonTypes.Object]): The plan's tasks.
            name (str): The path.

        Returns:
            List[str]: The task IDs, in the plan's order.
        """
        return [str(task.get("id")) for task in tasks if any(self._covers(e, name) for e in self._files(task))]

    def _readme_problems(self, root: Path, tasks: List[JsonTypes.Object]) -> List[str]:
        """Return the README folders above the plan's files whose README no task owns.

        Args:
            root (Path): The repository root.
            tasks (List[JsonTypes.Object]): The plan's tasks.

        Returns:
            List[str]: One problem per folder.
        """
        files = [name for task in tasks for name in self._files(task) if not name.startswith(self.TICKETS)]
        if not files:
            return []
        containers = set(self.derived.container_folders(root))
        problems: List[str] = []
        for folder in self.derived.readme_folders_above(files, root):
            readme = f"{folder}/{self.README}"
            if folder not in containers and not self._owners(tasks, readme):
                problems.append(
                    f"no task owns {readme}, the README of a folder the plan changes: give it to the doc-writer "
                    "task after the code (TKT-29, LV-P0-02)."
                )
        self.logger.debug("%d READMEs of the plan have no owner.", len(problems))
        return problems

    def _lock_problems(self, tasks: List[JsonTypes.Object]) -> List[str]:
        """Return the root manifests and lock files owned by different tasks.

        Args:
            tasks (List[JsonTypes.Object]): The plan's tasks.

        Returns:
            List[str]: One problem per pair.
        """
        problems: List[str] = []
        for manifest, lock in self.LOCK_PAIRS:
            manifest_owners, lock_owners = self._owners(tasks, manifest), self._owners(tasks, lock)
            if manifest_owners and lock_owners and not set(manifest_owners) & set(lock_owners):
                problems.append(
                    f"{manifest} belongs to {', '.join(manifest_owners)} and {lock} to {', '.join(lock_owners)}: "
                    f"the task that changes {manifest} rewrites {lock}, so give both to it (TKT-4, LV-P0-02)."
                )
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_shared_files(self, root: Path, tasks: List[JsonTypes.Object]) -> List[str]:
        """Check that each shared file the plan's tasks change has the owner it needs.

        Args:
            root (Path): The repository root.
            tasks (List[JsonTypes.Object]): The plan's tasks.

        Returns:
            List[str]: The problems found, the READMEs first.
        """
        problems = self._readme_problems(root, tasks) + self._lock_problems(tasks)
        self.logger.info("Checked the shared files of %d tasks: %d problems.", len(tasks), len(problems))
        return problems
