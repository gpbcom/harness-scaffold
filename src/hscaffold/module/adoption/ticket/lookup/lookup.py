"""Find the card, the open pull request and the doneness of each carried ticket, writing nothing."""

from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CardCheck, CarryStage, DoneCheck
from hscaffold.model.module.adoption.ticket.preview.preview import CarryPreview


class CarryLookup:
    """Finds each ticket's card and open pull request, and whether it is done, and only reads (UC-F2-10 step 5).

    Attributes:
        BRANCH_PREFIX (ClassVar[str]): What comes before the ticket id in the name of its branch.
        NEXT_COMMAND (ClassVar[str]): The next command of an approved ticket whose pull request is open.
        DEVELOP_REF (ClassVar[str]): The branch a done ticket is merged on.
        TICKETS_FOLDER (ClassVar[str]): The folder holding one folder per ticket.
        REMOTE_PREFIX (ClassVar[str]): What comes before the name of a branch of the remote.
        board (Optional[ProjectToolAdapter]): The project tool, or ``None`` when none is configured.
        host (Optional[GitHostAdapter]): The Git host, or ``None`` when none is configured.
        root (Optional[Path]): The project root, or ``None`` when Git is not to be read.
        git (GitProcess): The runner of the Git calls.
        logger (Logger): The logger.

    Notes:
        - A ticket is done when the board or Git says so (TKT-23), and a done ticket is left out of the preview.
    """

    BRANCH_PREFIX: ClassVar[str] = "feature/"
    NEXT_COMMAND: ClassVar[str] = "none, the pull request merges as it is"
    DEVELOP_REF: ClassVar[str] = "origin/develop"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    REMOTE_PREFIX: ClassVar[str] = "origin/"

    def __init__(
        self,
        board: Optional[ProjectToolAdapter] = None,
        host: Optional[GitHostAdapter] = None,
        root: Optional[Path] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Store what to read from.

        Args:
            board (Optional[ProjectToolAdapter]): The project tool, or ``None`` when none is configured.
            host (Optional[GitHostAdapter]): The Git host, or ``None`` when none is configured.
            root (Optional[Path]): The project root, or ``None`` when Git is not to be read.
            git (Optional[GitProcess]): The runner of the Git calls, a default one when ``None``.
            logger (Optional[Logger]): The logger.
        """
        self.board = board
        self.host = host
        self.root = root
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _with_card(self, ticket: CarriedTicket, items: Optional[List[BoardItem]]) -> CarriedTicket:
        """Copy one ticket with what the board showed for it.

        Args:
            ticket (CarriedTicket): The ticket.
            items (Optional[List[BoardItem]]): The board items, or ``None`` when the board was not read.

        Returns:
            CarriedTicket: The copy.
        """
        found = None if items is None else sum(item.roadmap_id == ticket.ticket for item in items)
        match found:
            case None:
                card = CardCheck.NOT_CHECKED
            case 0:
                card = CardCheck.MISSING
            case 1:
                card = CardCheck.FOUND
            case _:
                card = CardCheck.SEVERAL
        self.logger.debug("The card of %s is %s.", ticket.ticket, card)
        return ticket.model_copy(update={"card": card})

    def _board_done(self, ticket: str, items: Optional[List[BoardItem]]) -> DoneCheck:
        """Tell whether the board shows one ticket as done.

        Args:
            ticket (str): The ticket id.
            items (Optional[List[BoardItem]]): The board items, or ``None`` when the board was not read.

        Returns:
            DoneCheck: ``DONE`` when one of its items is closed or in the done column, ``OPEN`` when it has items and
            none is, else ``NOT_CHECKED``.
        """
        cards = [item for item in items or [] if item.roadmap_id == ticket]
        if any(card.closed or card.column == TicketState.DONE for card in cards):
            answer = DoneCheck.DONE
        else:
            answer = DoneCheck.OPEN if cards else DoneCheck.NOT_CHECKED
        self.logger.debug("The board says %s of %s.", answer, ticket)
        return answer

    def _either(self, first: DoneCheck, second: DoneCheck) -> DoneCheck:
        """Combine two answers, a done one winning over an open one.

        Args:
            first (DoneCheck): One answer.
            second (DoneCheck): The other answer.

        Returns:
            DoneCheck: ``DONE`` when either is, else ``OPEN`` when either is, else ``NOT_CHECKED``.
        """
        answers = (first, second)
        if DoneCheck.DONE in answers:
            done = DoneCheck.DONE
        else:
            done = DoneCheck.OPEN if DoneCheck.OPEN in answers else DoneCheck.NOT_CHECKED
        self.logger.debug("The answers %s and %s make %s.", first, second, done)
        return done

    def _with_pull_request(self, ticket: CarriedTicket, address: Optional[str]) -> CarriedTicket:
        """Copy one ticket with its open pull request, moving an approved push to the pull request stage.

        Args:
            ticket (CarriedTicket): The ticket.
            address (Optional[str]): The address of its open pull request, or ``None`` when it has none.

        Returns:
            CarriedTicket: The copy, or the ticket itself when it has no open pull request.
        """
        if address is None:
            self.logger.debug("No open pull request for %s.", ticket.ticket)
            return ticket
        self.logger.debug("The open pull request of %s is %s.", ticket.ticket, address)
        if ticket.stage != CarryStage.PUSH_APPROVED:
            return ticket.model_copy(update={"pull_request": address})
        return ticket.model_copy(
            update={"pull_request": address, "stage": CarryStage.PULL_REQUEST, "next_command": self.NEXT_COMMAND}
        )

    async def _items(self) -> Optional[List[BoardItem]]:
        """List the items of the board.

        Returns:
            Optional[List[BoardItem]]: The items, or ``None`` when the board could not be read.
        """
        if self.board is None:
            self.logger.debug("No project tool is configured, so no card is checked.")
            return None
        try:
            items = await self.board.list_items()
        except (SEError, OSError) as error:
            self.logger.warning("The board could not be listed (%s), so no card is checked.", type(error).__name__)
            return None
        self.logger.debug("Listed %d board items.", len(items))
        return items

    async def _requests(self) -> Optional[List[PullRequest]]:
        """List the open pull requests.

        Returns:
            Optional[List[PullRequest]]: The pull requests, or ``None`` when the host could not be read.
        """
        if self.host is None:
            self.logger.debug("No Git host is configured, so no pull request is checked.")
            return None
        try:
            answer = await self.host.list_pull_requests(PullRequestState.OPEN)
        except (SEError, OSError) as error:
            self.logger.warning("The pull requests could not be listed (%s), so none is checked.", type(error).__name__)
            return None
        if isinstance(answer, Degradation):
            self.logger.warning("The pull requests could not be listed, so none is checked: %s", answer.reason)
            return None
        self.logger.debug("Listed %d open pull requests.", len(answer))
        return answer

    async def _git_done(self, ticket: str) -> DoneCheck:
        """Tell whether the ticket folder has reached the develop branch of the remote.

        Args:
            ticket (str): The ticket id.

        Returns:
            DoneCheck: ``DONE`` or ``OPEN``, or ``NOT_CHECKED`` without a project root or when Git cannot tell.

        Notes:
            - A ticket folder reaches the develop branch only with its one merged commit (TKT-5).
        """
        if self.root is None:
            self.logger.debug("No project root is given, so Git is not asked about %s.", ticket)
            return DoneCheck.NOT_CHECKED
        folder = f"{self.TICKETS_FOLDER}/{ticket}"
        try:
            output = await self.git.call(["ls-tree", "--name-only", self.DEVELOP_REF, "--", folder], self.root)
        except (SEError, OSError) as error:
            self.logger.warning("Git could not tell whether %s is done (%s).", ticket, type(error).__name__)
            return DoneCheck.NOT_CHECKED
        answer = DoneCheck.DONE if output.strip() else DoneCheck.OPEN
        self.logger.debug("Git says %s of %s.", answer, ticket)
        return answer

    async def _subjects(self, request: PullRequest) -> List[str]:
        """List the subjects of the commits one pull request adds to its base branch.

        Args:
            request (PullRequest): The pull request.

        Returns:
            List[str]: The subjects, none without a project root or when Git cannot read them.
        """
        if self.root is None:
            self.logger.debug("No project root is given, so no commit of pull request %d is read.", request.number)
            return []
        commits = f"{self.REMOTE_PREFIX}{request.base}..{self.REMOTE_PREFIX}{request.head}"
        try:
            output = await self.git.call(["log", "--format=%s", commits], self.root)
        except (SEError, OSError) as error:
            self.logger.warning(
                "The commits of pull request %d could not be read (%s), so it is left unmatched.",
                request.number,
                type(error).__name__,
            )
            return []
        return output.splitlines()

    async def _addresses(self, tickets: List[str], requests: List[PullRequest]) -> Dict[str, str]:
        """Match the open pull requests to the tickets, by head branch or else by commit subjects.

        Args:
            tickets (List[str]): The ticket ids.
            requests (List[PullRequest]): The open pull requests, in the order of the host.

        Returns:
            Dict[str, str]: The address of the pull request of each ticket that has one.

        Notes:
            - A head branch named after a ticket wins over a commit match, and the first listed commit match wins.
            - A ticket id matches only as a whole id: ``T1.02`` is neither in ``T11.02`` nor in ``T1.020``.
        """
        branches = {f"{self.BRANCH_PREFIX}{ticket}": ticket for ticket in tickets}
        addresses = {branches[request.head]: request.address for request in requests if request.head in branches}
        for request in requests:
            if request.head in branches:
                continue
            subjects = await self._subjects(request)
            for ticket in tickets:
                pattern = rf"(?<![\w.]){re.escape(ticket)}(?!\d)"
                if any(re.search(pattern, subject) for subject in subjects):
                    addresses.setdefault(ticket, request.address)
        self.logger.debug("Matched a pull request to %d tickets.", len(addresses))
        return addresses

    ############################
    # Publicly Exposed Methods #
    ############################

    async def check(self, tickets: List[CarriedTicket]) -> CarryPreview:
        """Find the card and the open pull request of each ticket, and leave out the done ones.

        Args:
            tickets (List[CarriedTicket]): The tickets, which are left as they are.

        Returns:
            CarryPreview: A copy of each ticket not done with what was found, and which of the two checks were done.
        """
        items = await self._items()
        requests = await self._requests()
        addresses = await self._addresses([ticket.ticket for ticket in tickets], requests or [])
        checked: List[CarriedTicket] = []
        for ticket in tickets:
            done = self._either(self._board_done(ticket.ticket, items), await self._git_done(ticket.ticket))
            if done == DoneCheck.DONE:
                self.logger.debug("%s is done, so it is left out.", ticket.ticket)
                continue
            found = self._with_pull_request(self._with_card(ticket, items), addresses.get(ticket.ticket))
            checked.append(found.model_copy(update={"done": done}))
        self.logger.info("Looked up %d tickets, %d of them not done.", len(tickets), len(checked))
        return CarryPreview(
            tickets=checked, cards_checked=items is not None, pull_requests_checked=requests is not None
        )
