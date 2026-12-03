from __future__ import annotations

# Standard library imports
import json
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.contracts.contract_lifecycle import ContractLifecycle
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.models.exceptions import SETeamContractFactsError
from bootstrap_harness.team.models.work_contract_facts import WorkContractFacts


class ContractFacts:
    """The facts a worker needs from an approved work contract (BR-F25-22, BR-F25-24, UC-F25-31, D567).

    Attributes:
        lifecycle (ContractLifecycle): The lifecycle gate of the work contract.
        logger (Logger): Logger instance.

    Notes:
        This class is the only reader of T1.07's work contract in T1.10. It reuses the lifecycle gate of
        ``ContractLifecycle`` and never parses the contract rules a second time.
    """

    def __init__(self, lifecycle: Optional[ContractLifecycle] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            lifecycle (Optional[ContractLifecycle]): The lifecycle gate. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.lifecycle = lifecycle if lifecycle else ContractLifecycle()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_contract(self, path: str) -> JsonTypes.Object:
        """Read the contract file.

        Args:
            path (str): The contract file.

        Returns:
            JsonTypes.Object: The contract.

        Raises:
            SETeamContractFactsError: When the file cannot be read or is not a JSON object.
        """
        try:
            contract = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            self.logger.error("Cannot read the work contract %s.", path)
            raise SETeamContractFactsError(f"Cannot read the work contract {path}: {type(error).__name__}.") from error
        if not isinstance(contract, dict):
            self.logger.error("The work contract %s is not a JSON object.", path)
            raise SETeamContractFactsError(f"The work contract {path} is not a json object.")
        loaded: JsonTypes.Object = contract
        return loaded

    def _refuse_unapproved(self, contract: JsonTypes.Object) -> None:
        """Refuse a contract that is not Approved and unedited since its approval.

        Args:
            contract (JsonTypes.Object): The contract.

        Raises:
            SETeamContractFactsError: When the lifecycle gate refuses the contract.
        """
        verdict = self.lifecycle.gate(contract, [], ContractLifecycle.READY)
        if not verdict["may_start"]:
            self.logger.error("The work contract is not usable.")
            raise SETeamContractFactsError("The work contract is not usable. " + " ".join(verdict["reasons"]))

    def _resolve_commit(self, value: Optional[str], top: str) -> str:
        """Return the full sha of a commit.

        Args:
            value (Optional[str]): The commit.
            top (str): A checkout of the repository.

        Returns:
            str: The full sha.

        Raises:
            SETeamContractFactsError: When the contract has no starting commit or the commit does not resolve.
        """
        if not value:
            self.logger.error("The work contract has no starting commit.")
            raise SETeamContractFactsError("The work contract has no starting commit.")
        done = subprocess.run(
            ["git", "-C", top, "rev-parse", "--verify", f"{value}^{{commit}}"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if done.returncode != 0:
            self.logger.error("The starting commit %s does not resolve.", value)
            raise SETeamContractFactsError(f"The starting commit {value} does not resolve in {top}.")
        return done.stdout.strip()

    def _role_checks(self, checks: JsonTypes.Value, role: str) -> List[str]:
        """Return the checks of one role: its own list, or the contract-wide list.

        Args:
            checks (JsonTypes.Value): The ``required_checks`` of the contract.
            role (str): The role.

        Returns:
            List[str]: The checks.
        """
        self.logger.debug("Return the checks of one role.")
        if isinstance(checks, dict):
            return [str(check) for check in checks.get(role) or []]
        if isinstance(checks, list):
            return [str(check) for check in checks]
        return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def load_contract(self, path: str, top: str) -> WorkContractFacts:
        """Return the facts of an approved contract: ownership, tasks and checks per role, and the starting commit.

        Args:
            path (str): The contract file.
            top (str): A checkout of the repository.

        Returns:
            WorkContractFacts: The ownership, tasks and checks per role, and the starting commit.

        Raises:
            SETeamContractFactsError: When the file is unreadable, the contract is not Approved or the commit does
                not resolve.
        """
        contract = self._read_contract(path)
        self._refuse_unapproved(contract)
        owned = contract["file_ownership"]
        ownership = {
            str(role): [str(file) for file in files]
            for role, files in (owned.items() if isinstance(owned, dict) else [])
        }
        tasks: Dict[str, List[str]] = {}
        listed = contract.get("tasks") or []
        for task in listed if isinstance(listed, list) else []:
            tasks.setdefault(str(task["role"]), []).append(str(task["id"]))
        starting = contract.get("starting_commit")
        self.logger.debug("Read the facts of the work contract %s.", path)
        return WorkContractFacts(
            path=path,
            version=contract.get("version"),
            starting_commit=self._resolve_commit(starting if isinstance(starting, str) else None, top),
            ownership=ownership,
            tasks=tasks,
            required_checks={role: self._role_checks(contract.get("required_checks"), role) for role in tasks},
        )
