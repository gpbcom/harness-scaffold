from __future__ import annotations

# Standard library imports
from typing import ClassVar


class ReleaseDecision:
    """The maintainer's decision on a flagged change, recorded in the release notes (REQ-T11-07, criterion 3).

    Attributes:
        PREFIX (str): What the line of a decision starts with.

    Notes:
        The format is the plan's proposal (TKT-8): one line of the release notes, possibly a list item starting with
        ``- ``, that reads ``Replay decision: <change>: <decision>``.
    """

    PREFIX: ClassVar[str] = "Replay decision:"

    ############################
    # Publicly Exposed Methods #
    ############################

    def line(self, change: str, decision: str) -> str:
        """Write the line that records a decision.

        Args:
            change (str): The change decided on.
            decision (str): The maintainer's decision.

        Returns:
            str: The line.

        Raises:
            ValueError: If the change or the decision is empty.
        """
        if not change.strip() or not decision.strip():
            raise ValueError("Invalid decision line. The change and the decision must not be empty.")
        return f"{self.PREFIX} {change.strip()}: {decision.strip()}"

    def recorded(self, change: str, notes: str) -> bool:
        """Say whether the release notes record a decision on a change.

        Args:
            change (str): The change.
            notes (str): The release notes.

        Returns:
            bool: Whether a line of the notes gives a decision that is not empty for this change.
        """
        start = f"{self.PREFIX} {change.strip()}: "
        lines = (line.removeprefix("- ") for line in notes.splitlines())
        return any(line.startswith(start) and line.removeprefix(start).strip() != "" for line in lines)

    def ships(self, change: str, flagged: bool, notes: str) -> bool:
        """Say whether a change may ship.

        Args:
            change (str): The change.
            flagged (bool): Whether the replay suite flagged it.
            notes (str): The release notes.

        Returns:
            bool: Whether it is not flagged, or its decision is recorded.
        """
        return not flagged or self.recorded(change, notes)
