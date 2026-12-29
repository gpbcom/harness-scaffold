from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands


class RecordingCommands(CheckCommands):
    """A stand-in for the commands of the checks: it records each command and gives the same exit code and output.

    ``tools`` are the tools it finds on the ``PATH``, by name; every other tool is missing.
    """

    def __init__(self, code: int = 0, out: str = "", tools: Optional[Dict[str, str]] = None) -> None:
        super().__init__()
        self.code = code
        self.out = out
        self.tools = tools if tools is not None else {}
        self.calls: List[Tuple[List[str], Dict[str, str]]] = []

    @property
    def commands(self) -> List[List[str]]:
        return [command for command, _ in self.calls]

    def run(self, command: List[str], cwd: Path, env: Optional[Dict[str, str]] = None) -> Tuple[int, str]:
        self.calls.append((list(command), dict(env or {})))
        return self.code, self.out

    def tidy(self, command: List[str], cwd: Path) -> Tuple[int, str]:
        self.calls.append((list(command), {}))
        return 0, ""

    def which(self, name: str) -> Optional[str]:
        return self.tools.get(name)
