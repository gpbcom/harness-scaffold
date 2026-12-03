from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class RepairOwnership:
    """Which role owns the file of a finding, from the file ownership of the work contract (BR-F25-23).

    Attributes:
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the lookup.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def string_list(self, value: JsonTypes.Value) -> List[str]:
        """Return the strings of a list field.

        Args:
            value (JsonTypes.Value): The field.

        Returns:
            List[str]: The strings, empty when the field is no list.
        """
        return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []

    def ownership_of(self, state: JsonTypes.Object) -> Dict[str, List[str]]:
        """Return the file ownership of the contract the state was opened with.

        Args:
            state (JsonTypes.Object): The repair state.

        Returns:
            Dict[str, List[str]]: The files of each role.
        """
        self.logger.debug("Return the file ownership of the contract the state was opened with.")
        value = state.get("file_ownership")
        owned = value if isinstance(value, dict) else {}
        return {str(role): self.string_list(paths) for role, paths in owned.items()}

    def owners_of(self, file: str, ownership: Dict[str, List[str]]) -> List[str]:
        """Return the roles owning a file: an exact path first, then the longest folder prefix.

        Args:
            file (str): The file.
            ownership (Dict[str, List[str]]): The files of each role.

        Returns:
            List[str]: The roles.
        """
        self.logger.debug("Return the roles owning a file.")
        exact = [role for role, paths in ownership.items() if file in paths]
        if exact:
            return exact
        best = 0
        found: List[str] = []
        for role, paths in ownership.items():
            for path in paths:
                folder = path.rstrip("/") + "/"
                if file.startswith(folder) and len(folder) >= best:
                    if len(folder) > best:
                        found = []
                    best = len(folder)
                    if role not in found:
                        found.append(role)
        return found

    def files_of(self, finding: JsonTypes.Object) -> List[str]:
        """Return the files a finding is about: the ones given to ``assign``, else its own file.

        Args:
            finding (JsonTypes.Object): The finding.

        Returns:
            List[str]: The files.
        """
        self.logger.debug("Return the files a finding is about.")
        assigned = self.string_list(finding.get("files"))
        if assigned:
            return assigned
        own = finding.get("file")
        return [own] if isinstance(own, str) and own.strip() else []

    def assign_roles(self, finding: JsonTypes.Object, ownership: Dict[str, List[str]]) -> None:
        """Set the roles and the unowned files of a finding from the contract ownership.

        Args:
            finding (JsonTypes.Object): The finding.
            ownership (Dict[str, List[str]]): The files of each role.
        """
        self.logger.debug("Set the roles and the unowned files of a finding from the contract ownership.")
        roles: List[str] = []
        unowned: List[str] = []
        for file in self.files_of(finding):
            owners = self.owners_of(file, ownership)
            if not owners:
                unowned.append(file)
            roles.extend(role for role in owners if role not in roles)
        finding["roles"] = roles
        finding["unowned"] = unowned
