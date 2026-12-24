"""The flow behind ``hscaffold board --team``, which shows who works on what."""

from __future__ import annotations

# Standard library imports
import asyncio
import json
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.activity.activity import ActivityScreenView
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.module.board.activity.screen.screen import ActivityScreen
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell
from hscaffold.module.board.activity.approval.approval import WaitingApprovals
from hscaffold.module.board.activity.screen.screen import ActivityScreenBuilder
from hscaffold.module.board.activity.start.start import UnclaimedTickets
from hscaffold.module.board.claim.claim import TicketClaim
from hscaffold.module.board.claim.exception import SEClaimError
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.view.view import BoardView
from hscaffold.module.ticket.start.rule.rule import StartRule


class TeamActivityView(BoardFlow):
    """Show who works on what, the flow behind ``hscaffold board --team`` (UC-F9-07, S-F9-01).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        ERROR_LINE (ClassVar[str]): What is said when neither the cache nor the tool was read.
        PERSON_LINE (ClassVar[str]): What is said when the person asked for is unknown.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        board (BoardView): The board, which reads the screen and handles the command without the team options.
        claims (ClaimFile): The claims file.
        idle_days (int): The days with no activity after which a claim is released, 0 for never.
        clock (Callable[[], datetime]): Gives the current time, in UTC.
        rule (Optional[StartRule]): The start rule of the unclaimed tickets, their own read-only one when ``None``.
        logger (Logger): The logger of the flow.

    Notes:
        - **No tracked file is ever written** (BR-F6-02): nothing is claimed, moved or approved.
    """

    ERROR_LINE: ClassVar[str] = "The board cannot be read: no cache and no tool."
    PERSON_LINE: ClassVar[str] = "No person {person} in team.people."

    def __init__(
        self,
        root: Path,
        plain: bool = False,
        console: Optional[TerminalConsole] = None,
        board: Optional[BoardView] = None,
        claims: Optional[ClaimFile] = None,
        idle_days: Optional[int] = None,
        clock: Optional[Callable[[], datetime]] = None,
        rule: Optional[StartRule] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            plain (bool): Whether plain output is asked for, used when no console is given.
            console (Optional[TerminalConsole]): The console, one probing the terminal when ``None``.
            board (Optional[BoardView]): The board, the one of the root when ``None``.
            claims (Optional[ClaimFile]): The claims file, the one of the root when ``None``.
            idle_days (Optional[int]): The idle time of a claim in days, ``TicketClaim.IDLE_DAYS`` when ``None``.
            clock (Optional[Callable[[], datetime]]): Gives the current time in UTC, the system clock when ``None``.
            rule (Optional[StartRule]): The start rule of the unclaimed tickets, their own one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(root, console if console else TerminalConsole(ModeProbe(plain=plain)))
        self.board = board if board else BoardView(root, console=self.console)
        self.claims = claims if claims else ClaimFile(root)
        self.idle_days = TicketClaim.IDLE_DAYS if idle_days is None else idle_days
        self.clock: Callable[[], datetime] = clock if clock else partial(datetime.now, UTC)
        self.rule = rule
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _known(self, team: TeamConfig, person: str) -> bool:
        """Say whether an active person of the team has an id.

        Args:
            team (TeamConfig): The team of the project.
            person (str): The id looked for.

        Returns:
            bool: ``True`` when an active person has it.
        """
        known = any(member.active and member.id == person for member in team.people)
        self.logger.debug("The person asked for is known: %s.", known)
        return known

    def _claim_register(self) -> ClaimRegister:
        """Read the claims of the tickets.

        Returns:
            ClaimRegister: The register, empty when the claims file cannot be read.
        """
        try:
            register = self.claims.read()
        except SEClaimError as error:
            self.logger.warning("The claims are not shown: %s.", type(error).__name__)
            return ClaimRegister()
        self.logger.debug("Read %d claims.", len(register.claims))
        return register

    ############################
    # Publicly Exposed Methods #
    ############################

    def entry(
        self,
        subcommand: Optional[str],
        leave: Callable[[int], None],
        sync: bool,
        phase: Optional[str],
        as_json: bool,
        team: bool,
        person: Optional[str],
    ) -> None:
        """Show the board or the team screen when no subcommand is invoked, for the command, which holds no logic.

        Args:
            subcommand (Optional[str]): The subcommand being invoked, ``None`` when there is none.
            leave (Callable[[int], None]): What ends the command with an exit code.
            sync (bool): Whether the board tool is read first.
            phase (Optional[str]): The only phase to show, ``None`` for every phase.
            as_json (bool): Whether the screen is printed as JSON.
            team (bool): Whether the team screen is asked for.
            person (Optional[str]): The id of the only person to show, which asks for the team screen too.

        Raises:
            SEBoardConfigRefused: If the configuration is refused.
            SEBoardModuleOff: If the board module is switched off.
        """
        if subcommand is not None:
            self.logger.debug("The subcommand %s runs, the board is not shown.", subcommand)
            return
        if not team and person is None:
            self.logger.debug("No team option, the board is shown.")
            self.board.entry(subcommand, leave, sync, phase, as_json)
            return
        code = asyncio.run(self.show(sync, phase, as_json, person))
        self.logger.info("Showed who works on what with the exit code %d.", int(code))
        leave(int(code))

    async def show(
        self,
        sync: bool = False,
        phase: Optional[str] = None,
        as_json: bool = False,
        person: Optional[str] = None,
    ) -> ExitCode:
        """Show who works on what, or the board when no people are named.

        Args:
            sync (bool): Whether the board tool is read first.
            phase (Optional[str]): The only phase to show, ``None`` for every phase.
            as_json (bool): Whether the screen is printed as JSON.
            person (Optional[str]): The id of the only person to show, everyone when ``None``.

        Returns:
            ExitCode: ``SUCCESS``, ``FAILURE`` when the board cannot be read, ``USAGE`` when the phase or the person
                is unknown.

        Raises:
            SEBoardConfigRefused: If the configuration is refused.
            SEBoardModuleOff: If the board module is switched off.
        """
        config = self.harness()
        if config.team is None:
            code = await self.board.show(sync, phase, as_json)
            if not as_json:
                ActivityScreenView(self.console).no_team()
            self.logger.info("Showed the board, no people being named.")
            return code
        if person is not None and not self._known(config.team, person):
            self.logger.warning("The person asked for is not in the team.")
            self.console.line(LineKind.REFUSED, self.PERSON_LINE.format(person=person))
            return ExitCode.USAGE
        code, screen = await self.board.screen(sync, phase)
        if screen is None:
            self.logger.debug("No board screen to group by person.")
            return code
        if screen.source is BoardDataSource.FILES:
            self.logger.warning("Neither the cache nor the board tool was read.")
            self.console.line(LineKind.FAILED, self.ERROR_LINE)
            return ExitCode.FAILURE
        claims = self._claim_register()
        builder = ActivityScreenBuilder(self.root, self.idle_days, self.clock)
        people, unknown = builder.people(config.team, screen.phases, claims, person)
        tickets = [ticket for block in screen.phases for ticket in block.tickets]
        approvals = WaitingApprovals(self.root, config.team).lines(tickets, claims)
        rows = {row.id: row for row in self.board.outline.roadmap.rows()}
        may_start = await UnclaimedTickets(self.root, config, self.rule).tickets(screen.phases, rows)
        activity = ActivityScreen(
            project=screen.project,
            tool=screen.tool,
            source=screen.source,
            data_age_s=screen.data_age_s,
            tool_unread=screen.tool_unread,
            host_unread=any(ticket.link.cell == PullRequestCell.UNKNOWN for ticket in tickets),
            people=people,
            unknown=unknown,
            approvals=approvals,
            may_start=may_start,
            warnings=screen.warnings,
        )
        if as_json:
            self.console.write(json.dumps(activity.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True))
        else:
            ActivityScreenView(self.console).display(activity)
        self.logger.info("Showed the work of %d people.", len(people))
        return ExitCode.SUCCESS
