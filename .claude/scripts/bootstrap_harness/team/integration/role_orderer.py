from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.integration.integration_json import IntegrationJson
from bootstrap_harness.team.integration.models.exceptions import SETeamIntegrationError


class RoleOrderer:
    """The order in which the roles of a contract are integrated: their task dependencies (FL-F25-08, flow 2a).

    Attributes:
        NUMBER_PATTERN (re.Pattern[str]): The numbers of a task ID.
        values (IntegrationJson): The typed reading of JSON values.
        logger (Logger): Logger instance.
    """

    NUMBER_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"\d+")

    def __init__(self, values: Optional[IntegrationJson] = None, logger: Optional[Logger] = None) -> None:
        """Create the orderer.

        Args:
            values (Optional[IntegrationJson]): The typed reading. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.values = values if values else IntegrationJson()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _task_number(self, task: str) -> Tuple[int, ...]:
        """Return the numbers of a task ID, so that ``T2`` comes before ``T10``.

        Args:
            task (str): The task ID.

        Returns:
            Tuple[int, ...]: The numbers, ``T10`` giving ``(10,)``.
        """
        return tuple(int(number) for number in self.NUMBER_PATTERN.findall(task))

    ############################
    # Publicly Exposed Methods #
    ############################

    def task_roles(self, contract: JsonTypes.Object) -> Dict[str, str]:
        """Return the role of each task ID of the contract.

        Args:
            contract (JsonTypes.Object): The contract.

        Returns:
            Dict[str, str]: The role of each task.
        """
        self.logger.debug("Return the role of each task ID of the contract.")
        roles: Dict[str, str] = {}
        for task in self.values.list_of(contract.get("tasks")):
            if isinstance(task, dict):
                roles[self.values.text_of(task.get("id"))] = self.values.text_of(task.get("role"))
        return roles

    def order(self, contract: JsonTypes.Object) -> List[str]:
        """Return the roles with tasks in dependency order, ties broken by the smallest task number.

        Args:
            contract (JsonTypes.Object): The contract.

        Returns:
            List[str]: The roles, first to integrate first.

        Raises:
            SETeamIntegrationError: When a task depends on an unknown task, or the role dependencies form a cycle.
        """
        owners = self.task_roles(contract)
        first: Dict[str, Tuple[int, ...]] = {}
        before: Dict[str, Set[str]] = {}
        for task in self.values.list_of(contract.get("tasks")):
            if not isinstance(task, dict):
                continue
            role = owners[self.values.text_of(task.get("id"))]
            key = self._task_number(self.values.text_of(task.get("id")))
            first[role] = min(first[role], key) if role in first else key
            before.setdefault(role, set())
            for dependency in self.values.list_of(task.get("depends_on")):
                if self.values.text_of(dependency) not in owners:
                    message = f"Task {self.values.text_of(task.get('id'))} depends on the unknown task {dependency!r}."
                    self.logger.error(message)
                    raise SETeamIntegrationError(message)
                parent = owners[self.values.text_of(dependency)]
                if parent != role:
                    before[role].add(parent)
        ordered: List[str] = []
        while len(ordered) < len(first):
            ready = [role for role in first if role not in ordered and before[role] <= set(ordered)]
            if not ready:
                self.logger.error("The role dependencies of the contract form a cycle.")
                raise SETeamIntegrationError("The role dependencies of the contract form a cycle.")
            ordered.append(min(ready, key=lambda role: first[role]))
        self.logger.debug("The roles are integrated in the order %s.", ordered)
        return ordered
