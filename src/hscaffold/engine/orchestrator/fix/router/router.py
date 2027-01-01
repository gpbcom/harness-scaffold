from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Collection, Dict, List, Optional, Pattern, Sequence

# First-party imports
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.route.route import FixRoute
from hscaffold.model.engine.orchestrator.fix.routing.routing import FixRouting
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class FixRouter:
    """Sends each blocking problem to the owner of its files (REQ-T06-10).

    Attributes:
        PATH_PATTERN (ClassVar[Pattern[str]]): A path-like word: segments of letters, digits, ``.``, ``_`` and ``-``
            joined by ``/``, with a ``/`` or with a ``.`` inside its last segment, or a root dotfile (``.gitignore``).
        ASSUMPTION (ClassVar[str]): The assumption recorded for a blocking path no task owns.
        UNNAMED (ClassVar[str]): The assumption recorded for a blocker that names no file.
        DECORATION (ClassVar[str]): The characters removed after a word, and before it but for ``.``.
        POSITION (ClassVar[Pattern[str]]): A trailing ``:<line>`` or ``:<line>:<column>``.
        tasks (List[PlanTask]): The tasks of the plan, in plan order.
        ownership (FileOwnership): The one reading of the files of the tasks.
        logger (Logger): The logger of the class.

    Notes:
        - The same input always gives an equal result.
        - **A path no entry matches goes to its closest owner, never to a guessed one.**
    """

    PATH_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"(?:[A-Za-z0-9._-]+/)+[A-Za-z0-9._-]+|(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9_-]+\.[A-Za-z0-9._-]+"
        r"|\.[A-Za-z0-9_-][A-Za-z0-9._-]*"
    )
    ASSUMPTION: ClassVar[str] = "The blocking path {path} matches no file of the plan, so no task fixes it."
    UNNAMED: ClassVar[str] = "A blocker of {source} names no file of the plan, so no task fixes it."
    DECORATION: ClassVar[str] = "`'\"()[]{}<>,;:!?."
    POSITION: ClassVar[Pattern[str]] = re.compile(r"(?::\d+){1,2}$")

    def __init__(
        self,
        tasks: Sequence[PlanTask],
        ownership: Optional[FileOwnership] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the router of a plan.

        Args:
            tasks (Sequence[PlanTask]): The tasks of the plan, in plan order.
            ownership (Optional[FileOwnership]): The reading of the files, built from the tasks when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tasks: List[PlanTask] = list(tasks)
        self.ownership = ownership if ownership else FileOwnership({task.id: list(task.files) for task in self.tasks})

    ############################
    # Internal Helpers Methods #
    ############################

    def _clean(self, word: str) -> str:
        """Remove the decoration and the position around a word.

        Args:
            word (str): One whitespace-separated word.

        Returns:
            str: The word without surrounding punctuation, leading ``./`` and trailing line and column, its leading
                dot kept.
        """
        cleaned = word.lstrip(self.DECORATION.replace(".", "")).rstrip(self.DECORATION)
        cleaned = self.POSITION.sub("", cleaned).rstrip(self.DECORATION)
        while cleaned.startswith("./"):
            cleaned = cleaned[2:]
        self.logger.debug("Cleaned the word %s to %s.", word, cleaned)
        return cleaned

    def _owner_of(self, file: str) -> Optional[str]:
        """Find the owner of a file, else its closest owner.

        Args:
            file (str): The relative POSIX path.

        Returns:
            Optional[str]: The task id, ``None`` when no task owns or is closest to the file.
        """
        owner = self.ownership.owner(file)
        if owner is not None:
            self.logger.debug("File %s is owned by %s.", file, owner)
            return owner
        closest = self.ownership.closest(file)
        self.logger.debug("File %s matches no entry, its closest owner is %s.", file, closest)
        return closest

    ############################
    # Publicly Exposed Methods #
    ############################

    def files_named(self, text: str) -> List[str]:
        """List the path-like words of a text.

        Args:
            text (str): The text.

        Returns:
            List[str]: The paths in order, each once, without decoration or position, and none with a ``..`` segment.
        """
        found: List[str] = []
        for word in text.split():
            cleaned = self._clean(word)
            if self.PATH_PATTERN.fullmatch(cleaned) and ".." not in cleaned.split("/") and cleaned not in found:
                found.append(cleaned)
        self.logger.debug("Found %d files in a text.", len(found))
        return found

    def split(self, blocker: FixBlocker) -> List[FixBlocker]:
        """Split a blocker into one blocker per file.

        Args:
            blocker (FixBlocker): The blocker.

        Returns:
            List[FixBlocker]: The blocker itself when it has a file, else one copy per file its text names.
        """
        if blocker.file:
            return [blocker]
        files = self.files_named(blocker.text)
        self.logger.debug("A blocker of %s splits into %d files.", blocker.source, len(files))
        return [blocker.model_copy(update={"file": file}) for file in files]

    def route(self, blockers: Sequence[FixBlocker], ran: Collection[str]) -> FixRouting:
        """Send each blocker to the owner of its file.

        Args:
            blockers (Sequence[FixBlocker]): The blocking problems.
            ran (Collection[str]): The ids of the tasks that ran.

        Returns:
            FixRouting: The blockers to fix now, those kept for an owner that has not run, and the assumptions.
        """
        routes: Dict[str, List[FixBlocker]] = {}
        kept: Dict[str, List[FixBlocker]] = {}
        assumptions: List[str] = []
        for blocker in blockers:
            parts = self.split(blocker)
            if not parts:
                message = self.UNNAMED.format(source=blocker.source)
                if message not in assumptions:
                    self.logger.warning("%s", message)
                    assumptions.append(message)
                continue
            for part in parts:
                file = part.file or ""
                owner = self._owner_of(file)
                if owner is None:
                    message = self.ASSUMPTION.format(path=file)
                    if message not in assumptions:
                        self.logger.warning("%s", message)
                        assumptions.append(message)
                    continue
                target = routes if owner in ran else kept
                target.setdefault(owner, []).append(part)
                self.logger.debug("Blocker of %s on %s goes to %s.", part.source, file, owner)
        order = [task.id for task in self.tasks]
        ordered_routes = {task_id: routes[task_id] for task_id in order if task_id in routes}
        ordered_kept = {task_id: kept[task_id] for task_id in order if task_id in kept}
        self.logger.info(
            "Routed %d blockers: %d tasks to fix, %d kept, %d assumptions.",
            len(blockers),
            len(ordered_routes),
            len(ordered_kept),
            len(assumptions),
        )
        return FixRouting(
            routes=[FixRoute(task_id=task_id, blockers=found) for task_id, found in ordered_routes.items()],
            kept=[FixRoute(task_id=task_id, blockers=found) for task_id, found in ordered_kept.items()],
            assumptions=assumptions,
        )

    def only_own(self, task_id: str, blocked_by: Sequence[str]) -> bool:
        """Tell whether every blocking entry names only files of one task.

        Args:
            task_id (str): The task id.
            blocked_by (Sequence[str]): The entries a task reports as blocking it.

        Returns:
            bool: True when there is an entry, each names a file, and every file named is owned by the task.
        """
        if not blocked_by:
            self.logger.debug("Task %s has no blocking entry.", task_id)
            return False
        for entry in blocked_by:
            files = self.files_named(entry)
            if not files or not all(self.ownership.owns(task_id, file) for file in files):
                self.logger.debug("An entry of task %s is not about its own files.", task_id)
                return False
        self.logger.info("Every blocking entry of task %s names its own files.", task_id)
        return True
