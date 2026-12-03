from __future__ import annotations


class SESlotWaitError(RuntimeError):
    """Raised when no slot of a machine-wide lock frees itself within the time a caller may wait.

    Attributes:
        holders (str): Who held the slots when the wait ended, as they wrote it in their slot files.

    Notes:
        Only a caller that gives a wait limit gets it: the SubagentStop hook, whose own timeout would otherwise end it
        while it waits, leaves its checks to the verifier instead (TKT-13).
    """

    def __init__(self, message: str, holders: str) -> None:
        """Create the error.

        Args:
            message (str): What failed.
            holders (str): Who held the slots.
        """
        super().__init__(message)
        self.holders = holders
