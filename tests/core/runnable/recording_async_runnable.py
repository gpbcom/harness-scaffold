from __future__ import annotations

from typing import List, Optional

from hscaffold.core.runnable.asynchronous import AsyncRunnable


class RecordingAsyncRunnable(AsyncRunnable):
    """An asynchronous runnable that records its steps, and fails at the step it is given."""

    def __init__(self, fail_at: Optional[str] = None) -> None:
        super().__init__()
        self.fail_at = fail_at
        self.steps: List[str] = []

    def _step(self, name: str) -> None:
        self.steps.append(name)
        if name == self.fail_at:
            raise ValueError(f"The {name} step failed.")

    async def initialize(self) -> None:
        self._step("initialize")

    async def run(self) -> None:
        self._step("run")

    async def close(self) -> None:
        self._step("close")
