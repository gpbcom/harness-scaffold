from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class ContractChecker:
    """Check a work contract: its field rules (E-F25-19) and its overlaps and gaps (BR-F25-22, UC-F25-29).

    Attributes:
        ROLES (List[str]): The six roles a task may go to.
        EVIDENCE (List[str]): The four items every handoff evidence holds.
        CRITERIA_MIN (int): The fewest acceptance criteria a contract has.
        CRITERIA_MAX (int): The most acceptance criteria a contract has.
        TESTER (str): The role of the failing test of a bug.
        IMPLEMENTERS (List[str]): The roles of the fix of a bug.
        logger (Logger): Logger instance.
    """

    ROLES: ClassVar[List[str]] = [
        "Architect",
        "Backend Engineer",
        "Frontend Engineer",
        "Test Engineer",
        "Code Reviewer",
        "Release Engineer",
    ]
    EVIDENCE: ClassVar[List[str]] = ["commits", "changed files", "checks with exit codes", "blockers"]
    CRITERIA_MIN: ClassVar[int] = 1
    CRITERIA_MAX: ClassVar[int] = 20
    TESTER: ClassVar[str] = "Test Engineer"
    IMPLEMENTERS: ClassVar[List[str]] = ["Backend Engineer", "Frontend Engineer"]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the checker.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _list(self, value: JsonTypes.Value) -> List:
        """Return the value when it is a list, else an empty list.

        Args:
            value (JsonTypes.Value): Any field of a contract.

        Returns:
            List: The list.
        """
        return value if isinstance(value, list) else []

    def _dict(self, value: JsonTypes.Value) -> Dict:
        """Return the value when it is a dictionary, else an empty one.

        Args:
            value (JsonTypes.Value): Any field of a contract.

        Returns:
            Dict: The dictionary.
        """
        return value if isinstance(value, dict) else {}

    def _tasks(self, contract: Dict) -> List[Dict]:
        """Return the tasks of the contract that are dictionaries.

        Args:
            contract (Dict): The contract.

        Returns:
            List[Dict]: The tasks.
        """
        return [task for task in self._list(contract.get("tasks")) if isinstance(task, dict)]

    def _has_cycle(self, tasks: List[Dict]) -> bool:
        """Tell whether the dependencies of the tasks hold a cycle, by removing tasks with no pending dependency.

        Args:
            tasks (List[Dict]): The tasks.

        Returns:
            bool: ``True`` when the dependencies form a cycle.
        """
        self.logger.debug("Tell whether the dependencies of the tasks hold a cycle.")
        pending: Dict[str, Set[str]] = {}
        for task in tasks:
            pending[str(task.get("id"))] = {str(dep) for dep in self._list(task.get("depends_on"))}
        known = set(pending)
        for name in pending:
            pending[name] &= known
        while pending:
            ready = [name for name, deps in pending.items() if not deps]
            if not ready:
                return True
            for name in ready:
                del pending[name]
            for deps in pending.values():
                deps.difference_update(ready)
        return False

    def _field_errors(self, contract: Dict) -> List[str]:
        """Return the sentences naming each field rule the contract breaks.

        Args:
            contract (Dict): The contract.

        Returns:
            List[str]: The sentences.
        """
        errors: List[str] = []
        criteria = self._list(contract.get("acceptance_criteria"))
        if not self.CRITERIA_MIN <= len(criteria) <= self.CRITERIA_MAX:
            errors.append(
                f"The contract has {len(criteria)} acceptance criteria. "  # noqa: E501
                f"It must have from {self.CRITERIA_MIN} to {self.CRITERIA_MAX}."
            )
        tasks = self._tasks(contract)
        ids = {str(task.get("id")) for task in tasks}
        for task in tasks:
            name = str(task.get("id"))
            role = task.get("role")
            if not role:
                errors.append(
                    f"Task {name} has no role. "  # noqa: E501
                    "Each task goes to one of the six roles."
                )
            elif role not in self.ROLES:
                errors.append(
                    f"Task {name} has the unknown role {role!r}. "  # noqa: E501
                    "Each task goes to one of the six roles."
                )
            for dependency in self._list(task.get("depends_on")):
                if dependency not in ids:
                    errors.append(f"Task {name} depends on the unknown task {dependency}.")
        if self._has_cycle(tasks):
            errors.append(
                "The tasks have a dependency cycle. "  # noqa: E501
                "Their dependencies must form no cycle."
            )
        if not self._list(contract.get("required_checks")):
            errors.append(
                "The contract has no required check. "  # noqa: E501
                "It must name at least one."
            )
        evidence = self._list(contract.get("handoff_evidence"))
        for item in self.EVIDENCE:
            if item not in evidence:
                errors.append(
                    f"The handoff evidence lacks the item {item!r}. "  # noqa: E501
                    "It must hold all four items."
                )
        commit = contract.get("starting_commit")
        if not isinstance(commit, str) or not commit.strip():
            errors.append(
                "The starting commit is empty. "  # noqa: E501
                "It must name the commit the work starts from."
            )
        self.logger.debug("Found %d field errors in the contract.", len(errors))
        return errors

    def _ancestors(self, tasks: List[Dict], start: str) -> Set[str]:
        """Return every task that the task named ``start`` depends on, directly or not.

        Args:
            tasks (List[Dict]): The tasks.
            start (str): The ID of the task.

        Returns:
            Set[str]: The IDs of its ancestors.
        """
        self.logger.debug("Return every task that the task named ``start`` depends on, directly or not.")
        deps = {str(task.get("id")): [str(dep) for dep in self._list(task.get("depends_on"))] for task in tasks}
        seen: Set[str] = set()
        todo = list(deps.get(start, []))
        while todo:
            current = todo.pop()
            if current not in seen:
                seen.add(current)
                todo.extend(deps.get(current, []))
        return seen

    def _flag(self, kind: str, code: str, subject: str, roles: List[str], message: str) -> Dict:
        """Build one flag with no acceptance.

        Args:
            kind (str): ``overlap`` or ``gap``.
            code (str): The code of the flag.
            subject (str): What the flag is about.
            roles (List[str]): The roles concerned.
            message (str): The sentence that tells it.

        Returns:
            Dict: The flag.
        """
        return {
            "kind": kind,
            "code": code,
            "subject": subject,
            "roles": sorted(set(roles)),
            "message": message,
            "accepted": None,
        }

    def _overlap_flags(self, contract: Dict) -> List[Dict]:
        """Return one overlap flag for each path that two roles own.

        Args:
            contract (Dict): The contract.

        Returns:
            List[Dict]: The overlap flags.
        """
        self.logger.debug("Return one overlap flag for each path that two roles own.")
        owners: Dict[str, Set[str]] = {}
        for role, paths in self._dict(contract.get("file_ownership")).items():
            for path in self._list(paths):
                owners.setdefault(str(path), set()).add(str(role))
        flags: List[Dict] = []
        for path, roles in owners.items():
            if len(roles) > 1:
                names = " and ".join(sorted(roles))
                flags.append(
                    self._flag("overlap", "overlap", path, list(roles), f"The file {path} is owned by both {names}.")
                )
        return flags

    def _unowned_flags(self, contract: Dict) -> List[Dict]:
        """Return one gap for each file of the study note or of a task that no role owns.

        Args:
            contract (Dict): The contract.

        Returns:
            List[Dict]: The gap flags.
        """
        self.logger.debug("Return one gap for each file of the study note or of a task that no role owns.")
        owned = {
            str(path) for paths in self._dict(contract.get("file_ownership")).values() for path in self._list(paths)
        }
        users: Dict[str, Set[str]] = {}
        for path in self._list(self._dict(contract.get("study_note")).get("files")):
            users.setdefault(str(path), set())
        for task in self._tasks(contract):
            for path in self._list(task.get("files")):
                users.setdefault(str(path), set()).add(str(task.get("role")))
        flags: List[Dict] = []
        for path, roles in users.items():
            if path not in owned:
                known = [role for role in roles if role in self.ROLES]
                flags.append(self._flag("gap", "unowned-file", path, known, f"The file {path} is owned by no role."))
        return flags

    def _criterion_flags(self, contract: Dict) -> List[Dict]:
        """Return the gaps of the criteria that have no known task or no check.

        Args:
            contract (Dict): The contract.

        Returns:
            List[Dict]: The gap flags.
        """
        self.logger.debug("Return the gaps of the criteria that have no known task or no check.")
        ids = {str(task.get("id")) for task in self._tasks(contract)}
        flags: List[Dict] = []
        for criterion in self._list(contract.get("acceptance_criteria")):
            if not isinstance(criterion, dict):
                continue
            name = str(criterion.get("id"))
            names = [str(task) for task in self._list(criterion.get("tasks"))]
            if not names or any(task not in ids for task in names):
                message = f"The criterion {name} names no known task to build it."
                flags.append(self._flag("gap", "criterion-without-task", name, [], message))
            check = criterion.get("check")
            if not isinstance(check, str) or not check.strip():
                message = f"The criterion {name} has no check to prove it."
                flags.append(self._flag("gap", "criterion-without-check", name, [], message))
        return flags

    def _test_first_flags(self, contract: Dict) -> List[Dict]:
        """Return the gaps of a bug contract whose fix does not come after a failing test.

        Args:
            contract (Dict): The contract.

        Returns:
            List[Dict]: The gap flags.
        """
        self.logger.debug("Return the gaps of a bug contract whose fix does not come after a failing test.")
        tasks = self._tasks(contract)
        if contract.get("kind") != "bug" or not tasks:
            return []
        first = tasks[0]
        first_id = str(first.get("id"))
        if first.get("role") != self.TESTER or first.get("failing_test") is not True:
            message = f"The first task {first_id} of a bug must be a failing test of the {self.TESTER}."
            return [self._flag("gap", "fix-not-test-first", first_id, [self.TESTER], message)]
        flags: List[Dict] = []
        for task in tasks[1:]:
            role = str(task.get("role"))
            name = str(task.get("id"))
            if role in self.IMPLEMENTERS and first_id not in self._ancestors(tasks, name):
                message = f"The task {name} of the {role} must depend on the failing test {first_id}."
                flags.append(self._flag("gap", "fix-not-test-first", name, [role], message))
        return flags

    def _existing_accepted(self, contract: Dict) -> Dict[Tuple[str, str, str], JsonTypes.Value]:
        """Return the acceptance of each existing flag, by kind, code and subject.

        Args:
            contract (Dict): The contract.

        Returns:
            Dict[Tuple[str, str, str], JsonTypes.Value]: The acceptances.
        """
        self.logger.debug("Return the acceptance of each existing flag, by kind, code and subject.")
        found: Dict[Tuple[str, str, str], JsonTypes.Value] = {}
        for flag in self._list(contract.get("flags")):
            if isinstance(flag, dict) and flag.get("accepted"):
                found[(str(flag.get("kind")), str(flag.get("code")), str(flag.get("subject")))] = flag["accepted"]
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, contract: Dict) -> Dict[str, List]:
        """Check a work contract.

        Args:
            contract (Dict): The contract, in the shape of E-F25-19.

        Returns:
            Dict[str, List]: ``errors``, the field rules broken, and ``flags``, the overlaps and gaps, sorted by kind,
            code and subject. A gap keeps the ``accepted`` value of an equal existing flag, and an overlap never does.
        """
        errors = self._field_errors(contract)
        found = (
            self._overlap_flags(contract)
            + self._unowned_flags(contract)
            + self._criterion_flags(contract)
            + self._test_first_flags(contract)
        )
        accepted = self._existing_accepted(contract)
        unique: Dict[Tuple[str, str, str], Dict] = {}
        for flag in found:
            key = (flag["kind"], flag["code"], flag["subject"])
            if key in unique:
                continue
            previous: Optional[JsonTypes.Value] = accepted.get(key)
            if flag["kind"] == "gap" and previous:
                flag["accepted"] = previous
            unique[key] = flag
        self.logger.info("Checked the contract: %d errors and %d flags.", len(errors), len(unique))
        return {"errors": errors, "flags": [unique[key] for key in sorted(unique)]}
