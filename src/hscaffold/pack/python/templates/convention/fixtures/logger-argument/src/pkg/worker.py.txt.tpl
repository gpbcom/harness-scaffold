from __future__ import annotations

class Worker:
    """Works."""

    def __init__(self, name: str) -> None:
        self.name = name

    def work(self) -> None:
        """Work."""
        self.logger.info("Working.")
