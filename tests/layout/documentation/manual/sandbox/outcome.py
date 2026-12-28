from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class SandboxOutcome(NamedTuple):
    """What one run of ``hscaffold`` in the sandbox gave.

    Attributes:
        code (int): The exit code.
        stdout (str): The standard output.
        stderr (str): The standard error.
    """

    code: int
    stdout: str
    stderr: str

    def output(self) -> str:
        """Return the standard output, then the standard error on a new line when it is not empty."""
        if not self.stderr:
            return self.stdout
        separator = "" if not self.stdout or self.stdout.endswith("\n") else "\n"
        return f"{self.stdout}{separator}{self.stderr}"
