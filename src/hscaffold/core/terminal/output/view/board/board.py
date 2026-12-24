from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional

# Third-party imports
from rich.text import Text

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine


class BoardScreenView(TerminalView[BoardScreen]):
    """The view that prints the board in the terminal (S-F6-01, UC-F6-03).

    Attributes:
        COMMAND (ClassVar[str]): The command whose header is printed.
        WIDE_COLS_MIN (ClassVar[int]): The width from which the terminal is not narrow.
        LINE_COLS_MAX (ClassVar[int]): The widest line of the screen on a terminal.
        TITLE_COLS_MAX (ClassVar[int]): The widest ticket title on a narrow terminal.
        COLUMN_ICONS (ClassVar[Dict[TicketState, str]]): The emoji of each column.
        COLUMN_NAMES (ClassVar[Dict[TicketState, str]]): The name of each column.
        COLUMN_WORDS (ClassVar[Dict[TicketState, str]]): The word that starts each plain line of a column.
        COLUMN_ROLES (ClassVar[Dict[TicketState, ThemeRole]]): The colour role of each column.
        COMPACT (ClassVar[FrozenSet[TicketState]]): The columns drawn on one line in rich mode.
        EMPTY_LINE (ClassVar[str]): What is said when the roadmap has no phase.
        NO_TOOL_LINE (ClassVar[str]): What is said when no tool is configured.
        TOOL_UNREAD_LINE (ClassVar[str]): The warning for an unread tool whose cache has an age.
        TOOL_UNREAD_BARE_LINE (ClassVar[str]): The warning for an unread tool whose cache has no age.
        PLAIN_GIT_CELL (ClassVar[str]): The pull request cell of a project with no code host.
        UNKNOWN_CELL (ClassVar[str]): The pull request cell that could not be read.
        console (TerminalConsole): The console the view prints through.
        logger (Logger): The logger of the view.
    """

    COMMAND: ClassVar[str] = "board"
    WIDE_COLS_MIN: ClassVar[int] = 80
    LINE_COLS_MAX: ClassVar[int] = 100
    TITLE_COLS_MAX: ClassVar[int] = 24
    COLUMN_ICONS: ClassVar[Dict[TicketState, str]] = {
        TicketState.BACKLOG: "📥",
        TicketState.READY: "🟢",
        TicketState.PLANNED: "📋",
        TicketState.RUNNING: "🔄",
        TicketState.IN_REVIEW: "👀",
        TicketState.DONE: "🏁",
    }
    COLUMN_NAMES: ClassVar[Dict[TicketState, str]] = {
        TicketState.BACKLOG: "Backlog",
        TicketState.READY: "Ready",
        TicketState.PLANNED: "Planned",
        TicketState.RUNNING: "Running",
        TicketState.IN_REVIEW: "In review",
        TicketState.DONE: "Done",
    }
    COLUMN_WORDS: ClassVar[Dict[TicketState, str]] = {
        TicketState.BACKLOG: "backlog",
        TicketState.READY: "ready",
        TicketState.PLANNED: "planned",
        TicketState.RUNNING: "running",
        TicketState.IN_REVIEW: "review",
        TicketState.DONE: "done",
    }
    COLUMN_ROLES: ClassVar[Dict[TicketState, ThemeRole]] = {
        TicketState.BACKLOG: ThemeRole.MUTED,
        TicketState.READY: ThemeRole.SUCCESS,
        TicketState.PLANNED: ThemeRole.INFORMATION,
        TicketState.RUNNING: ThemeRole.RUNNING,
        TicketState.IN_REVIEW: ThemeRole.WARNING,
        TicketState.DONE: ThemeRole.SUCCESS,
    }
    COMPACT: ClassVar[FrozenSet[TicketState]] = frozenset({TicketState.DONE, TicketState.READY, TicketState.BACKLOG})
    EMPTY_LINE: ClassVar[str] = (
        "The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create."
    )
    NO_TOOL_LINE: ClassVar[str] = "No project-management tool is configured. Columns are computed from the files."
    TOOL_UNREAD_LINE: ClassVar[str] = "{tool} could not be read. Showing the cache, {age} old."
    TOOL_UNREAD_BARE_LINE: ClassVar[str] = "{tool} could not be read. Showing the cache."
    PLAIN_GIT_CELL: ClassVar[str] = "PR none (plain Git), branch {branch}"
    UNKNOWN_CELL: ClassVar[str] = "PR unknown"

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to print through, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_narrow(self) -> bool:
        """Tell whether the terminal is narrow.

        Returns:
            bool: ``True`` under ``WIDE_COLS_MIN`` columns, ``False`` for a wide terminal or no terminal.
        """
        width = self.console.probe.width()
        self.logger.debug("Read a width of %s columns.", width)
        return width is not None and width < self.WIDE_COLS_MIN

    def _freshness(self, shown: BoardScreen) -> str:
        """Say how fresh the data of the screen is.

        Args:
            shown (BoardScreen): The screen.

        Returns:
            str: The words of the header.
        """
        self.logger.debug("Described the %s data.", shown.source.value)
        match shown.source:
            case BoardDataSource.LIVE:
                return "live"
            case BoardDataSource.FILES:
                return "from the files"
            case BoardDataSource.CACHE:
                return "cached" if shown.data_age_s is None else f"synced {self.age_text(shown.data_age_s)} ago"

    def _short_title(self, title: str) -> str:
        """Cut a title that is too wide for a narrow terminal.

        Args:
            title (str): The title.

        Returns:
            str: The title, ending with an ellipsis when it was cut.
        """
        if self.console.cell_width(title) <= self.TITLE_COLS_MAX:
            self.logger.debug("Kept a title whole.")
            return title
        mark = "..." if self.console.probe.is_plain() else "…"
        room = self.TITLE_COLS_MAX - len(mark)
        kept = title[:room]
        while self.console.cell_width(kept) > room:
            kept = kept[:-1]
        self.logger.debug("Cut a title to %d characters.", len(kept))
        return f"{kept}{mark}"

    def _parts(self, ticket: BoardTicketLine) -> List[str]:
        """List the details of a ticket line.

        Args:
            ticket (BoardTicketLine): The ticket.

        Returns:
            List[str]: The assignee, the link and the blockers, each only when there is one.
        """
        link = ticket.link
        parts = [ticket.assignee] if ticket.assignee else []
        worktree = [f"worktree {link.worktree}"] if link.worktree else []
        match link.cell:
            case PullRequestCell.FOUND:
                parts.append(f"PR #{link.pull_request}")
                if link.checks_failed > 0:
                    parts.append(f"checks: {link.checks_failed} failed")
            case PullRequestCell.PLAIN_GIT:
                parts.append(self.PLAIN_GIT_CELL.format(branch=link.branch))
            case PullRequestCell.UNKNOWN:
                parts.extend([self.UNKNOWN_CELL, *worktree])
            case PullRequestCell.NONE:
                parts.extend(worktree)
        if ticket.state == TicketState.BACKLOG and ticket.blocked_by:
            parts.append(f"waits for {' '.join(ticket.blocked_by)}")
        self.logger.debug("Listed %d details of %s.", len(parts), ticket.roadmap_id)
        return parts

    def _fit(self, indent: str, chunks: List[str]) -> List[str]:
        """Lay chunks out after an indent, two spaces apart, within the width of the terminal.

        Args:
            indent (str): The spaces that start the line.
            chunks (List[str]): The texts, moved whole to the next line when they do not fit.

        Returns:
            List[str]: The lines, one only when there is no terminal.
        """
        width = self.console.probe.width()
        if width is None:
            self.logger.debug("Kept a line whole for a pipe.")
            return [indent + "  ".join(chunks)]
        limit = min(width, self.LINE_COLS_MAX)
        lines = [indent + chunks[0]]
        for chunk in chunks[1:]:
            if self.console.cell_width(f"{lines[-1]}  {chunk}") <= limit:
                lines[-1] = f"{lines[-1]}  {chunk}"
            else:
                lines.append(f"{indent}  {chunk}")
        fitted: List[str] = []
        for line in lines:
            if self.console.cell_width(line) <= limit:
                fitted.append(line)
                continue
            lead = line[: len(line) - len(line.lstrip())]
            fitted.extend(lead + text for text in self.console.wrap(line.lstrip(), limit - len(lead), 2))
        self.logger.debug("Fitted %d chunks into %d lines.", len(chunks), len(fitted))
        return fitted

    def _put(self, lines: List[str], role: Optional[ThemeRole] = None, styled_length: Optional[int] = None) -> None:
        """Print lines that keep their indentation.

        Args:
            lines (List[str]): The lines.
            role (Optional[ThemeRole]): The role that styles the first line in rich mode, ``None`` for no style.
            styled_length (Optional[int]): The number of characters styled, ``None`` for the whole line.
        """
        self.logger.debug("Printed %d indented lines.", len(lines))
        if self.console.probe.is_plain():
            for line in lines:
                self.console.write(line)
            return
        renderer = self.console.renderer()
        for index, line in enumerate(lines):
            text = Text(line)
            if role is not None and index == 0:
                text.stylize(role.value, 0, styled_length)
            renderer.print(text, soft_wrap=True)

    def _notices(self, shown: BoardScreen) -> None:
        """Print what the person has to know before reading the columns.

        Args:
            shown (BoardScreen): The screen.
        """
        if shown.tool is None:
            self.console.line(LineKind.INFORMATION, self.NO_TOOL_LINE)
        if shown.tool_unread:
            if shown.data_age_s is None:
                warning = self.TOOL_UNREAD_BARE_LINE.format(tool=shown.tool)
            else:
                warning = self.TOOL_UNREAD_LINE.format(tool=shown.tool, age=self.age_text(shown.data_age_s))
            self.console.line(LineKind.WARNING, warning)
        for warning in shown.warnings:
            self.console.line(LineKind.WARNING, warning)
        self.logger.debug("Printed the notices, with %d warnings.", len(shown.warnings))

    def _ticket(self, ticket: BoardTicketLine) -> None:
        """Print the line of one ticket, its details on a second line on a narrow terminal.

        Args:
            ticket (BoardTicketLine): The ticket.
        """
        narrow = self._is_narrow()
        word = f"{self.COLUMN_WORDS[ticket.state]} " if self.console.probe.is_plain() else ""
        title = self._short_title(ticket.title) if narrow else ticket.title
        parts = self._parts(ticket)
        head = f"{word}{ticket.roadmap_id} {title}"
        details = ", ".join(parts)
        if parts and not narrow:
            head = f"{head}, {details}"
        self._put(self._fit("    ", [head]))
        if parts and narrow:
            self._put(self._fit("      ", [details]))
        self.logger.debug("Printed the ticket %s.", ticket.roadmap_id)

    def _column(self, phase: BoardPhaseBlock, state: TicketState) -> None:
        """Print one column of a phase.

        Args:
            phase (BoardPhaseBlock): The phase.
            state (TicketState): The column.
        """
        tickets = phase.in_state(state)
        plain = self.console.probe.is_plain()
        name = self.COLUMN_WORDS[state] if plain else f"{self.COLUMN_ICONS[state]} {self.COLUMN_NAMES[state]}"
        lead = f"{name} ({len(tickets)})"
        role = self.COLUMN_ROLES[state]
        self.logger.debug("Printed the %s column of %s.", state.value, phase.roadmap_id)
        if not plain and state in self.COMPACT:
            items = [
                f"{ticket.roadmap_id} waits for {' '.join(ticket.blocked_by)}"
                if state == TicketState.BACKLOG and ticket.blocked_by
                else ticket.roadmap_id
                for ticket in tickets
            ]
            self._put(self._fit("  ", [lead, *items]), role, len(lead) + 2)
            return
        self._put(self._fit("  ", [lead]), role)
        for ticket in tickets:
            self._ticket(ticket)

    def _phase(self, phase: BoardPhaseBlock) -> None:
        """Print one phase block after an empty line.

        Args:
            phase (BoardPhaseBlock): The phase.
        """
        self._put([""])
        heading = f"{phase.roadmap_id} {phase.title} [done {phase.done_count}/{phase.ticket_count}]"
        for line in self._fit("", [heading]):
            self._put([line], ThemeRole.ACCENT)
        for state in phase.columns():
            self._column(phase, state)
        self.logger.debug("Printed the phase %s.", phase.roadmap_id)

    ############################
    # Publicly Exposed Methods #
    ############################

    def age_text(self, age_s: int) -> str:
        """Write an age in its largest whole unit.

        Args:
            age_s (int): The age, in seconds.

        Returns:
            str: The age, such as ``2 min`` or ``1 day``.
        """
        self.logger.debug("Wrote an age of %d s.", age_s)
        if age_s < 60:
            return f"{age_s} s"
        if age_s < 3600:
            return f"{age_s // 60} min"
        if age_s < 86400:
            return f"{age_s // 3600} h"
        days = age_s // 86400
        return "1 day" if days == 1 else f"{days} days"

    def display(self, shown: BoardScreen) -> None:
        """Print the whole board screen.

        Args:
            shown (BoardScreen): The screen.
        """
        title = (
            f"{shown.project} roadmap on {shown.tool or 'no tool'}, {self._freshness(shown)}, "
            f"{shown.count(TicketState.RUNNING)} running, {shown.count(TicketState.IN_REVIEW)} in review"
        )
        self.console.header(self.COMMAND, title)
        self._notices(shown)
        if not shown.phases:
            self.console.line(LineKind.INFORMATION, self.EMPTY_LINE)
        for phase in shown.phases:
            self._phase(phase)
        for index, advice in enumerate(shown.advice):
            if index == 0:
                self._put([""])
            self.console.line(LineKind.NEXT_STEP, advice)
        self.logger.info("Showed the board of %d phases.", len(shown.phases))
