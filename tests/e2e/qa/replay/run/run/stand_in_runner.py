from __future__ import annotations

# Standard library imports
from typing import List, Sequence

# First-party imports
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.module.qa.verdict.exception import SEVerdictRestoreFailed
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner


class StandInRunner(ScriptRunner):
    """A script runner that plays the attempts it was given, in order, and counts its calls."""

    def __init__(self, attempts: Sequence[ScriptAttempt] = (), restore_fails: bool = False) -> None:
        self.attempts: List[ScriptAttempt] = list(attempts)
        self.restore_fails = restore_fails
        self.restores = 0
        self.played: List[str] = []

    async def restore(self) -> None:
        self.restores += 1
        if self.restore_fails:
            raise SEVerdictRestoreFailed("The environment cannot be restored.", "Check the test environment.")

    async def play(self, scenario: str) -> ScriptAttempt:
        self.played.append(scenario)
        return self.attempts.pop(0)
