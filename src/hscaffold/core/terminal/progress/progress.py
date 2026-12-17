from __future__ import annotations

# Standard library imports
import time
from logging import Logger, getLogger
from typing import Callable, ClassVar, Dict, Optional

# Third-party imports
from rich.live import Live
from rich.progress_bar import ProgressBar
from rich.table import Table
from rich.text import Text

# First-party imports
from hscaffold.core.terminal.exception import SETerminalProgressError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.core.terminal.progress.enums import StepState


class ProgressTracker:
    """Show the long steps of a command: a live line in rich mode, a start line and an end line in plain mode.

    Attributes:
        REFRESH_PER_SECOND (int): The most redraws of the live line in one second.
        TERMINAL_WIDTH_COLS_MIN (int): The terminal width from which a bar is drawn beside the count.
        BAR_WIDTH_COLS (int): The width of the bar, in columns.
        INDENT (int): The indent of the continuation lines of the start and end lines.
        STATE_KINDS (Dict[StepState, LineKind]): The kind of line of each state.
        console (TerminalConsole): The console every line goes through.
        total_steps (int): The number of steps the command announced.
        clock (Callable[[], float]): Gives the time in seconds.
        logger (Logger): Logger of the tracker.
        begun (int): The number of steps begun so far, the running one included.
        running (bool): Whether a step is running.
        name (str): The name of the running step.
        unit (str): What the running step counts, such as ``files``.
        total (Optional[int]): The number of units of the running step, ``None`` when unknown.
        done (int): The number of units of the running step done so far.
        advanced (bool): Whether the running step counted any unit.
        begin_time (float): When the running step began, read from ``clock``.
        last_refresh (Optional[float]): When the live line was last redrawn, ``None`` before the first redraw.
        live (Optional[Live]): The live line of rich mode, ``None`` in plain mode or between steps.
    """

    REFRESH_PER_SECOND: ClassVar[int] = 10
    TERMINAL_WIDTH_COLS_MIN: ClassVar[int] = 80
    BAR_WIDTH_COLS: ClassVar[int] = 20
    INDENT: ClassVar[int] = 2
    STATE_KINDS: ClassVar[Dict[StepState, LineKind]] = {
        StepState.DONE: LineKind.DONE,
        StepState.FAILED: LineKind.FAILED,
        StepState.PENDING: LineKind.WAITING,
        StepState.RUNNING: LineKind.RUNNING,
        StepState.SKIPPED: LineKind.SKIPPED,
    }

    def __init__(
        self,
        console: TerminalConsole,
        total_steps: int,
        clock: Optional[Callable[[], float]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the tracker.

        Args:
            console (TerminalConsole): The console to write through.
            total_steps (int): The number of steps the command announced.
            clock (Optional[Callable[[], float]]): Gives the time in seconds, ``time.monotonic`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.total_steps = total_steps
        self.clock = clock if clock else time.monotonic
        self.logger = logger if logger else getLogger(__name__)
        self.begun = 0
        self.running = False
        self.name = ""
        self.unit = "files"
        self.total: Optional[int] = None
        self.done = 0
        self.advanced = False
        self.begin_time = 0.0
        self.last_refresh: Optional[float] = None
        self.live: Optional[Live] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _label(self) -> str:
        """Build the label of the running step.

        Returns:
            str: Such as ``step 1/2 name``.
        """
        return f"step {self.begun}/{self.total_steps} {self.name}"

    def _count(self) -> str:
        """Build the count of the running step.

        Returns:
            str: Such as ``7/38 files``, or ``7 files`` when the total is unknown.
        """
        self.logger.debug("Counted %d units of step %d.", self.done, self.begun)
        if self.total is None:
            return f"{self.done} {self.unit}"
        return f"{self.done}/{self.total} {self.unit}"

    def _renderable(self) -> Table:
        """Build the live line of the running step.

        Returns:
            Table: The badge, the label, the bar when the width allows it, the count and the time.
        """
        width = self.console.probe.width()
        self.logger.debug("Built the live line of step %d at width %s.", self.begun, width)
        badge = self.console.theme.badge(LineKind.RUNNING, False)
        elapsed = self.clock() - self.begin_time
        head = Text(f"{badge} {self._label()}")
        head.stylize(self.console.theme.role(LineKind.RUNNING).value, 0, len(badge))
        grid = Table.grid(padding=(0, 1))
        grid.add_column()
        if self.total is None:
            grid.add_column()
            grid.add_row(head, Text(f"{elapsed:.1f} s"))
        elif width is not None and width >= self.TERMINAL_WIDTH_COLS_MIN:
            grid.add_column()
            grid.add_column()
            bar = ProgressBar(
                total=self.total,
                completed=self.done,
                width=self.BAR_WIDTH_COLS,
                style=ThemeRole.MUTED.value,
                complete_style=ThemeRole.RUNNING.value,
                finished_style=ThemeRole.SUCCESS.value,
                pulse_style=ThemeRole.RUNNING.value,
            )
            grid.add_row(head, bar, Text(f"{self._count()}, {elapsed:.1f} s"))
        else:
            grid.add_column()
            grid.add_row(head, Text(f"{self._count()}, {elapsed:.1f} s"))
        return grid

    def _refresh(self, force: bool) -> None:
        """Redraw the live line, at most ``REFRESH_PER_SECOND`` times a second.

        Args:
            force (bool): Whether to redraw whatever the last redraw was.
        """
        if self.live is None:
            return
        now = self.clock()
        if not force and self.last_refresh is not None and now - self.last_refresh < 1 / self.REFRESH_PER_SECOND:
            self.logger.debug("Skipped a redraw of step %d.", self.begun)
            return
        self.last_refresh = now
        self.live.update(self._renderable(), refresh=True)

    def _end_line(self, state: StepState, detail: Optional[str], seconds: float) -> None:
        """Write the end line of a step.

        Args:
            state (StepState): The state the step ended in.
            detail (Optional[str]): A detail to show, if any.
            seconds (float): The duration of the step.
        """
        plain = self.console.probe.is_plain()
        kind = self.STATE_KINDS[state]
        self.logger.debug("Wrote the end line of step %d in %s mode.", self.begun, "plain" if plain else "rich")
        badge = self.console.theme.badge(kind, plain)
        text = f"{self._label()}: {badge}"
        if self.advanced:
            text += f", {self.done} {self.unit}"
        if detail:
            text += f", {detail}"
        text += f", {seconds:.1f} s"
        lines = self.console.wrapper.wrap(text, self.console.probe.width(), self.INDENT, badge)
        if plain:
            for line in lines:
                self.console.write(line)
            return
        renderer = self.console.renderer()
        role = self.console.theme.role(kind).value
        for line in lines:
            styled = Text(line)
            at = line.find(badge)
            if at >= 0:
                styled.stylize(role, at, at + len(badge))
            renderer.print(styled, soft_wrap=True)

    ############################
    # Publicly Exposed Methods #
    ############################

    def begin_step(self, name: str, total: Optional[int] = None, unit: str = "files") -> None:
        """Begin a step and show it.

        Args:
            name (str): The name of the step.
            total (Optional[int]): The number of units the step handles, ``None`` when unknown.
            unit (str): The unit counted.

        Raises:
            SETerminalProgressError: When a step is running, or every announced step has begun.
        """
        if self.running:
            message = f"Cannot begin {name!r}, since the step {self.name!r} is still running."
            action = "End the running step with end_step before beginning another."
            self.logger.error("%s %s", message, action)
            raise SETerminalProgressError(message, action)
        if self.begun >= self.total_steps:
            message = f"Cannot begin {name!r}, since all {self.total_steps} announced steps have begun."
            action = "Announce more steps when the tracker is created."
            self.logger.error("%s %s", message, action)
            raise SETerminalProgressError(message, action)
        self.begun += 1
        self.running = True
        self.name = name
        self.total = total
        self.unit = unit
        self.done = 0
        self.advanced = False
        self.begin_time = self.clock()
        self.last_refresh = None
        self.logger.debug("Began step %d, %s.", self.begun, name)
        if self.console.probe.is_plain():
            badge = self.console.theme.badge(LineKind.RUNNING, True)
            start = self.console.wrapper.wrap(
                f"{self._label()}: {badge}", self.console.probe.width(), self.INDENT, badge
            )
            for line in start:
                self.console.write(line)
            return
        self.live = Live(console=self.console.renderer(), transient=True, auto_refresh=False)
        self.live.start()
        self._refresh(True)
        self.last_refresh = None

    def advance(self, amount: int = 1) -> None:
        """Count units done in the running step.

        Args:
            amount (int): The number of units done.

        Raises:
            SETerminalProgressError: When no step is running.

        Notes:
            - The first advance of a step always redraws, the next ones at most ``REFRESH_PER_SECOND`` times a second.
        """
        if not self.running:
            message = "Cannot advance, since no step is running."
            self.logger.error("%s Call begin_step first.", message)
            raise SETerminalProgressError(message, "Call begin_step first.")
        self.done += amount
        self.advanced = True
        self._refresh(False)

    def end_step(self, state: StepState = StepState.DONE, detail: Optional[str] = None) -> None:
        """End the running step and write its line.

        Args:
            state (StepState): How the step ended: done, failed or skipped.
            detail (Optional[str]): A detail to show, if any.

        Raises:
            SETerminalProgressError: When no step is running, or the state is pending or running.
        """
        if not self.running:
            message = "Cannot end a step, since none is running."
            self.logger.error("%s Call begin_step first.", message)
            raise SETerminalProgressError(message, "Call begin_step first.")
        match state:
            case StepState.PENDING | StepState.RUNNING:
                message = f"Cannot end a step as {state.value}."
                self.logger.error("%s End it as done, failed or skipped.", message)
                raise SETerminalProgressError(message, "End it as done, failed or skipped.")
            case StepState.DONE | StepState.FAILED | StepState.SKIPPED:
                self.logger.debug("Ending step %d as %s.", self.begun, state.value)
        seconds = self.clock() - self.begin_time
        if self.live is not None:
            self.live.stop()
            self.live = None
        self.running = False
        self._end_line(state, detail, seconds)
        self.logger.info("Ended step %d as %s.", self.begun, state.value)
