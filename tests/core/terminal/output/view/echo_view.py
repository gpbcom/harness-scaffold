from __future__ import annotations

# First-party imports
from hscaffold.core.terminal.output.view.view import TerminalView


class EchoView(TerminalView[str]):
    """A view that writes the text it is given, to test the base class."""

    def display(self, shown: str) -> None:
        self.console.write(shown)
