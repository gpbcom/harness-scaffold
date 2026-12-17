from __future__ import annotations

# Standard library imports
import hashlib
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalPlanInvalid


class JournalPlanDigest:
    """Computes the digests of a plan and of its tasks, which the run journal records (E-F5-03).

    Attributes:
        PREFIX (ClassVar[str]): The prefix of every digest.
        ACTION (ClassVar[str]): The action a bad plan suggests.
        logger (Logger): The logger of the digest.

    Notes:
        - The key order and the whitespace of the json block do not count, and the task order does.
        - **Nothing of a task's content is logged**, only ids and counts.
    """

    PREFIX: ClassVar[str] = "sha256:"
    ACTION: ClassVar[str] = "Give every task of the plan one distinct, non-empty string id."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the digest calculator.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check(self, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]:
        """Check that every task has a distinct non-empty string id.

        Args:
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            List[str]: The ids of the tasks, in plan order.

        Raises:
            SEJournalPlanInvalid: If an id is missing, empty, not a string or used twice.
        """
        ids: List[str] = []
        for position, task in enumerate(tasks):
            task_id = task.get("id")
            if not isinstance(task_id, str) or not task_id.strip():
                self.logger.error("The plan task at position %d has no non-empty string id.", position)
                raise SEJournalPlanInvalid(
                    f"The plan task at position {position} has no non-empty string id.",
                    self.ACTION,
                )
            if task_id in ids:
                self.logger.error("The plan holds the task id %s twice.", task_id)
                raise SEJournalPlanInvalid(f"The plan holds the task id {task_id} twice.", self.ACTION)
            ids.append(task_id)
        self.logger.debug("Checked the ids of %d plan tasks.", len(ids))
        return ids

    ############################
    # Publicly Exposed Methods #
    ############################

    def canonical(self, value: JsonValue) -> str:
        """Write a value as canonical json: sorted keys, no whitespace, non-ASCII letters kept.

        Args:
            value (JsonValue): The value to write.

        Returns:
            str: The canonical json text.
        """
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    def digest(self, value: JsonValue) -> str:
        """Compute the digest of a value.

        Args:
            value (JsonValue): The value to digest.

        Returns:
            str: ``sha256:`` then the 64 lowercase hexadecimal characters of the canonical json.
        """
        result = self.PREFIX + hashlib.sha256(self.canonical(value).encode("utf-8")).hexdigest()
        self.logger.debug("Computed a digest of %s.", result)
        return result

    def task_digests(self, tasks: Sequence[Dict[str, JsonValue]]) -> Dict[str, str]:
        """Compute the digest of each task of a plan.

        Args:
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            Dict[str, str]: The digest of each task id, in plan order.

        Raises:
            SEJournalPlanInvalid: If an id is missing, empty, not a string or used twice.
        """
        ids = self._check(tasks)
        self.logger.debug("Digesting %d plan tasks one by one.", len(ids))
        return {task_id: self.digest(task) for task_id, task in zip(ids, tasks, strict=True)}

    def plan_digest(self, tasks: Sequence[Dict[str, JsonValue]]) -> str:
        """Compute the digest of a whole plan.

        Args:
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            str: The digest of the list of tasks, so that the task order counts.

        Raises:
            SEJournalPlanInvalid: If an id is missing, empty, not a string or used twice.
        """
        self._check(tasks)
        self.logger.debug("Digesting a plan of %d tasks.", len(tasks))
        return self.digest(list(tasks))
