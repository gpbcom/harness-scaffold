from __future__ import annotations

# Standard library imports
import io

# First-party imports
from hscaffold.core.terminal.output.mode.mode import ModeProbe


class TtyProbe(ModeProbe):
    """A real probe over in-memory streams, whose interactivity is chosen by the test."""

    def __init__(self, answers: str = "", interactive: bool = True) -> None:
        self.output = io.StringIO()
        self.interactive = interactive
        super().__init__(
            environment={"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"},
            stdout=self.output,
            stdin=io.StringIO(answers),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_interactive(self) -> bool:
        return self.interactive
