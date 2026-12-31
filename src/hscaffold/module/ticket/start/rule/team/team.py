from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation as GitDegradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation as ToolDegradation
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.module.ticket.start.rule.team.change.change import PullRequestChanges
from hscaffold.module.ticket.start.rule.team.publication.publication import StartPublication


class StartTeam:
    """The condition of the start rule across every person's open tickets, pull requests and records.

    Attributes:
        TICKET_HOLDER (ClassVar[str]): The label of the paths another person's ticket holds.
        PULL_HOLDER (ClassVar[str]): The label of the paths an open pull request holds.
        PREREQUISITE_REASON (ClassVar[str]): The refusal for a prerequisite another person has not finished.
        UNREACHABLE_REASON (ClassVar[str]): The refusal when a place cannot be reached.
        HOST_PLACE (ClassVar[str]): The name of the Git host in a refusal.
        TOOL_PLACE (ClassVar[str]): The name of the project-management tool in a refusal.
        UNREAD_PULL_REASON (ClassVar[str]): The refusal when the files of a pull request cannot be read.
        UNREAD_RECORD_REASON (ClassVar[str]): The refusal when the record of a ticket cannot be read.
        UNPUBLISHED_REASON (ClassVar[str]): The refusal when this ticket's record cannot be published.
        NOT_VISIBLE_NOTE (ClassVar[str]): The note given when there is no project-management tool.
        FORCED_COMMENT (ClassVar[str]): The comment on an item whose ticket a forced start overlaps.
        UNKNOWN_PERSON (ClassVar[str]): The person named when the ticket has no assignee.
        root (Path): The folder of the person's clone.
        config (HarnessConfig): The harness configuration.
        host (Optional[GitHostAdapter]): The Git host adapter, built by the first read when not given.
        tool (Optional[ProjectToolAdapter]): The project-management adapter, built by the first read when not given.
        changes (PullRequestChanges): The reader of the files a pull request changes.
        publication (StartPublication): The writer and reader of the published records.
        holders (List[Tuple[str, List[str]]]): The label and paths of each holder of the last read, sorted by label.
        owners (Dict[str, str]): The display name of the person of each other ticket of the last read.
        notes (List[str]): The notes of the last read.
        person (Optional[str]): The display name of the person starting, when the ticket's item has an assignee.
        items (Dict[str, BoardItem]): The items of the board at the last read, by ticket.
        logger (Logger): Logger instance.

    Notes:
        - **Anything that cannot be read refuses the start**, but a degradation of the list of pull requests, as
          such a host has none to show.
        - Reasons, notes and logs name only tickets, paths, pull request numbers and display names.
    """

    TICKET_HOLDER: ClassVar[str] = "{ticket} of {person}"
    PULL_HOLDER: ClassVar[str] = "open pull request #{number}"
    PREREQUISITE_REASON: ClassVar[str] = "Prerequisite {ticket} of {person} is not done."
    UNREACHABLE_REASON: ClassVar[str] = "The {place} cannot be reached, so the start is refused."
    HOST_PLACE: ClassVar[str] = "Git host"
    TOOL_PLACE: ClassVar[str] = "project-management tool"
    UNREAD_PULL_REASON: ClassVar[str] = (
        "The changed files of open pull request #{number} cannot be read, so the start is refused."
    )
    UNREAD_RECORD_REASON: ClassVar[str] = (
        "The record of {ticket} cannot be read from its item, so the start is refused."
    )
    UNPUBLISHED_REASON: ClassVar[str] = (
        "The areas and plan files of {ticket} cannot be published on its item, so the start is refused."
    )
    NOT_VISIBLE_NOTE: ClassVar[str] = (
        "Other people's local work is not visible: only the pull requests the Git host shows are read."
    )
    FORCED_COMMENT: ClassVar[str] = (
        "{ticket} of {person} was started with --force although it overlaps this ticket: {reasons}"
    )
    UNKNOWN_PERSON: ClassVar[str] = "the person starting"

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        host: Optional[GitHostAdapter] = None,
        tool: Optional[ProjectToolAdapter] = None,
        changes: Optional[PullRequestChanges] = None,
        publication: Optional[StartPublication] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the condition, without calling out to anything.

        Args:
            root (Path): The folder of the person's clone.
            config (HarnessConfig): The harness configuration.
            host (Optional[GitHostAdapter]): The Git host adapter, looked up at first use when omitted.
            tool (Optional[ProjectToolAdapter]): The project-management adapter, looked up at first use when omitted.
            changes (Optional[PullRequestChanges]): The reader of changed files, one over ``root`` when omitted.
            publication (Optional[StartPublication]): The writer and reader of records, a new one when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.config = config
        self.host = host
        self.tool = tool
        self.changes = changes if changes else PullRequestChanges(root)
        self.publication = publication if publication else StartPublication()
        self.holders: List[Tuple[str, List[str]]] = []
        self.owners: Dict[str, str] = {}
        self.notes: List[str] = []
        self.person: Optional[str] = None
        self.items: Dict[str, BoardItem] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _own_tickets(self, ticket_id: str) -> Set[str]:
        """Find the tickets of the person starting.

        Args:
            ticket_id (str): The ticket being started.

        Returns:
            Set[str]: The ticket and every ticket held by the assignee of its item.
        """
        item = self.items.get(ticket_id)
        holder = item.assignee if item else None
        held = {
            other.roadmap_id
            for other in self.items.values()
            if holder is not None and other.assignee is not None and other.assignee.id == holder.id
        }
        self.logger.debug("The person starting %s holds %d items.", ticket_id, len(held))
        return held | {ticket_id}

    async def _list_items(self) -> bool:
        """Remember the items of the board, building the adapter at first use.

        Returns:
            bool: ``False`` when the tool cannot be reached.
        """
        if self.tool is None:
            self.tool = AdapterLookup().project_tool(self.config)
        try:
            listed = await self.tool.list_items()
        except SEProjectToolError:
            self.logger.warning("The project-management tool cannot be reached to list its items.")
            return False
        self.items = {item.roadmap_id: item for item in listed}
        self.logger.debug("The board holds %d items.", len(self.items))
        return True

    async def _comments(self, tool_id: str) -> Optional[List[str]]:
        """Read the comments of one item.

        Args:
            tool_id (str): The id of the item in the tool.

        Returns:
            Optional[List[str]]: The comments, or ``None`` when they cannot be read.
        """
        if self.tool is None:
            self.logger.debug("There is no project-management tool to read comments from.")
            return None
        try:
            comments = await self.tool.comments(tool_id)
        except SEProjectToolError:
            self.logger.warning("The project-management tool cannot be reached to read comments.")
            return None
        if isinstance(comments, ToolDegradation):
            self.logger.warning("The project-management tool cannot read comments.")
            return None
        return comments

    async def _comment(self, tool_id: str, body: str) -> bool:
        """Write one comment on one item.

        Args:
            tool_id (str): The id of the item in the tool.
            body (str): The text of the comment.

        Returns:
            bool: ``True`` once the comment is written.
        """
        if self.tool is None:
            self.logger.debug("There is no project-management tool to comment with.")
            return False
        try:
            degradation = await self.tool.comment(tool_id, body)
        except SEProjectToolError:
            self.logger.warning("The project-management tool cannot be reached to write a comment.")
            return False
        if degradation is not None:
            self.logger.warning("The project-management tool cannot write comments.")
            return False
        return True

    async def _records(self, ticket_id: str) -> List[str]:
        """Add the holders the records of other people's open items give.

        Args:
            ticket_id (str): The ticket being started.

        Returns:
            List[str]: The refusal reasons of the records that cannot be read.
        """
        own = self._own_tickets(ticket_id)
        reasons: List[str] = []
        for roadmap_id, item in self.items.items():
            done = item.closed or item.column is TicketState.DONE
            if roadmap_id in own or done or item.assignee is None:
                continue
            name = item.assignee.display_name
            self.owners[roadmap_id] = name
            if item.tool_id is None:
                self.logger.debug("The item of %s has no id to read its record from.", roadmap_id)
                continue
            comments = await self._comments(item.tool_id)
            if comments is None:
                reasons.append(self.UNREAD_RECORD_REASON.format(ticket=roadmap_id))
                continue
            paths = self.publication.paths(roadmap_id, comments)
            if paths is not None:
                self.holders.append((self.TICKET_HOLDER.format(ticket=roadmap_id, person=name), paths))
        self.logger.debug("%d tickets of other people are open.", len(self.owners))
        return reasons

    async def _pull_requests(self, ticket_id: str) -> List[str]:
        """Add the holders the open pull requests of other people give.

        Args:
            ticket_id (str): The ticket being started.

        Returns:
            List[str]: The refusal reasons of what cannot be read.
        """
        if self.host is None:
            self.host = AdapterLookup().git_host(self.config)
        try:
            self.logger.debug("Listing the open pull requests.")
            listed = await self.host.list_pull_requests(PullRequestState.OPEN)
        except SEGitHostError:
            self.logger.warning("The Git host cannot be reached to list its pull requests.")
            return [self.UNREACHABLE_REASON.format(place=self.HOST_PLACE)]
        if isinstance(listed, GitDegradation):
            self.logger.debug("The Git host lists no pull requests, so none is read.")
            return []
        own = self._own_tickets(ticket_id)
        reasons: List[str] = []
        for request in listed:
            if request.head.rsplit("/", 1)[-1] in own:
                self.logger.debug("Pull request %d belongs to the person starting.", request.number)
                continue
            files = await self.changes.files(request)
            if files is None:
                self.logger.warning("The changed files of pull request %d cannot be read.", request.number)
                reasons.append(self.UNREAD_PULL_REASON.format(number=request.number))
                continue
            self.holders.append((self.PULL_HOLDER.format(number=request.number), files))
        return reasons

    async def _tell(self, ticket_id: str, reasons: Sequence[str]) -> List[str]:
        """Write the comment of a forced start on each item a reason names.

        Args:
            ticket_id (str): The ticket started with ``--force``.
            reasons (Sequence[str]): The reasons the start would have been refused for.

        Returns:
            List[str]: The sorted tickets commented on.
        """
        body = self.FORCED_COMMENT.format(
            ticket=ticket_id, person=self.person or self.UNKNOWN_PERSON, reasons=" ".join(reasons)
        )
        commented: List[str] = []
        for other, name in self.owners.items():
            label = self.TICKET_HOLDER.format(ticket=other, person=name)
            item = self.items[other]
            if item.tool_id is None or not any(label in reason for reason in reasons):
                continue
            if await self._comment(item.tool_id, body):
                self.logger.info("Commented on %s about the forced start of %s.", other, ticket_id)
                commented.append(other)
        self.logger.debug("The forced start of %s was told to %d tickets.", ticket_id, len(commented))
        return sorted(commented)

    ############################
    # Publicly Exposed Methods #
    ############################

    def owner(self, ticket_id: str) -> Optional[str]:
        """Name the person of another ticket, as the last read found it.

        Args:
            ticket_id (str): The ticket.

        Returns:
            Optional[str]: The display name, or ``None`` when the ticket is no open ticket of another person.
        """
        return self.owners.get(ticket_id)

    async def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]:
        """Comment on the items of the other people's tickets a forced start overlaps, after a read.

        Args:
            ticket_id (str): The ticket started with ``--force``.
            reasons (Sequence[str]): The reasons the start would have been refused for.

        Returns:
            List[str]: The sorted tickets commented on.
        """
        return await self._tell(ticket_id, reasons)

    async def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]:
        """Publish the areas and plan files of the ticket on its item, after a read.

        Args:
            ticket_id (str): The ticket being started.
            paths (Sequence[str]): Its areas and plan files.

        Returns:
            Optional[str]: The refusal reason when the record cannot be published, otherwise ``None``.
        """
        if self.config.project_management.tool is ProjectManagementTool.NONE:
            self.logger.debug("There is no project-management tool, so %s publishes nothing.", ticket_id)
            return None
        refusal = self.UNPUBLISHED_REASON.format(ticket=ticket_id)
        item = self.items.get(ticket_id)
        if item is None or item.tool_id is None:
            self.logger.warning("%s has no item to publish its record on.", ticket_id)
            return refusal
        body = self.publication.body(ticket_id, paths)
        comments = await self._comments(item.tool_id)
        published = None if comments is None else self.publication.paths(ticket_id, comments)
        if published is not None and published == self.publication.paths(ticket_id, [body]):
            self.logger.debug("The record of %s is already published.", ticket_id)
            return None
        if not await self._comment(item.tool_id, body):
            self.logger.warning("The record of %s is not published.", ticket_id)
            return refusal
        self.logger.info("Published the record of %s.", ticket_id)
        return None

    async def read(self, ticket_id: str) -> List[str]:
        """Read every person's open tickets, records and pull requests.

        Args:
            ticket_id (str): The ticket being started.

        Returns:
            List[str]: The refusal reasons, the tool's before the host's, empty when everything was read.
        """
        self.holders, self.owners, self.notes, self.items = [], {}, [], {}
        self.person = None
        reasons: List[str] = []
        if self.config.project_management.tool is ProjectManagementTool.NONE:
            self.logger.debug("There is no project-management tool, so only pull requests are read.")
            self.notes.append(self.NOT_VISIBLE_NOTE)
        elif not await self._list_items():
            self.logger.debug("The items could not be listed.")
            return [self.UNREACHABLE_REASON.format(place=self.TOOL_PLACE)]
        else:
            item = self.items.get(ticket_id)
            self.person = item.assignee.display_name if item and item.assignee else None
            self.logger.debug("Reading the records.")
            reasons = await self._records(ticket_id)
        reasons += await self._pull_requests(ticket_id)
        self.holders.sort(key=lambda holder: holder[0])
        self.logger.debug("Read %d holders and %d reasons for %s.", len(self.holders), len(reasons), ticket_id)
        return reasons
