from __future__ import annotations

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class SERepairEscalation(Exception):
    """Raised when a command sends the work to the maintainer, with the blocker already written.

    Attributes:
        blocker (JsonTypes.Object): The blocker written for the maintainer.
    """

    def __init__(self, blocker: JsonTypes.Object) -> None:
        """Keep the blocker that was written for the maintainer.

        Args:
            blocker (JsonTypes.Object): The blocker.
        """
        super().__init__(str(blocker["reason"]))
        self.blocker = blocker
