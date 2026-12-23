from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.adoption.screen.miss.miss import ScreenMiss
from hscaffold.module.adoption.screen.exception import SEScreenError


class ScreenView(TerminalView[ScreenInventory]):
    """Print the screens found in an application, and what failed, through the terminal kit.

    Attributes:
        NO_INTERFACE (ClassVar[str]): The text of a project with no graphical interface.
        ROUTES_HEADING (ClassVar[str]): The heading of the screens found from the routes.
        LINKS_HEADING (ClassVar[str]): The heading of the screens found by following links.
        PROPOSED (ClassVar[str]): The mark of a screen no person confirmed.
        OUTPUT_LINES_MAX (ClassVar[int]): The most lines of the application's output printed after a failure.
        logger (Logger): The logger of the view.

    Notes:
        - **The application's output is printed and never logged.**
    """

    NO_INTERFACE: ClassVar[str] = "No graphical interface: no screen to find, nothing written."
    ROUTES_HEADING: ClassVar[str] = "Screens found from the routes:"
    LINKS_HEADING: ClassVar[str] = "Screens found by following links:"
    PROPOSED: ClassVar[str] = "(Proposed)"
    OUTPUT_LINES_MAX: ClassVar[int] = 20

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (TerminalConsole): The console to print through.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _screen_text(self, screen: FoundScreen) -> str:
        """Word one screen.

        Args:
            screen (FoundScreen): The screen.

        Returns:
            str: Its route, its file and line when it has them, the states reached and the proposed mark.
        """
        parts: List[str] = [screen.route]
        if screen.file is not None:
            parts.append(f"{screen.file}:{screen.line}")
        if screen.states:
            parts.append(f"states: {', '.join(screen.states)}")
        parts.append(self.PROPOSED)
        self.logger.debug("Worded the screen %s.", screen.route)
        return "  ".join(parts)

    def _miss_text(self, miss: ScreenMiss) -> str:
        """Word one screen or state not reached.

        Args:
            miss (ScreenMiss): The miss.

        Returns:
            str: Its route, state, account and cause.
        """
        parts: List[str] = [f"not reached: {miss.route}"]
        if miss.state is not None:
            parts.append(f"state {miss.state}")
        if miss.account is not None:
            parts.append(f"account {miss.account}")
        self.logger.debug("Worded the miss of %s.", miss.route)
        return f"{', '.join(parts)}: {miss.cause}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def no_interface(self) -> None:
        """Print that the project has no graphical interface."""
        self.console.text(self.NO_INTERFACE)
        self.logger.info("Showed that there is no graphical interface.")

    def display(self, inventory: ScreenInventory) -> None:
        """Print the screens found, those found by links apart, those not reached and those not captured.

        Args:
            inventory (ScreenInventory): The inventory to print.
        """
        for heading, screens in (
            (self.ROUTES_HEADING, inventory.from_routes()),
            (self.LINKS_HEADING, inventory.from_links()),
        ):
            if screens:
                self.console.text(heading)
            for screen in screens:
                self.console.text(self._screen_text(screen))
        for miss in inventory.misses:
            self.console.line(LineKind.WARNING, self._miss_text(miss))
        for name in inventory.not_captured:
            self.console.line(LineKind.SKIPPED, f"not captured: {name}")
        self.logger.info("Showed %d screens and %d misses.", len(inventory.screens), len(inventory.misses))

    def failure(self, error: SEScreenError, output: Sequence[str]) -> None:
        """Print why the screens could not be found, what to do, and the last output of the application.

        Args:
            error (SEScreenError): The failure.
            output (Sequence[str]): The lines the application printed, none when it printed nothing.
        """
        self.console.line(LineKind.FAILED, error.cause)
        self.console.line(LineKind.NEXT_STEP, error.action)
        for line in output[-self.OUTPUT_LINES_MAX :]:
            self.console.text(line)
        self.logger.info("Showed a failure with %d output lines.", len(output))
