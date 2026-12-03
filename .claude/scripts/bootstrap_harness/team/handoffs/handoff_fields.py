from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class HandoffFields:
    """The typed reading of the fields of a handoff and of the team record.

    Attributes:
        FIELDS (Tuple[str, ...]): The fields of E-F25-21.
        logger (Logger): Logger instance.
    """

    FIELDS: ClassVar[Tuple[str, ...]] = (
        "contract",
        "role",
        "worktree",
        "branch",
        "starting_commit",
        "commits",
        "changed_files",
        "checks",
        "blockers",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def string_list(self, value: JsonTypes.Value) -> Optional[List[str]]:
        """Return a value when it is a list of strings.

        Args:
            value (JsonTypes.Value): The value.

        Returns:
            Optional[List[str]]: The strings, or ``None``.
        """
        self.logger.debug("Return a value when it is a list of strings.")
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return [str(item) for item in value]
        return None

    def listed_checks(self, handoff: JsonTypes.Object) -> List[JsonTypes.Object]:
        """Return the checks of the handoff that are objects.

        Args:
            handoff (JsonTypes.Object): The handoff.

        Returns:
            List[JsonTypes.Object]: The checks.
        """
        self.logger.debug("Return the checks of the handoff that are objects.")
        checks = handoff["checks"]
        return [item for item in checks if isinstance(item, dict)] if isinstance(checks, list) else []

    def role_entry(self, record: JsonTypes.Object, role: str) -> Optional[JsonTypes.Object]:
        """Return the entry of a role in the team record.

        Args:
            record (JsonTypes.Object): The team record.
            role (str): The role.

        Returns:
            Optional[JsonTypes.Object]: The entry, or ``None``.
        """
        self.logger.debug("Return the entry of a role in the team record.")
        roles = record.get("roles")
        entry = roles.get(role) if isinstance(roles, dict) else None
        return entry if isinstance(entry, dict) else None
