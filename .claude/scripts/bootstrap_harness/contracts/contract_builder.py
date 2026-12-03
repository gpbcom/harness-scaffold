from __future__ import annotations

# Standard library imports
from copy import deepcopy
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple, cast

# First-party imports
from bootstrap_harness.contracts.models.exceptions import SEContractRefusedError
from bootstrap_harness.models.json_types import JsonTypes


class ContractBuilder:
    """Build the Draft work contract of a ticket from the architect's task graph (UC-F25-29).

    Attributes:
        APPROVAL_LABEL (str): The label of a ticket that still awaits the maintainer's approval.
        TEST_ROLE (str): The role of the failing test of a bug.
        FIX_ROLES (Tuple[str, str]): The roles of the fix of a bug.
        DEFAULT_EVIDENCE (List[str]): What a worker hands off.
        logger (Logger): Logger instance.

    Notes:
        The class only builds. The check of the contract (overlaps and gaps) and the run of each task's check belong
        to other classes.
    """

    APPROVAL_LABEL: ClassVar[str] = "needs-maintainer-approval"
    TEST_ROLE: ClassVar[str] = "Test Engineer"
    FIX_ROLES: ClassVar[Tuple[str, str]] = ("Backend Engineer", "Frontend Engineer")
    DEFAULT_EVIDENCE: ClassVar[List[str]] = ["commits", "changed files", "checks with exit codes", "blockers"]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_inputs(self, ticket: JsonTypes.Object, study_note: Optional[Dict[str, List[str]]], commit: str) -> None:
        """Refuse the inputs that forbid any contract (BR-F25-07, UC-F25-29 errors 1e and 2e).

        Args:
            ticket (JsonTypes.Object): The ticket.
            study_note (Optional[Dict[str, List[str]]]): The study note.
            commit (str): The starting commit.

        Raises:
            SEContractRefusedError: When the ticket awaits approval, the study note is missing or the commit is empty.
        """
        if self.APPROVAL_LABEL in list(ticket.get("labels") or []):  # type: ignore[arg-type]
            self.logger.error("Ticket %s still carries %s.", ticket.get("id"), self.APPROVAL_LABEL)
            raise SEContractRefusedError(f"Ticket {ticket.get('id')} still carries {self.APPROVAL_LABEL}.")
        if not study_note or not study_note.get("pages") or not study_note.get("files"):
            self.logger.error("The study note of ticket %s is missing or cites nothing.", ticket.get("id"))
            raise SEContractRefusedError(
                "The study note is missing or cites nothing. "  # noqa: E501
                "Write the study first."
            )
        if not str(commit).strip():
            self.logger.error("The starting commit of ticket %s is empty.", ticket.get("id"))
            raise SEContractRefusedError("The starting commit is empty.")

    def _tasks(self, graph: List[JsonTypes.Object], roles: Dict[str, str]) -> List[JsonTypes.Object]:
        """Turn the graph's tasks into contract tasks, each with the role of its agent.

        Args:
            graph (List[JsonTypes.Object]): The architect's tasks.
            roles (Dict[str, str]): The role of each agent.

        Returns:
            List[JsonTypes.Object]: The contract tasks.

        Raises:
            SEContractRefusedError: When an agent has no role.
        """
        tasks: List[JsonTypes.Object] = []
        for node in graph:
            agent = str(node["agent"])
            if agent not in roles:
                self.logger.error("The agent %s of task %s has no role.", agent, node["id"])
                raise SEContractRefusedError(f"The agent {agent} of task {node['id']} has no role.")
            tasks.append(
                {
                    "id": node["id"],
                    "title": node["title"],
                    "role": roles[agent],
                    "depends_on": list(node.get("depends_on") or []),  # type: ignore[arg-type]
                    "files": list(node.get("files") or []),  # type: ignore[arg-type]
                    "check": node["done_when"],
                    "failing_test": False,
                }
            )
        self.logger.debug("Turned %d graph tasks into contract tasks.", len(tasks))
        return tasks

    def _reaches(self, tasks: Dict[str, JsonTypes.Object], start: str, target: str) -> bool:
        """Tell whether ``start`` depends on ``target``, directly or transitively.

        Args:
            tasks (Dict[str, JsonTypes.Object]): The tasks by ID.
            start (str): The ID of the task that depends.
            target (str): The ID of the task depended on.

        Returns:
            bool: ``True`` when ``start`` reaches ``target``.
        """
        self.logger.debug("Tell whether ``start`` depends on ``target``, directly or transitively.")
        seen: Set[str] = set()
        pending = [start]
        while pending:
            current = pending.pop()
            for dependency in list(tasks[current]["depends_on"]):  # type: ignore[arg-type]
                if dependency == target:
                    return True
                if dependency in tasks and dependency not in seen:
                    seen.add(dependency)
                    pending.append(dependency)
        return False

    def _test_first(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]:
        """Put the first Test Engineer task first and make the fixes depend on it (a bug).

        Args:
            tasks (List[JsonTypes.Object]): The contract tasks.

        Returns:
            List[JsonTypes.Object]: The tasks, the failing test first.
        """
        first = next((task for task in tasks if task["role"] == self.TEST_ROLE), None)
        if first is None:
            self.logger.debug("The bug has no Test Engineer task to put first.")
            return tasks
        first["failing_test"] = True
        ordered = [first] + [task for task in tasks if task is not first]
        by_id = {str(task["id"]): task for task in ordered}
        for task in ordered:
            if task["role"] in self.FIX_ROLES and not self._reaches(by_id, str(task["id"]), str(first["id"])):
                task["depends_on"] = [*list(task["depends_on"]), first["id"]]  # type: ignore[arg-type]
        return ordered

    def _ownership(self, tasks: List[JsonTypes.Object]) -> Dict[str, List[str]]:
        """Give each role the sorted union of its tasks' files. A shared file stays under both roles.

        Args:
            tasks (List[JsonTypes.Object]): The contract tasks.

        Returns:
            Dict[str, List[str]]: The files of each role.
        """
        self.logger.debug("Give each role the sorted union of its tasks' files.")
        files: Dict[str, Set[str]] = {}
        for task in tasks:
            files.setdefault(str(task["role"]), set()).update(task["files"])  # type: ignore[arg-type]
        return {role: sorted(paths) for role, paths in sorted(files.items())}

    def _required_checks(self, tasks: List[JsonTypes.Object]) -> List[str]:
        """List the tasks' checks in order, without duplicates.

        Args:
            tasks (List[JsonTypes.Object]): The contract tasks.

        Returns:
            List[str]: The checks.
        """
        self.logger.debug("List the tasks' checks in order, without duplicates.")
        checks: List[str] = []
        for task in tasks:
            if str(task["check"]) not in checks:
                checks.append(str(task["check"]))
        return checks

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(
        self,
        graph: List[JsonTypes.Object],
        ticket: JsonTypes.Object,
        study_note: Optional[Dict[str, List[str]]],
        roles: Dict[str, str],
        starting_commit: str,
        owner: str,
        base_branch: str = "develop",
    ) -> JsonTypes.Object:
        """Build the Draft contract of a ticket.

        Args:
            graph (List[JsonTypes.Object]): The architect's tasks (id, title, agent, depends_on, files, done_when).
            ticket (JsonTypes.Object): The ticket (id, kind, labels, acceptance_criteria, shared_contracts).
            study_note (Optional[Dict[str, List[str]]]): The study note, with its ``pages`` and ``files``.
            roles (Dict[str, str]): The role of each agent.
            starting_commit (str): The commit the work starts from.
            owner (str): The person who owns the contract.
            base_branch (str): The branch the work is merged into.

        Returns:
            JsonTypes.Object: The contract, in state Draft at version 1, with no flag: the check sets them.

        Raises:
            SEContractRefusedError: When the ticket awaits approval, the study note is missing or empty, an agent has
                no role or the starting commit is empty.
        """
        self._check_inputs(ticket, study_note, starting_commit)
        tasks = self._tasks(deepcopy(graph), roles)
        kind = str(ticket.get("kind", "feature"))
        if kind == "bug":
            tasks = self._test_first(tasks)
        self.logger.info("Built the Draft contract of ticket %s with %d tasks.", ticket["id"], len(tasks))
        contract = {
            "ticket": ticket["id"],
            "kind": kind,
            "study_note": deepcopy(study_note),
            "starting_commit": starting_commit,
            "base_branch": base_branch,
            "acceptance_criteria": deepcopy(ticket.get("acceptance_criteria", [])),
            "shared_contracts": deepcopy(ticket.get("shared_contracts", [])),
            "file_ownership": self._ownership(tasks),
            "tasks": tasks,
            "required_checks": self._required_checks(tasks),
            "handoff_evidence": list(self.DEFAULT_EVIDENCE),
            "flags": [],
            "version": 1,
            "state": "Draft",
            "proposed_on": None,
            "approval": None,
            "owner": owner,
            "history": [],
            "audit": [],
        }
        return cast(JsonTypes.Object, contract)
