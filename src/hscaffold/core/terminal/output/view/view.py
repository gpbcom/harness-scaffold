from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import Generic, Optional, TypeVar

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole

ShownT = TypeVar("ShownT")


class TerminalView(ABC, Generic[ShownT]):
    """The base of every view that prints one model through the terminal console.

    Attributes:
        console (TerminalConsole): The console the view prints through.
        logger (Logger): The logger of the view.

    Notes:
        - **Nothing is printed but through the console**, so the mode, the theme and the width of the terminal apply.
        - A subclass names the model it prints, ``TerminalView[DriftReport]``, and writes ``display``.
    """

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to print through, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def display(self, shown: ShownT) -> None:
        """Print one model.

        Args:
            shown (ShownT): The model to print.
        """
