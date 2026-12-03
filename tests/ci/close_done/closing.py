from __future__ import annotations

# Standard library imports
import subprocess
from typing import Dict, List, cast

# Third-party imports
from pydantic import JsonValue


class Closing:
    """The outcome of one run of ``close_done.py`` against a stand-in GitHub."""

    def __init__(
        self, result: subprocess.CompletedProcess[str], world: Dict[str, JsonValue], calls: List[List[str]]
    ) -> None:
        self.result = result
        self.world = world
        self.calls = calls

    def state(self, number: int) -> str:
        return str(cast(Dict[str, Dict[str, JsonValue]], self.world["issues"])[str(number)]["state"])

    def milestone(self, number: int) -> str:
        return str(cast(Dict[str, Dict[str, JsonValue]], self.world["milestones"])[str(number)]["state"])

    def patches(self) -> List[List[str]]:
        return [call for call in self.calls if "PATCH" in call]
