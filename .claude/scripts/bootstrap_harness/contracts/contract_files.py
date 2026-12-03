from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.contracts.models.exceptions import SEContractFileError
from bootstrap_harness.models.json_types import JsonTypes


class ContractFiles:
    """Read the json files the work contract command takes, and write the contract it makes.

    Attributes:
        JSON_BLOCK (re.Pattern[str]): A fenced json block of a ``PLAN.md``.
        roles_file (Path): The ``roles.json`` read when no ``--roles`` file is given.
        logger (Logger): Logger instance.

    Notes:
        Without ``--roles``, the role of each agent comes from ``.claude/roles.json`` (the roles of T1.05), where each
        active role lists its agents. A ``--roles`` file is a flat json object of agent to role and replaces that
        mapping.
    """

    JSON_BLOCK: ClassVar[re.Pattern[str]] = re.compile(r"^```json[ \t]*\n(.*?)\n```[ \t]*$", re.DOTALL | re.MULTILINE)

    def __init__(self, roles_file: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            roles_file (Path): The ``roles.json`` of the repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.roles_file = roles_file
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_json(self, path: str) -> JsonTypes.Value:
        """Read a json file, or fail with a sentence.

        Args:
            path (str): The file.

        Returns:
            JsonTypes.Value: What the file holds.

        Raises:
            SEContractFileError: When the file cannot be read or parsed.
        """
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            self.logger.error("Cannot read the json file %s: %s.", path, type(error).__name__)
            raise SEContractFileError(f"Cannot read the json file {path}: {error}.") from error

    def read_dict(self, path: str) -> Dict:
        """Read a json file that must hold an object.

        Args:
            path (str): The file.

        Returns:
            Dict: The object.

        Raises:
            SEContractFileError: When the file cannot be read or holds no object.
        """
        loaded = self.read_json(path)
        if not isinstance(loaded, dict):
            self.logger.error("The file %s does not hold a json object.", path)
            raise SEContractFileError(f"The file {path} does not hold a json object.")
        return loaded

    def write_contract(self, path: str, contract: Dict) -> None:
        """Write a contract with two-space indent, non-ASCII kept, and a final newline.

        Args:
            path (str): The file.
            contract (Dict): The contract.
        """
        text = json.dumps(contract, indent=2, ensure_ascii=False) + "\n"
        Path(path).write_text(text, encoding="utf-8")
        self.logger.info("Wrote the contract to %s.", path)

    def read_graph(self, path: str) -> List[JsonTypes.Object]:
        """Read the task graph from a ``PLAN.md`` (its single json block) or a json file.

        Args:
            path (str): The file.

        Returns:
            List[JsonTypes.Object]: The tasks.

        Raises:
            SEContractFileError: When the file cannot be read or holds no task graph.
        """
        if not path.endswith(".md"):
            loaded = self.read_json(path)
        else:
            try:
                text = Path(path).read_text(encoding="utf-8")
            except OSError as error:
                self.logger.error("Cannot read the plan %s: %s.", path, type(error).__name__)
                raise SEContractFileError(f"Cannot read the plan {path}: {error}.") from error
            blocks = self.JSON_BLOCK.findall(text)
            if len(blocks) != 1:
                self.logger.error("The plan %s holds %d json blocks.", path, len(blocks))
                raise SEContractFileError(f"The plan {path} must hold exactly one json block, not {len(blocks)}.")
            try:
                loaded = json.loads(blocks[0])
            except json.JSONDecodeError as error:
                self.logger.error("The json block of %s does not parse.", path)
                raise SEContractFileError(f"The json block of {path} does not parse: {error}.") from error
        if isinstance(loaded, dict):
            loaded = loaded.get("tasks")
        if not isinstance(loaded, list) or not all(isinstance(task, dict) for task in loaded):
            self.logger.error("The task graph of %s is not a list of tasks.", path)
            raise SEContractFileError(f"The task graph of {path} is not a list of tasks.")
        return [task for task in loaded if isinstance(task, dict)]

    def read_roles(self, path: Optional[str]) -> Dict[str, str]:
        """Return the role of each agent, from ``--roles`` or from the active roles of ``.claude/roles.json``.

        Args:
            path (Optional[str]): The ``--roles`` file, if any.

        Returns:
            Dict[str, str]: The role of each agent.
        """
        if path:
            loaded = self.read_dict(path)
            return {str(agent): str(role) for agent, role in loaded.items()}
        record = self.read_dict(str(self.roles_file))
        roles: Dict[str, str] = {}
        for role in record.get("roles") or []:
            if isinstance(role, dict) and role.get("state") == "Active":
                for agent in role.get("agents") or []:
                    roles[str(agent)] = str(role["name"])
        self.logger.debug("Read the roles of %d agents.", len(roles))
        return roles
