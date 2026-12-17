from __future__ import annotations

from typing import Optional


class StdinWatch:
    """A stdin that is always empty and counts every read."""

    def __init__(self) -> None:
        self.reads = 0

    def read(self, size: Optional[int] = -1) -> str:
        self.reads += 1
        return ""

    def readline(self, size: Optional[int] = -1) -> str:
        self.reads += 1
        return ""
