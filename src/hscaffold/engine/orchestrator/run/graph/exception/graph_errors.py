from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEGraphError(SEError):
    """Base class for every refusal of a task graph.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused graph, ``ExitCode.USAGE``.
        task_ids (List[str]): The ids of the tasks the refusal is about.
        field (Optional[str]): The plan field named, or ``None`` when none.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE

    def __init__(
        self,
        cause: str,
        action: str,
        task_ids: Optional[List[str]] = None,
        field: Optional[str] = None,
    ) -> None:
        """Create one graph error from its cause, its action, its task ids and its field.

        Args:
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
            task_ids (Optional[List[str]]): The ids of the tasks the refusal is about.
            field (Optional[str]): The plan field named: ``id``, ``agent``, ``depends-on``, ``files`` or ``interface``.
        """
        self.task_ids: List[str] = list(task_ids) if task_ids else []
        self.field: Optional[str] = field
        super().__init__(cause, action)


class SEGraphAgentUnknown(SEGraphError):
    """Raised when a task names an agent that does not exist."""


class SEGraphCycle(SEGraphError):
    """Raised when the dependencies of the tasks form a cycle."""


class SEGraphDependencyUnknown(SEGraphError):
    """Raised when a task depends on a task that does not exist."""


class SEGraphEmpty(SEGraphError):
    """Raised when a task graph holds no task."""


class SEGraphFileShared(SEGraphError):
    """Raised when two tasks of one wave own the same file."""


class SEGraphInterfaceMissing(SEGraphError):
    """Raised when a tests task pins no interface."""


class SEGraphTaskDuplicated(SEGraphError):
    """Raised when two tasks have the same id."""


class SEGraphTestsMissing(SEGraphError):
    """Raised when the tests of a change are not written in the first wave."""
