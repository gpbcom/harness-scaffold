from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class ClaimReader:
    """Reads the blocked-by entries ``<path>: <change>`` of a hand-off into claims (BR-F5-15).

    Attributes:
        TESTS_AGENT (ClassVar[str]): The agent kind that writes the tests.
        NODE_SEPARATOR (ClassVar[str]): What separates the path of a node id from the name of its test.
        OPENING (ClassVar[str]): The characters removed before a node id.
        CLOSING (ClassVar[str]): The characters removed after a node id.
        tasks (List[PlanTask]): The tasks of the plan, in plan order.
        ownership (FileOwnership): The one reading of the files of the tasks.
        router (FixRouter): The reader of the paths a text names.
        logger (Logger): The logger of the class.
    """

    TESTS_AGENT: ClassVar[str] = "test-writer"
    NODE_SEPARATOR: ClassVar[str] = "::"
    OPENING: ClassVar[str] = "`'\"(<{["
    CLOSING: ClassVar[str] = "`'\")>}.,;:!?"

    def __init__(
        self,
        tasks: Sequence[PlanTask],
        ownership: Optional[Mapping[str, Sequence[str]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the claims of a plan.

        Args:
            tasks (Sequence[PlanTask]): The tasks of the plan, in plan order.
            ownership (Optional[Mapping[str, Sequence[str]]]): The files of each task id, those of each task when
                ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tasks: List[PlanTask] = list(tasks)
        entries = ownership if ownership is not None else {task.id: list(task.files) for task in self.tasks}
        self.ownership = FileOwnership(entries)
        self.router = FixRouter(self.tasks, self.ownership)

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_of(self, word: str) -> Optional[str]:
        """Read one word as a test target.

        Args:
            word (str): One whitespace-separated word.

        Returns:
            Optional[str]: The node id or the test file the word names, ``None`` when it names neither.
        """
        path, separator, name = word.partition(self.NODE_SEPARATOR)
        found = self.router.files_named(path)
        if len(found) != 1 or not PurePosixPath(found[0]).suffix:
            self.logger.debug("The word %s names no file.", word)
            return None
        name = name.lstrip(self.OPENING).rstrip(self.CLOSING)
        if "[" not in name:
            name = name.rstrip("]")
        if separator and name:
            self.logger.debug("The word %s is a node id.", word)
            return f"{found[0]}{self.NODE_SEPARATOR}{name}"
        owned = any(self.ownership.owns(task.id, found[0]) for task in self.tasks if task.agent == self.TESTS_AGENT)
        self.logger.debug("The file %s belongs to a test-writer: %s.", found[0], owned)
        return found[0] if owned else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_of(self, change: str) -> Optional[str]:
        """Find the one test target a change names.

        Args:
            change (str): What to change, as the claim says it.

        Returns:
            Optional[str]: The first node id or test-writer file named, ``None`` when the change names none, a folder,
                a glob, a whole suite or a command.
        """
        for word in change.split():
            target = self._target_of(word)
            if target is not None:
                self.logger.debug("A change names the check %s.", target)
                return target
        self.logger.debug("A change names no check.")
        return None

    def read(self, task_id: str, entries: Sequence[str]) -> List[BlockerClaim]:
        """Read the blocked-by entries of a task into claims.

        Args:
            task_id (str): The id of the blocked task.
            entries (Sequence[str]): The entries of its hand-off.

        Returns:
            List[BlockerClaim]: The claims in entry order, the same file and change once.
        """
        claims: List[BlockerClaim] = []
        for entry in entries:
            head, _, rest = entry.partition(":")
            found = self.router.files_named(head)
            if found != [head.strip()]:
                found = self.router.files_named(entry)
            if not found:
                self.logger.warning("A blocking entry of task %s names no file, so it is left out.", task_id)
                continue
            change = rest.strip()
            claim = BlockerClaim(task=task_id, file=found[0], change=change, check=self.check_of(change))
            if claim not in claims:
                claims.append(claim)
        self.logger.info("Read %d claims of task %s.", len(claims), task_id)
        return claims

    def needs_proof(self, claim: BlockerClaim) -> bool:
        """Tell whether a claim must be proved before the file changes hands.

        Args:
            claim (BlockerClaim): The claim.

        Returns:
            bool: False when the blocked task already owns the file (BR-F5-15, Exceptions).
        """
        needed = not self.ownership.owns(claim.task, claim.file)
        self.logger.debug("A claim of %s on %s needs a proof: %s.", claim.task, claim.file, needed)
        return needed
