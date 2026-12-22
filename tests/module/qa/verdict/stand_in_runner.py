from __future__ import annotations

# Standard library imports
from typing import Dict, List, Mapping, Sequence

# First-party imports
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.module.qa.verdict.exception import SEVerdictRestoreFailed
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner


class ScriptedRunner(ScriptRunner):
    """A script runner that replays the attempts it was given, in order."""

    def __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True) -> None:
        self.plays: Dict[str, List[ScriptAttempt]] = {name: list(attempts) for name, attempts in plays.items()}
        self.restorable = restorable
        self.restores = 0
        self.played: List[str] = []

    async def restore(self) -> None:
        if not self.restorable:
            raise SEVerdictRestoreFailed("The environment cannot be restored.", "Check the test environment.")
        self.restores += 1

    async def play(self, scenario: str) -> ScriptAttempt:
        self.played.append(scenario)
        return self.plays[scenario].pop(0)
