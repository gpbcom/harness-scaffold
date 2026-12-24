from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# Third-party imports
from rich.text import Text

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.core.terminal.output.view.board.board import BoardScreenView
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.board.activity.approval.approval import ActivityApprovalLine
from hscaffold.model.module.board.activity.screen.screen import ActivityScreen
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell


class ActivityScreenView(TerminalView[ActivityScreen]):
    """The view that prints who works on what (S-F9-01, UC-F9-07).

    Attributes:
        WIDE_COLS_MIN (ClassVar[int]): The width from which the terminal is not narrow.
        TEAM_ICON (ClassVar[str]): The emoji of the header.
        IDLE_ICON (ClassVar[str]): The emoji of an idle claim.
        IDLE_NAME (ClassVar[str]): The name of an idle claim on a terminal.
        IDLE_WORD (ClassVar[str]): The word of an idle claim in plain output.
        WAITING_ICON (ClassVar[str]): The emoji of the approvals that wait.
        WAITING_WORD (ClassVar[str]): The word of the approvals that wait in plain output.
        WAITING_TITLE (ClassVar[str]): The title of the approvals that wait.
        UNCLAIMED_TITLE (ClassVar[str]): The title of the tickets that may start.
        CLAIM_LINE (ClassVar[str]): How to claim a ticket.
        NOTHING_LINE (ClassVar[str]): What is said of a person with no claim.
        EMPTY_LINE (ClassVar[str]): What is said when nothing is claimed.
        NO_TEAM_LINE (ClassVar[str]): What is said when no person is named.
        UNKNOWN_NOTE (ClassVar[str]): What is said of an account that is nobody's.
        console (TerminalConsole): The console the view prints through.
        ages (BoardScreenView): The board view that writes each age.
        logger (Logger): The logger of the view.
    """

    WIDE_COLS_MIN: ClassVar[int] = 80
    TEAM_ICON: ClassVar[str] = "👥"
    IDLE_ICON: ClassVar[str] = "⚠️"
    IDLE_NAME: ClassVar[str] = "Idle claim"
    IDLE_WORD: ClassVar[str] = "idle"
    WAITING_ICON: ClassVar[str] = "⏳"
    WAITING_WORD: ClassVar[str] = "waiting"
    WAITING_TITLE: ClassVar[str] = "Waiting for an approval"
    UNCLAIMED_TITLE: ClassVar[str] = "Unclaimed, may start"
    CLAIM_LINE: ClassVar[str] = "Claim with: hscaffold claim take {ticket}"
    NOTHING_LINE: ClassVar[str] = "nothing claimed"
    EMPTY_LINE: ClassVar[str] = "No claims yet. Claim a ticket with: hscaffold claim take <ID>"
    NO_TEAM_LINE: ClassVar[str] = "No people are named in harness.yaml. Add them with: hscaffold team add"
    UNKNOWN_NOTE: ClassVar[str] = "The account {account} is the account of no person of the team."

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to print through, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(console)
        self.ages = BoardScreenView(self.console)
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

    def _freshness(self, shown: ActivityScreen) -> str:
        """Say how fresh the data of the screen is.

        Args:
            shown (ActivityScreen): The screen.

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
                return "cached" if shown.data_age_s is None else f"synced {self.ages.age_text(shown.data_age_s)} ago"

    def _put(self, line: str, role: Optional[ThemeRole] = None, styled: str = "") -> None:
        """Print one line whole, part of it coloured on a terminal.

        Args:
            line (str): The line.
            role (Optional[ThemeRole]): The role of the coloured part, ``None`` for no colour.
            styled (str): The part of the line that is coloured, the whole line when empty.

        Notes:
            - Runs for every event: the screen is logged by ``display``.
        """
        if self.console.probe.is_plain():
            self.console.write(line)
            return
        text = Text(line)
        if role is not None:
            start = line.index(styled)
            text.stylize(role.value, start, start + len(styled or line))
        self.console.renderer().print(text, soft_wrap=True)

    def _header(self, shown: ActivityScreen) -> None:
        """Print the header, ruled on a terminal.

        Args:
            shown (ActivityScreen): The screen.
        """
        title = (
            f"Team {shown.project} roadmap on {shown.tool or 'no tool'}, {self._freshness(shown)}, "
            f"{len(shown.people)} people, {shown.claim_count()} claims"
        )
        if self.console.probe.is_plain():
            self._put(title)
        else:
            width = min(self.console.probe.width() or self.console.RULE_MAX, self.console.RULE_MAX)
            self._put(f"{self.TEAM_ICON} {title}", ThemeRole.ACCENT)
            self._put(self.console.PLAIN_RULE * width, ThemeRole.MUTED)
        self.logger.debug("Printed the header.")

    def _warnings(self, shown: ActivityScreen) -> None:
        """Print what the person has to know before reading the claims.

        Args:
            shown (ActivityScreen): The screen.
        """
        if shown.tool_unread:
            if shown.data_age_s is None:
                warning = BoardScreenView.TOOL_UNREAD_BARE_LINE.format(tool=shown.tool)
            else:
                age = self.ages.age_text(shown.data_age_s)
                warning = BoardScreenView.TOOL_UNREAD_LINE.format(tool=shown.tool, age=age)
            self.console.line(LineKind.WARNING, warning)
        for warning in shown.warnings:
            self.console.line(LineKind.WARNING, warning)
        self.logger.debug("Printed the warnings, %d of them from the screen.", len(shown.warnings))

    def _cells(self, ticket: ActivityTicketLine) -> List[str]:
        """List the cells of a ticket.

        Args:
            ticket (ActivityTicketLine): The ticket.

        Returns:
            List[str]: The release of an idle claim and the link, each only when there is one.
        """
        cells: List[str] = []
        if ticket.idle and ticket.idle_left_s is not None:
            cells.append(f"released in {self.ages.age_text(ticket.idle_left_s)}")
        link = ticket.link
        match link.cell:
            case PullRequestCell.FOUND:
                checks = "passed" if link.checks_failed == 0 else f"{link.checks_failed} failed"
                cells.append(f"PR #{link.pull_request}  checks: {checks}")
            case PullRequestCell.UNKNOWN:
                cells.append("PR ?")
            case PullRequestCell.PLAIN_GIT:
                cells.append(f"branch {link.branch}")
            case PullRequestCell.NONE:
                if link.worktree:
                    cells.append(f"worktree {link.worktree}")
        self.logger.debug("Listed %d cells of %s.", len(cells), ticket.roadmap_id)
        return cells

    def _claim(self, lead: str, ticket: ActivityTicketLine, role: Optional[ThemeRole] = None, styled: str = "") -> None:
        """Print one claim, its cells on a second line on a narrow terminal.

        Args:
            lead (str): What starts the line, before the ticket.
            ticket (ActivityTicketLine): The ticket.
            role (Optional[ThemeRole]): The role of the coloured part, ``None`` for no colour.
            styled (str): The part of the lead that is coloured.
        """
        age = "?" if ticket.claim_age_s is None else self.ages.age_text(ticket.claim_age_s)
        head = f"{lead}{ticket.roadmap_id} {ticket.title}  claimed {age}"
        cells = self._cells(ticket)
        narrow = self._is_narrow()
        if cells and not narrow:
            head = "  ".join([head, *cells])
        self._put(head, role, styled)
        if cells and narrow:
            self._put(f"    {'  '.join(cells)}")
        self.logger.debug("Printed the claim of %s.", ticket.roadmap_id)

    def _ticket(self, ticket: ActivityTicketLine) -> None:
        """Print the claim of a person, behind the word of its state.

        Args:
            ticket (ActivityTicketLine): The ticket.
        """
        plain = self.console.probe.is_plain()
        if ticket.idle:
            word = self.IDLE_WORD if plain else f"{self.IDLE_ICON} {self.IDLE_NAME}"
            role = ThemeRole.WARNING
        else:
            state = ticket.state
            named = f"{BoardScreenView.COLUMN_ICONS[state]} {BoardScreenView.COLUMN_NAMES[state]}"
            word = BoardScreenView.COLUMN_WORDS[state] if plain else named
            role = BoardScreenView.COLUMN_ROLES[state]
        self.logger.debug("Named the state of %s.", ticket.roadmap_id)
        self._claim(f"  {word} ", ticket, role, word)

    def _people(self, shown: ActivityScreen) -> None:
        """Print each person with their claims, then the claims of unknown accounts.

        Args:
            shown (ActivityScreen): The screen.
        """
        for person in shown.people:
            self._put(f"{person.person_id}  {person.name}  {', '.join(person.roles)}")
            for ticket in person.tickets:
                self._ticket(ticket)
            if not person.tickets:
                self._put(f"  {self.NOTHING_LINE}")
        for unknown in shown.unknown:
            self._claim(f"unknown ({unknown.account})  ", unknown.ticket)
            self._put(f"  {self.UNKNOWN_NOTE.format(account=unknown.account)}")
        if shown.claim_count() == 0:
            self._put(self.EMPTY_LINE)
        self.logger.debug("Printed %d people and %d unknown claims.", len(shown.people), len(shown.unknown))

    def _approvals(self, approvals: List[ActivityApprovalLine]) -> None:
        """Print the approvals that wait, after an empty line.

        Args:
            approvals (List[ActivityApprovalLine]): The approvals, nothing is printed when empty.
        """
        if not approvals:
            self.logger.debug("No approval waits.")
            return
        plain = self.console.probe.is_plain()
        self._put("")
        self._put(f"{self.WAITING_WORD if plain else self.WAITING_ICON} {self.WAITING_TITLE}")
        for approval in approvals:
            holders = ", ".join(approval.people) or "nobody"
            self._put(
                f"  {approval.kind.value}  {approval.ticket}  by {approval.author or '?'}  "
                f"who may approve: {', '.join(approval.roles)} ({holders})"
            )
        self.logger.debug("Printed %d approvals.", len(approvals))

    def _may_start(self, may_start: List[str]) -> None:
        """Print the tickets that may start and how to claim the first, after an empty line.

        Args:
            may_start (List[str]): The tickets, nothing is printed when empty.
        """
        if not may_start:
            self.logger.debug("No ticket may start.")
            return
        self._put("")
        self._put(self.UNCLAIMED_TITLE)
        self._put(f"  {'  '.join(may_start)}  {self.CLAIM_LINE.format(ticket=may_start[0])}")
        self.logger.debug("Printed %d tickets that may start.", len(may_start))

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: ActivityScreen) -> None:
        """Print who works on what.

        Args:
            shown (ActivityScreen): The screen.
        """
        self._header(shown)
        self._warnings(shown)
        self._people(shown)
        self._approvals(shown.approvals)
        self._may_start(shown.may_start)
        self.logger.info("Showed %d claims of %d people.", shown.claim_count(), len(shown.people))

    def no_team(self) -> None:
        """Say that no person is named, and how to add them."""
        self.console.line(LineKind.INFORMATION, self.NO_TEAM_LINE)
