from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.models.exceptions import SEVerificationError
from bootstrap_harness.verification.storage.verification_git import VerificationGit


class VerificationContract:
    """The work contract as a verification uses it.

    Attributes:
        APPROVED (str): The only state of a contract that is verified.
        git (VerificationGit): Asks git.
        logger (Logger): Logger instance.
    """

    APPROVED: ClassVar[str] = "Approved"

    def __init__(self, git: Optional[VerificationGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            git (Optional[VerificationGit]): Asks git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else VerificationGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self, message: str) -> SEVerificationError:
        """Build a refusal, to be logged and raised.

        Args:
            message (str): The reason.

        Returns:
            SEVerificationError: The error.
        """
        return SEVerificationError(message)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load_contract(self, path: Path) -> JsonTypes.Object:
        """Read a work contract and return it with the keys the verification uses.

        Args:
            path (Path): The contract file. Its JSON holds ``version``, ``state``, ``starting_commit``,
                ``required_checks`` (objects with a ``name`` and a ``command``, or the command alone as a string),
                ``acceptance_criteria`` and ``file_ownership``.

        Returns:
            JsonTypes.Object: The contract.

        Raises:
            SEVerificationError: When the contract cannot be read or has a required check with no name or command.
        """
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            refusal = self._fail(f"The contract {path} cannot be read: {type(error).__name__}.")
            self.logger.error("%s", refusal)
            raise refusal from error
        if not isinstance(data, dict):
            refusal = self._fail(f"The contract {path} is not a JSON object.")
            self.logger.error("%s", refusal)
            raise refusal
        checks: List[Dict[str, str]] = []
        for entry in data.get("required_checks") or []:
            if isinstance(entry, str) and entry.strip():
                checks.append({"name": entry, "command": entry})
            elif (
                isinstance(entry, dict) and isinstance(entry.get("name"), str) and isinstance(entry.get("command"), str)
            ):
                checks.append({"name": entry["name"], "command": entry["command"]})
            else:
                refusal = self._fail(f"The contract {path} has a required check with no name or no command.")
                self.logger.error("%s", refusal)
                raise refusal
        criteria: List[Dict[str, str]] = []
        for index, entry in enumerate(data.get("acceptance_criteria") or [], start=1):
            if isinstance(entry, dict):
                criteria.append(
                    {
                        "id": str(entry.get("id") or f"C{index}"),
                        "text": str(entry.get("text") or ""),
                        "check": str(entry.get("check") or ""),
                    }
                )
            else:
                criteria.append({"id": f"C{index}", "text": str(entry), "check": ""})
        return {
            "version": data.get("version"),
            "state": data.get("state"),
            "starting_commit": data.get("starting_commit"),
            "required_checks": checks,
            "acceptance_criteria": criteria,
            "file_ownership": data.get("file_ownership") or {},
        }

    def approved_contract(self, top: Path, path: str) -> JsonTypes.Object:
        """Load a contract and refuse it unless it is Approved and its starting commit exists.

        Args:
            top (Path): A checkout of the repository.
            path (str): The contract file.

        Returns:
            JsonTypes.Object: The contract.

        Raises:
            SEVerificationError: When the contract is not approved or its starting commit is unknown.
        """
        contract = self.load_contract(Path(path))
        if contract["state"] != self.APPROVED:
            refusal = self._fail(f"The contract is {contract['state']}, and only an Approved contract is verified.")
            self.logger.error("%s", refusal)
            raise refusal
        starting = str(contract["starting_commit"] or "")
        if not self.git.FULL_COMMIT.match(starting) or not self.git.commit_exists(top, starting):
            refusal = self._fail("The starting commit of the contract is not a commit of this repository.")
            self.logger.error("%s", refusal)
            raise refusal
        return contract

    def checks_of(self, contract: JsonTypes.Object) -> List[Dict[str, str]]:
        """Return the required checks of a loaded contract.

        Args:
            contract (JsonTypes.Object): The loaded contract.

        Returns:
            List[Dict[str, str]]: The checks.
        """
        value = contract["required_checks"]
        checks = [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []
        self.logger.debug("The contract requires %d checks.", len(checks))
        return checks

    def criteria_of(self, contract: JsonTypes.Object) -> List[Dict[str, str]]:
        """Return the acceptance criteria of a loaded contract that name one of its required checks.

        Args:
            contract (JsonTypes.Object): The loaded contract.

        Returns:
            List[Dict[str, str]]: The criteria.
        """
        names = {check["name"] for check in self.checks_of(contract)}
        value = contract["acceptance_criteria"]
        found = [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []
        criteria = [criterion for criterion in found if criterion["check"] in names]
        self.logger.debug("%d of %d criteria name a required check.", len(criteria), len(found))
        return criteria
