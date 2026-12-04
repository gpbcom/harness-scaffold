from __future__ import annotations


class Poller:
    """The poller of a queue.

    Attributes:
        timeout (float): How long a poll waits.
    """

    def __init__(self, timeout: float) -> None:
        """Create the poller.

        Args:
            timeout (float): How long a poll waits.
        """
        self.timeout = timeout
