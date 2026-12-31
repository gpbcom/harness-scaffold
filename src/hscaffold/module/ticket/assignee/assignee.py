from __future__ import annotations

# Standard library imports
import asyncio
from asyncio import Lock
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Sequence, Set

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.claim.exception import (
    SEClaimAccountMissing,
    SEClaimAccountUnverified,
    SEClaimItemMissing,
    SEClaimNoAssignee,
    SEClaimPersonUnknown,
)
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.claim.item.item import ClaimItem
from hscaffold.module.board.claim.person.person import Claimant
from hscaffold.module.lifecycle.identity.identity import Identity
from hscaffold.module.ticket.assignee.exception import (
    SETicketAssigneeDeclined,
    SETicketAssigneeHeld,
    SETicketAssigneeUnattended,
    SETicketAssigneeUnverified,
)
from hscaffold.module.ticket.assignee.page.page import TicketAssigneePage
from hscaffold.module.ticket.flow import TicketFlow


class TicketAssignee(TicketFlow):
    """Claim a ticket for the verified person before it is planned or run (BR-F5-11, D44).

    Attributes:
        CONFIRM_QUESTION (ClassVar[str]): The question before unassigned tickets are claimed.
        LEAVE_QUESTION (ClassVar[str]): The question about a ticket of someone else.
        ASSIGNED_LINE (ClassVar[str]): The line of a ticket that was assigned.
        LEFT_LINE (ClassVar[str]): The line of a ticket left to its holder.
        ANSWER_FROM (ClassVar[str]): The command that answers without a terminal.
        lookup (AdapterLookup): The adapters of the configuration.
        home (Path): The home folder of the personal settings.
        settings (PersonalSettingsFile): The personal settings.
        claims (ClaimFile): The local claims file.
        clock (Callable[[], datetime]): The current time, in UTC.
        assigned (List[str]): The tickets the last ``ensure`` assigned.
        kept (List[str]): The tickets the last ``ensure`` found already assigned to the person.
        others (Dict[str, str]): The tickets the last ``ensure`` left to someone else, with the holder.
        unwritten (Dict[str, str]): The claimed tickets whose page does not hold the assignee yet, with the login.
            It is kept from one ``ensure`` to the next, until ``write_line``.
        lock (Lock): Lets one ``ensure`` at a time read, ask and claim.
        logger (Logger): Logger instance.

    Notes:
        - It is not a runnable and starts no process.
        - The Git host and the project tool are awaited, and the questions are asked in a thread.
        - Concurrent calls of ``ensure`` wait for each other, so that one never clears the results of another.
        - The assignee is read and set only through the project-management adapter, else in the ticket's page.
        - **``git config`` is never read**, and no email, token or typed answer is logged.
        - **An automation account never claims**, since only a person's verified account does.
        - A claim of a ticket with no page is kept in the claims file, and ``write_line`` writes it in the page once
          the page is opened.
    """

    CONFIRM_QUESTION: ClassVar[str] = "{tickets} will be assigned to you (@{login}). Confirm?"
    LEAVE_QUESTION: ClassVar[str] = "{ticket} is assigned to {holder}. Leave it to them? (recommended)"
    ASSIGNED_LINE: ClassVar[str] = "{ticket}: assigned to you (@{login})"
    LEFT_LINE: ClassVar[str] = "{ticket}: assigned to {holder}, left to them"
    ANSWER_FROM: ClassVar[str] = "hscaffold claim take <tickets>"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        lookup: Optional[AdapterLookup] = None,
        home: Optional[Path] = None,
        settings: Optional[PersonalSettingsFile] = None,
        claims: Optional[ClaimFile] = None,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            home (Optional[Path]): The home folder, ``Path.home()`` when ``None``.
            settings (Optional[PersonalSettingsFile]): The personal settings, those of ``home`` when ``None``.
            claims (Optional[ClaimFile]): The claims file, that of ``root`` when ``None``.
            clock (Optional[Callable[[], datetime]]): The clock, now in UTC when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.logger = logger if logger else getLogger(__name__)
        self.lookup = lookup if lookup else AdapterLookup()
        self.home = home if home else Path.home()
        self.settings = settings if settings else PersonalSettingsFile(home=self.home)
        self.claims = claims if claims else ClaimFile(root)
        self.clock = clock if clock else partial(datetime.now, UTC)
        self.assigned: List[str] = []
        self.kept: List[str] = []
        self.others: Dict[str, str] = {}
        self.unwritten: Dict[str, str] = {}
        self.lock = Lock()

    ############################
    # Internal Helpers Methods #
    ############################

    def _claimant(self, team: TeamConfig, config: HarnessConfig) -> Claimant:
        """Build the rules that tell who claims.

        Args:
            team (TeamConfig): The team.
            config (HarnessConfig): The configuration.

        Returns:
            Claimant: The claimant rules.
        """
        identity = Identity(team, self.lookup.git_host(config), self.settings)
        self.logger.debug("Built the claimant.")
        return Claimant(team, identity)

    def _names(self, person: TeamPerson) -> Set[str]:
        """Give the names a tool account of a person may go by.

        Args:
            person (TeamPerson): The person.

        Returns:
            Set[str]: The person id, git account and tool account, case folded.
        """
        return {name.casefold() for name in (person.id, person.git_account, person.pm_account) if name}

    def _page(self, ticket_id: str) -> TicketAssigneePage:
        """Give the assignee line of a ticket's page.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            TicketAssigneePage: The page.
        """
        return TicketAssigneePage(self.folder(ticket_id))

    def _recorded(self, ticket_id: str, me: TeamPerson) -> bool:
        """Tell whether the claims file holds a live claim of the ticket by the person.

        Args:
            ticket_id (str): The ID of the ticket.
            me (TeamPerson): The verified person.

        Returns:
            bool: ``True`` when the person claimed the ticket and has not released it.
        """
        record = self.claims.read().of(ticket_id)
        held = record is not None and record.person == me.id and record.release_reason is None
        self.logger.debug("A claim of %s by the person is recorded: %s.", ticket_id, held)
        return held

    def _ask(self, question: str) -> ConfirmAnswer:
        """Ask a yes or no question whose default is yes.

        Args:
            question (str): The question.

        Returns:
            ConfirmAnswer: ``YES`` or ``NO``.

        Raises:
            SETicketAssigneeUnattended: When nobody can answer.
        """
        answer = ConfirmPrompt(self.console, question, self.ANSWER_FROM, default=True).ask()
        if answer == ConfirmAnswer.UNATTENDED:
            self.logger.error("Nobody can answer the question about an assignee.")
            raise SETicketAssigneeUnattended(
                "Nobody can be asked about the assignee of a ticket.",
                f"Run `{self.ANSWER_FROM}` in a terminal, then start again.",
            )
        self.logger.debug("A question about an assignee was answered.")
        return answer

    def _leave(self, held: Dict[str, str]) -> None:
        """Tell the person that the tickets of others are left to them, whatever the answer.

        Args:
            held (Dict[str, str]): The tickets of someone else and their holder.
        """
        for ticket_id, holder in held.items():
            self._ask(self.LEAVE_QUESTION.format(ticket=ticket_id, holder=holder))
            self.console.line(LineKind.SKIPPED, self.LEFT_LINE.format(ticket=ticket_id, holder=holder))
            self.others[ticket_id] = holder
        self.logger.info("Left %d tickets to their holders.", len(held))

    def _confirm(self, ticket_ids: List[str], me: TeamPerson, team: TeamConfig) -> None:
        """Ask once before the unassigned tickets are claimed.

        Args:
            ticket_ids (List[str]): The unassigned tickets.
            me (TeamPerson): The verified person.
            team (TeamConfig): The team.

        Raises:
            SETicketAssigneeDeclined: When the person says no.

        Notes:
            - A team of one active person who already holds a claim is not asked.
        """
        alone = [person.id for person in team.people if person.active] == [me.id]
        if alone and any(record.person == me.id for record in self.claims.read().claims):
            self.logger.debug("The only active person %s claimed before, not asked.", me.id)
            return
        question = self.CONFIRM_QUESTION.format(tickets=", ".join(ticket_ids), login=me.git_account)
        if self._ask(question) == ConfirmAnswer.NO:
            self.logger.error("The person %s declined the claim of %d tickets.", me.id, len(ticket_ids))
            raise SETicketAssigneeDeclined(
                "The claim of the tickets was not confirmed.",
                "Confirm the claim, or choose other tickets.",
            )

    async def _is_mine(self, items: ClaimItem, me: TeamPerson, account: ToolAccount) -> bool:
        """Tell whether an assignee is the person who claims.

        Args:
            items (ClaimItem): The item reader, which finds the account of a person.
            me (TeamPerson): The verified person.
            account (ToolAccount): The assignee.

        Returns:
            bool: ``True`` when the handle or the account id is the person's.
        """
        if account.handle and account.handle.casefold() in self._names(me):
            self.logger.debug("The assignee has a name of the person %s.", me.id)
            return True
        mine = (await items.account_of(me)).id == account.id
        self.logger.debug("The assignee is the account of the person %s: %s.", me.id, mine)
        return mine

    async def _holder(self, team: TeamConfig, items: ClaimItem, account: ToolAccount) -> str:
        """Name the holder of an item that is someone else's.

        Args:
            team (TeamConfig): The team.
            items (ClaimItem): The item reader, which finds the account of a person.
            account (ToolAccount): The assignee.

        Returns:
            str: The team person id, else the account handle or display name.
        """
        handle = account.handle.casefold() if account.handle else None
        for person in team.people:
            if handle in self._names(person):
                self.logger.debug("The holder is the person %s, by name.", person.id)
                return person.id
        for person in team.people:
            if not person.active:
                continue
            try:
                if (await items.account_of(person)).id == account.id:
                    self.logger.debug("The holder is the person %s, by account.", person.id)
                    return person.id
            except SEClaimAccountMissing:
                self.logger.debug("The person %s has no account on the tool.", person.id)
        self.logger.debug("The holder is nobody of the team.")
        return account.handle or account.display_name

    async def _read(
        self,
        ticket_id: str,
        me: TeamPerson,
        team: TeamConfig,
        items: ClaimItem,
        free: Dict[str, Optional[BoardItem]],
        held: Dict[str, str],
    ) -> None:
        """Read one ticket and sort it into mine, someone else's or unassigned.

        Args:
            ticket_id (str): The ID of the ticket.
            me (TeamPerson): The verified person.
            team (TeamConfig): The team.
            items (ClaimItem): The item reader.
            free (Dict[str, Optional[BoardItem]]): Filled with the unassigned tickets and their item, ``None`` when the
                page holds the assignee.
            held (Dict[str, str]): Filled with the tickets of someone else and their holder.
        """
        try:
            item = await items.read(ticket_id)
        except (SEClaimNoAssignee, SEClaimItemMissing) as error:
            self.logger.debug("The page of %s decides: %s.", ticket_id, type(error).__name__)
            login = self._page(ticket_id).read()
            if login is None and self._recorded(ticket_id, me):
                self.unwritten[ticket_id] = me.git_account
                self.kept.append(ticket_id)
            elif login is None:
                free[ticket_id] = None
            elif login.casefold() == me.git_account.casefold():
                self.kept.append(ticket_id)
            else:
                person = team.person_of(login)
                held[ticket_id] = person.id if person else login
            return
        if item.assignee is None:
            free[ticket_id] = item
        elif await self._is_mine(items, me, item.assignee):
            self.kept.append(ticket_id)
        else:
            held[ticket_id] = await self._holder(team, items, item.assignee)
        self.logger.debug("Read the assignee of %s.", ticket_id)

    async def _claim(
        self,
        ticket_id: str,
        item: Optional[BoardItem],
        me: TeamPerson,
        verification: ClaimVerification,
        items: ClaimItem,
    ) -> None:
        """Assign one ticket to the person and record the claim.

        Args:
            ticket_id (str): The ID of the ticket.
            item (Optional[BoardItem]): The board item, ``None`` when the page holds the assignee.
            me (TeamPerson): The verified person.
            verification (ClaimVerification): How the person was verified.
            items (ClaimItem): The item reader.
        """
        if item is None:
            self.unwritten[ticket_id] = me.git_account
            self.write_line(ticket_id)
        else:
            await items.assign(item, await items.account_of(me))
        now = self.clock()
        record = ClaimRecord(
            ticket=ticket_id,
            person=me.id,
            verified=verification,
            claimed_at=now,
            last_activity_at=now,
            handed_over_from=None,
        )
        self.claims.write(self.claims.read().with_claim(record))
        self.console.line(LineKind.DONE, self.ASSIGNED_LINE.format(ticket=ticket_id, login=me.git_account))
        self.assigned.append(ticket_id)
        self.logger.info("Claimed %s for the person %s.", ticket_id, me.id)

    async def _settle(
        self,
        ticket_ids: Sequence[str],
        config: HarnessConfig,
        team: TeamConfig,
        me: TeamPerson,
        verification: ClaimVerification,
    ) -> List[str]:
        """Read the assignee of each ticket, leave those of others and claim the unassigned ones.

        Args:
            ticket_ids (Sequence[str]): The IDs of the tickets.
            config (HarnessConfig): The configuration.
            team (TeamConfig): The team.
            me (TeamPerson): The verified person.
            verification (ClaimVerification): How the person was verified.

        Returns:
            List[str]: The tickets the person holds, in the order given.

        Notes:
            - **The questions are asked in a thread**, so that waiting for an answer does not block the event loop.
        """
        items = ClaimItem(self.lookup.project_tool(config), BoardFile(self.root))
        free: Dict[str, Optional[BoardItem]] = {}
        held: Dict[str, str] = {}
        for ticket_id in dict.fromkeys(ticket_ids):
            await self._read(ticket_id, me, team, items, free, held)
        await asyncio.to_thread(self._leave, held)
        if free:
            await asyncio.to_thread(self._confirm, list(free), me, team)
        for ticket_id, item in free.items():
            await self._claim(ticket_id, item, me, verification, items)
        self.logger.info("Claimed %d tickets and kept %d.", len(self.assigned), len(self.kept))
        return [ticket_id for ticket_id in ticket_ids if ticket_id in self.kept or ticket_id in self.assigned]

    ############################
    # Publicly Exposed Methods #
    ############################

    def active(self) -> bool:
        """Tell whether tickets are claimed in this project.

        Returns:
            bool: ``True`` when ``harness.yaml`` has a team section.
        """
        return self.harness().team is not None

    def write_line(self, ticket_id: str) -> None:
        """Write the assignee line that a claim left to the page of the ticket, once the page is there.

        Args:
            ticket_id (str): The ID of the ticket.

        Notes:
            - Nothing is asked. A ticket with no line to write, or with no page yet, is left as it is.
        """
        login = self.unwritten.get(ticket_id)
        if login is None or not (self.folder(ticket_id) / TicketAssigneePage.FILE_NAME).is_file():
            self.logger.debug("No assignee line of %s can be written now.", ticket_id)
            return
        self._page(ticket_id).write(login)
        del self.unwritten[ticket_id]
        self.logger.info("Wrote the assignee line of %s.", ticket_id)

    async def ensure(self, ticket_ids: Sequence[str]) -> List[str]:
        """Make sure the verified person holds the tickets, claiming the unassigned ones.

        Args:
            ticket_ids (Sequence[str]): The IDs of the tickets.

        Returns:
            List[str]: The tickets the person holds, in the order given, all of them when there is no team.

        Raises:
            SETicketAssigneeUnverified: When the account is not the one of an active person.
            SETicketAssigneeUnattended: When a question is needed and nobody can answer.
            SETicketAssigneeDeclined: When the person does not confirm the claim.
            SEClaimToolUnreachable: When the project tool fails.
            SEClaimRaced: When another account claimed an item at the same time.
            SEClaimAccountMissing: When the person has no account on the project tool.
            SEProjectToolClaimedError: When the tool refuses an item another account holds.
        """
        config = self.harness()
        team = config.team
        if team is None:
            self.assigned, self.kept, self.others = [], [], {}
            self.logger.warning("There is no team section, so no ticket is claimed.")
            return list(ticket_ids)
        try:
            me, verification = await self._claimant(team, config).verified()
        except (SEClaimAccountUnverified, SEClaimPersonUnknown) as error:
            self.logger.error("The person who claims is not verified: %s.", type(error).__name__)
            raise SETicketAssigneeUnverified(
                "The person who claims cannot be verified as an active person of the team.",
                "Run `hscaffold whoami --set <id>` to state who you are.",
            ) from error
        async with self.lock:
            self.assigned, self.kept, self.others = [], [], {}
            return await self._settle(ticket_ids, config, team, me, verification)

    async def require(self, ticket_id: str) -> None:
        """Make sure the verified person holds one ticket.

        Args:
            ticket_id (str): The ID of the ticket.

        Raises:
            SETicketAssigneeHeld: When the ticket is someone else's.
        """
        if ticket_id not in await self.ensure([ticket_id]):
            holder = self.others.get(ticket_id, "another person")
            self.logger.error("The ticket %s is held by someone else.", ticket_id)
            raise SETicketAssigneeHeld(
                f"The ticket {ticket_id} is assigned to {holder}.",
                "Take another ticket, or ask the holder for a hand-over.",
            )
        self.logger.debug("The person holds %s.", ticket_id)
