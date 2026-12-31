from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.module.board.claim.conflict.conflict import ClaimConflict
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.claim.conflict.conflict import ClaimConflictScreen
from hscaffold.module.board.claim.exception import (
    SEClaimAccountMissing,
    SEClaimNotHolder,
    SEClaimTakeOverRefused,
    SEClaimTeamMissing,
    SEClaimTicketDone,
)
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.claim.idle.idle import IdleClaim
from hscaffold.module.board.claim.item.item import ClaimItem
from hscaffold.module.board.claim.person.person import Claimant
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.lifecycle.identity.identity import Identity


class TicketClaim(BoardFlow):
    """Claim, hand over and release tickets (UC-F9-03, UC-F9-06, BR-F9-01, BR-F9-07).

    Attributes:
        IDLE_DAYS (ClassVar[int]): The default idle time of a claim, in days, 0 meaning never.
        NEXT_STEP (ClassVar[str]): The next step after a claim, with the ticket as ``{ticket}``.
        home (Path): The home folder of the personal settings.
        lookup (AdapterLookup): The adapters of the configuration.
        settings (PersonalSettingsFile): The personal settings.
        claims (ClaimFile): The local claims file.
        clock (Callable[[], datetime]): The current time, in UTC.
        idle_days (int): The days with no activity after which a claim is idle.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): Logger instance.

    Notes:
        - It is not a runnable and starts no process.
        - Only the verified account is awaited on the event loop.
        - **The project tool is called from a thread**, since its HTTP client runs an event loop of its own.
        - ``git config`` is never read, and no email or token is printed or logged.
    """

    IDLE_DAYS: ClassVar[int] = 7
    NEXT_STEP: ClassVar[str] = "hscaffold ticket plan {ticket}"

    def __init__(
        self,
        root: Path,
        home: Optional[Path] = None,
        lookup: Optional[AdapterLookup] = None,
        settings: Optional[PersonalSettingsFile] = None,
        claims: Optional[ClaimFile] = None,
        clock: Optional[Callable[[], datetime]] = None,
        idle_days: Optional[int] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            home (Optional[Path]): The home folder, ``Path.home()`` when ``None``.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            settings (Optional[PersonalSettingsFile]): The personal settings, those of ``home`` when ``None``.
            claims (Optional[ClaimFile]): The claims file, that of ``root`` when ``None``.
            clock (Optional[Callable[[], datetime]]): The clock, now in UTC when ``None``.
            idle_days (Optional[int]): The idle time in days, ``IDLE_DAYS`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.logger = logger if logger else getLogger(__name__)
        self.home = home if home else Path.home()
        self.lookup = lookup if lookup else AdapterLookup()
        self.settings = settings if settings else PersonalSettingsFile(home=self.home)
        self.claims = claims if claims else ClaimFile(root)
        self.clock = clock if clock else partial(datetime.now, UTC)
        self.idle_days = self.IDLE_DAYS if idle_days is None else idle_days

    ############################
    # Internal Helpers Methods #
    ############################

    def _team(self, team: Optional[TeamConfig]) -> TeamConfig:
        """Give the team of ``harness.yaml``.

        Args:
            team (Optional[TeamConfig]): The team section.

        Returns:
            TeamConfig: The team.

        Raises:
            SEClaimTeamMissing: When the file has no team section.
        """
        if team is None:
            self.logger.error("The %s has no team section.", self.CONFIG_FILE)
            raise SEClaimTeamMissing(
                f"The {self.CONFIG_FILE} has no team section.",
                "Add a team section with its people, roles and approvers.",
            )
        return team

    def _tools(self) -> Tuple[TeamConfig, Claimant, ClaimItem]:
        """Build what every operation needs from the configuration.

        Returns:
            Tuple[TeamConfig, Claimant, ClaimItem]: The team, the claimant and the item reader.
        """
        config = self.harness()
        team = self._team(config.team)
        identity = Identity(team, self.lookup.git_host(config), self.settings)
        items = ClaimItem(self.lookup.project_tool(config), BoardFile(self.root))
        self.logger.debug("Built the claim tools.")
        return team, Claimant(team, identity), items

    def _account_matches(self, items: ClaimItem, person: TeamPerson, account: ToolAccount) -> bool:
        """Tell whether the tool account of a person is the given account.

        Args:
            items (ClaimItem): The item reader, which finds the account of a person.
            person (TeamPerson): The person.
            account (ToolAccount): The account that holds an item.

        Returns:
            bool: ``True`` when the tool account id of the person is the id of the account.
        """
        try:
            return items.account_of(person).id == account.id
        except SEClaimAccountMissing:
            self.logger.debug("The person %s has no account on the tool.", person.id)
            return False

    def _holder(self, team: TeamConfig, item: BoardItem, items: ClaimItem) -> Optional[TeamPerson]:
        """Find the person who holds an item.

        Args:
            team (TeamConfig): The team.
            item (BoardItem): The item.
            items (ClaimItem): The item reader, which finds the tool account of a person.

        Returns:
            Optional[TeamPerson]: The person whose tool account is the assignee, else ``None``.

        Notes:
            - The handle, the person id, the tool account and the git account are the fast path.
            - Otherwise the tool account id of the person of the local claim, then of each active person, is
              compared with the id of the assignee, which is all a real adapter gives.
        """
        account = item.assignee
        if account is None:
            self.logger.debug("The item %s has no assignee.", item.roadmap_id)
            return None
        names = {name.casefold() for name in (account.handle,) if name}
        for person in team.people:
            known = {person.id, person.git_account}
            if person.pm_account:
                known.add(person.pm_account)
            if names & {name.casefold() for name in known}:
                return person
        record = self.claims.read().of(item.roadmap_id)
        active = [person for person in team.people if person.active]
        recorded = [person for person in active if record is not None and person.id == record.person]
        others = [person for person in active if person not in recorded]
        for person in recorded + others:
            if self._account_matches(items, person, account):
                return person
        return None

    def _check_open(self, item: BoardItem) -> None:
        """Refuse an item that is closed or done.

        Args:
            item (BoardItem): The item.

        Raises:
            SEClaimTicketDone: When the item is closed or in the Done column.
        """
        if item.closed or item.column == TicketState.DONE:
            self.logger.error("The ticket %s is done.", item.roadmap_id)
            raise SEClaimTicketDone(
                f"The ticket {item.roadmap_id} is done.",
                "Take another ticket.",
            )

    def _conflict(
        self,
        item: BoardItem,
        account: ToolAccount,
        holder: Optional[TeamPerson],
        record: Optional[ClaimRecord],
        idle: IdleClaim,
        can_take_over: bool,
    ) -> ClaimConflict:
        """Describe a claim that is refused.

        Args:
            item (BoardItem): The item.
            account (ToolAccount): The account that holds it.
            holder (Optional[TeamPerson]): The person who holds it, if known.
            record (Optional[ClaimRecord]): The local record of the claim, if any.
            idle (IdleClaim): The idle rule.
            can_take_over (bool): Whether the caller may take it over.

        Returns:
            ClaimConflict: What the screen shows.
        """
        return ClaimConflict(
            ticket=item.roadmap_id,
            title=item.title,
            holder_id=holder.id if holder else None,
            holder_name=holder.name if holder else account.display_name,
            holder_account=account.id,
            since=record.claimed_at if record else None,
            state=item.column.value if item.column else None,
            pull_request=item.pull_request,
            last_activity_at=idle.last_activity(record) if record else None,
            idle_days=self.idle_days,
            can_take_over=can_take_over,
        )

    def _record(
        self,
        ticket: str,
        person: TeamPerson,
        verification: ClaimVerification,
        handed_over_from: Optional[str],
    ) -> None:
        """Write the claim of a ticket.

        Args:
            ticket (str): The roadmap id.
            person (TeamPerson): The person who holds the claim.
            verification (ClaimVerification): How the person was verified.
            handed_over_from (Optional[str]): The person the claim comes from, if any.
        """
        now = self.clock()
        record = ClaimRecord(
            ticket=ticket,
            person=person.id,
            verified=verification,
            claimed_at=now,
            last_activity_at=now,
            handed_over_from=handed_over_from,
        )
        self.claims.write(self.claims.read().with_claim(record))
        self.logger.info("Recorded the claim of %s by %s.", ticket, person.id)

    def _announce(self, ticket: str, person: TeamPerson) -> None:
        """Print that a ticket is claimed and the next step.

        Args:
            ticket (str): The roadmap id.
            person (TeamPerson): The person who holds it.
        """
        self.logger.debug("Announced the claim of %s.", ticket)
        self.console.line(LineKind.DONE, f"{ticket} claimed by {person.id}")
        self.console.line(LineKind.NEXT_STEP, self.NEXT_STEP.format(ticket=ticket))

    def _take_one(
        self,
        ticket: str,
        me: TeamPerson,
        verification: ClaimVerification,
        take_over: bool,
        team: TeamConfig,
        claimant: Claimant,
        items: ClaimItem,
    ) -> bool:
        """Claim one ticket.

        Args:
            ticket (str): The roadmap id.
            me (TeamPerson): The verified person.
            verification (ClaimVerification): How the person was verified.
            take_over (bool): Whether the person asks to take it over.
            team (TeamConfig): The team.
            claimant (Claimant): The claimant rules.
            items (ClaimItem): The item reader.

        Returns:
            bool: ``True`` when the ticket is claimed or held already, ``False`` when it is left on a conflict.

        Raises:
            SEClaimTakeOverRefused: When a take-over is asked without a role that allows it.
        """
        item = items.read(ticket)
        self._check_open(item)
        holder = self._holder(team, item, items)
        previous: Optional[str] = None
        if item.assignee is not None:
            if holder is not None and holder.id == me.id:
                self.logger.info("The person %s holds %s already.", me.id, ticket)
                return True
            record = self.claims.read().of(ticket)
            idle = IdleClaim(self.root, self.idle_days)
            allowed = claimant.can_take_over(me)
            if record is not None and idle.is_idle(record, item, self.clock()):
                self.logger.info("The claim of %s is idle, released.", ticket)
                previous = None
            elif take_over and allowed:
                self.logger.debug("%s takes %s over.", me.id, ticket)
                previous = holder.id if holder else None
            elif take_over:
                self.logger.error("The person %s may not take over.", me.id)
                raise SEClaimTakeOverRefused(
                    f"The person {me.id!r} may not take {ticket} over.",
                    "Ask a person whose role has take-over, or ask the holder for a hand-over.",
                )
            else:
                conflict = self._conflict(item, item.assignee, holder, record, idle, allowed)
                self.logger.warning("The ticket %s is held by another person, left.", ticket)
                ClaimConflictScreen(self.console).show(conflict, self.clock())
                return False
            items.unassign(item)
        items.assign(item, items.account_of(me))
        self._record(ticket, me, verification, previous)
        self._announce(ticket, me)
        return True

    def _take_all(
        self,
        ticket_ids: List[str],
        me: TeamPerson,
        verification: ClaimVerification,
        take_over: bool,
        team: TeamConfig,
        claimant: Claimant,
        items: ClaimItem,
    ) -> ExitCode:
        """Claim each ticket in turn.

        Args:
            ticket_ids (List[str]): The roadmap ids.
            me (TeamPerson): The verified person.
            verification (ClaimVerification): How the person was verified.
            take_over (bool): Whether the person asks to take held tickets over.
            team (TeamConfig): The team.
            claimant (Claimant): The claimant rules.
            items (ClaimItem): The item reader.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` when every ticket is claimed or held already, else ``ExitCode.FAILURE``.
        """
        code = ExitCode.SUCCESS
        for ticket in ticket_ids:
            if not self._take_one(ticket, me, verification, take_over, team, claimant, items):
                code = ExitCode.FAILURE
        self.logger.debug("Took %d tickets.", len(ticket_ids))
        return code

    def _hand_over_one(
        self,
        ticket_id: str,
        to: str,
        me: TeamPerson,
        verification: ClaimVerification,
        team: TeamConfig,
        claimant: Claimant,
        items: ClaimItem,
    ) -> ExitCode:
        """Hand one ticket over.

        Args:
            ticket_id (str): The roadmap id.
            to (str): The id of the receiver.
            me (TeamPerson): The verified person.
            verification (ClaimVerification): How the person was verified.
            team (TeamConfig): The team.
            claimant (Claimant): The claimant rules.
            items (ClaimItem): The item reader.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SEClaimNotHolder: When the caller does not hold the claim.
        """
        item = items.read(ticket_id)
        holder = self._holder(team, item, items)
        if holder is None or holder.id != me.id:
            self.logger.error("The person %s does not hold %s.", me.id, ticket_id)
            raise SEClaimNotHolder(
                f"The person {me.id!r} does not hold {ticket_id}, {holder.id if holder else 'nobody'} does.",
                "Only the holder can hand a ticket over.",
            )
        receiver = claimant.receiver(to)
        if receiver.id == me.id:
            self.logger.info("Handed %s over to oneself, nothing done.", ticket_id)
            return ExitCode.SUCCESS
        account = items.account_of(receiver)
        items.unassign(item)
        items.assign(item, account)
        self._record(ticket_id, receiver, verification, me.id)
        self.logger.info("Handed %s over from %s to %s.", ticket_id, me.id, receiver.id)
        self.console.line(LineKind.DONE, f"{ticket_id} handed over from {me.id} to {receiver.id}")
        return ExitCode.SUCCESS

    def _release_one(
        self, ticket_id: str, me: TeamPerson, team: TeamConfig, claimant: Claimant, items: ClaimItem
    ) -> ExitCode:
        """Release one ticket.

        Args:
            ticket_id (str): The roadmap id.
            me (TeamPerson): The verified person.
            team (TeamConfig): The team.
            claimant (Claimant): The claimant rules.
            items (ClaimItem): The item reader.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``, also when the item had no assignee.

        Raises:
            SEClaimNotHolder: When the caller neither holds the claim nor may take over.
        """
        item = items.read(ticket_id)
        if item.assignee is not None:
            holder = self._holder(team, item, items)
            if (holder is None or holder.id != me.id) and not claimant.can_take_over(me):
                self.logger.error("The person %s may not release %s.", me.id, ticket_id)
                raise SEClaimNotHolder(
                    f"The person {me.id!r} does not hold {ticket_id}.",
                    "Only the holder or a person with take-over can release a ticket.",
                )
            items.unassign(item)
        else:
            self.logger.debug("The ticket %s has no assignee.", ticket_id)
        self.claims.write(self.claims.read().without(ticket_id))
        self.logger.info("Released %s.", ticket_id)
        self.console.line(LineKind.DONE, f"{ticket_id} released")
        return ExitCode.SUCCESS

    ############################
    # Publicly Exposed Methods #
    ############################

    def release_idle(self) -> ExitCode:
        """Release every claim that has been left idle.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.
        """
        _, _, items = self._tools()
        idle = IdleClaim(self.root, self.idle_days)
        now = self.clock()
        released = 0
        for record in self.claims.read().claims:
            item = items.read(record.ticket)
            if not idle.is_idle(record, item, now):
                continue
            items.unassign(item)
            self.claims.write(self.claims.read().without(record.ticket))
            self.console.line(
                LineKind.DONE, f"{record.ticket} released from {record.person}, {ClaimReleaseReason.IDLE.value}"
            )
            self.logger.info("Released the idle claim of %s.", record.ticket)
            released += 1
        self.logger.debug("Released %d idle claims.", released)
        return ExitCode.SUCCESS

    async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode:
        """Claim tickets for the verified person.

        Args:
            ticket_ids (List[str]): The roadmap ids.
            take_over (bool): Whether to take a held ticket over, which a role with ``take_over`` may do.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` when every ticket is claimed or held already, else ``ExitCode.FAILURE``.
        """
        team, claimant, items = self._tools()
        me, verification = await claimant.verified()
        self.logger.debug("Taking %s from a thread.", ticket_ids)
        return await asyncio.to_thread(self._take_all, ticket_ids, me, verification, take_over, team, claimant, items)

    async def hand_over(self, ticket_id: str, to: str) -> ExitCode:
        """Hand a ticket the caller holds over to another person.

        Args:
            ticket_id (str): The roadmap id.
            to (str): The id of the receiver.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SEClaimNotHolder: When the caller does not hold the claim.
        """
        team, claimant, items = self._tools()
        me, verification = await claimant.verified()
        self.logger.debug("Handing %s over from a thread.", ticket_id)
        return await asyncio.to_thread(self._hand_over_one, ticket_id, to, me, verification, team, claimant, items)

    async def release(self, ticket_id: str) -> ExitCode:
        """Release a ticket, as its holder or a person who may take over.

        Args:
            ticket_id (str): The roadmap id.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``, also when the item had no assignee.

        Raises:
            SEClaimNotHolder: When the caller neither holds the claim nor may take over.
        """
        team, claimant, items = self._tools()
        me, _ = await claimant.verified()
        self.logger.debug("Releasing %s from a thread.", ticket_id)
        return await asyncio.to_thread(self._release_one, ticket_id, me, team, claimant, items)
