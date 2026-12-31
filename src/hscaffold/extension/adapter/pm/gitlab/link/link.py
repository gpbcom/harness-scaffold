from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.model.extension.adapter.pm.enums import LinkKind
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.extension.adapter.pm.gitlab.epic.epic import GitLabEpic
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.gitlab.link.link import GitLabIssueLink
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink


class GitLabIssueLinks:
    """Link two GitLab issues, with the closest link when the instance lacks the exact one.

    Attributes:
        OPERATION (ClassVar[str]): The operation the errors name.
        EPIC_LINK (ClassVar[str]): The name of the link to a group epic.
        BLOCKED_LINK (ClassVar[str]): The name of the blocked-by issue link.
        RELATED_LINK (ClassVar[str]): The name of the closest link, which every tier has.
        EPIC_MARKER (ClassVar[str]): The line of an epic's description that says which roadmap item it stands for.
        client (GitLabIssueClient): The client of the project.
        reader (GitLabIssueReader): The reader that finds roadmap IDs.
        logger (Logger): Logger of the links.

    Notes:
        - Epics belong to a group and to GitLab's paid tiers, and blocked-by links to the paid tiers: GitLab answers 403
          or 404 elsewhere, and the link falls back to ``relates_to``.
        - **An epic is recognised by its marker, never by its title alone**, because one group may hold several
          projects with the same roadmap IDs.
        - GitLab answers 409 to a second link between two issues, so the existing links are read before one is posted.
        - The closest link logs one ``WARNING`` when it is created, and an error that also stops it is raised.
    """

    OPERATION: ClassVar[str] = "link"
    EPIC_LINK: ClassVar[str] = "epic"
    BLOCKED_LINK: ClassVar[str] = "is_blocked_by"
    RELATED_LINK: ClassVar[str] = "relates_to"
    EPIC_MARKER: ClassVar[str] = "<!-- hscaffold-epic: {project} {roadmap_id} -->"

    def __init__(self, client: GitLabIssueClient, reader: GitLabIssueReader, logger: Optional[Logger] = None) -> None:
        """Create the links.

        Args:
            client (GitLabIssueClient): The client of the project.
            reader (GitLabIssueReader): The reader that finds roadmap IDs.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.client = client
        self.reader = reader
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _issue(self, tool_id: str) -> GitLabIssue:
        """Read one issue.

        Args:
            tool_id (str): The number of the issue.

        Returns:
            GitLabIssue: The issue.
        """
        path = self.client.issue_path(self.OPERATION, tool_id)
        found = await self.client.request(self.OPERATION, "GET", path, GitLabIssue)
        self.logger.debug("Read issue %s.", tool_id)
        return found

    async def _exists(self, from_id: str, to_id: str, link_type: Optional[str]) -> bool:
        """Tell whether an issue is already linked to another.

        Args:
            from_id (str): The issue whose links are read.
            to_id (str): The number of the other issue.
            link_type (Optional[str]): The type to look for, any type when ``None``.

        Returns:
            bool: ``True`` when such a link exists.
        """
        project_id = (await self.client.details(self.OPERATION)).id
        for entry in await self.of_issue(self.OPERATION, from_id):
            if str(entry.iid) != to_id or entry.project_id != project_id:
                continue
            if link_type is None or entry.link_type == link_type:
                self.logger.debug("Issue %s is already linked to %s.", from_id, to_id)
                return True
        self.logger.debug("Issue %s is not linked to %s yet.", from_id, to_id)
        return False

    async def _post(self, from_id: str, to_id: str, link_type: str) -> None:
        """Post one issue link.

        Args:
            from_id (str): The issue the link starts from.
            to_id (str): The number of the issue it points to.
            link_type (str): The GitLab link type.
        """
        body: Dict[str, JsonValue] = {
            "target_project_id": self.client.project,
            "target_issue_iid": to_id,
            "link_type": link_type,
        }
        await self.client.send(
            self.OPERATION, "POST", self.client.issue_path(self.OPERATION, from_id, "/links"), body=body
        )
        self.logger.info("Linked issue %s to %s with %s.", from_id, to_id, link_type)

    async def _closest(self, kind: LinkKind, from_id: str, to_id: str, wanted: str) -> ItemLink:
        """Make the ``relates_to`` link, the closest one every tier has.

        Args:
            kind (LinkKind): The kind of link asked for.
            from_id (str): The issue the link starts from.
            to_id (str): The number of the issue it points to.
            wanted (str): The link GitLab could not make.

        Returns:
            ItemLink: The link, with ``exact`` false.
        """
        if not await self._exists(from_id, to_id, None):
            await self._post(from_id, to_id, self.RELATED_LINK)
            self.logger.warning(
                "GitLab cannot make the %s link of %s to %s, so the %s link was used.",
                wanted,
                from_id,
                to_id,
                self.RELATED_LINK,
            )
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=self.RELATED_LINK, exact=False)

    async def _epic(self, group: str, project: str, roadmap_id: str, title: str) -> GitLabEpic:
        """Find the epic of a roadmap item in a group, or create it.

        Args:
            group (str): The full path of the group.
            project (str): The project the roadmap item belongs to.
            roadmap_id (str): The roadmap ID of the item.
            title (str): The title of the item.

        Returns:
            GitLabEpic: The epic.
        """
        marker = self.EPIC_MARKER.format(project=project, roadmap_id=roadmap_id)
        path = "/groups/" + quote(group, safe="") + "/epics"
        for epic in await self.client.get_all(self.OPERATION, path, GitLabEpic):
            if marker in [line.strip() for line in (epic.description or "").splitlines()]:
                self.logger.debug("Found the epic of %s.", roadmap_id)
                return epic
        body: Dict[str, JsonValue] = {"title": title, "description": marker}
        created = await self.client.request(self.OPERATION, "POST", path, GitLabEpic, body=body)
        self.logger.info("Created the epic of %s.", roadmap_id)
        return created

    async def _attach(self, group: str, epic: GitLabEpic, child: GitLabIssue) -> None:
        """Put an issue in an epic, unless it is there.

        Args:
            group (str): The full path of the group.
            epic (GitLabEpic): The epic.
            child (GitLabIssue): The issue.
        """
        if child.epic is not None and child.epic.id == epic.id:
            self.logger.debug("The issue is in the epic already.")
            return
        path = f"/groups/{quote(group, safe='')}/epics/{epic.iid}/issues/{child.id}"
        await self.client.send(self.OPERATION, "POST", path)
        self.logger.info("Put issue %s in epic %s.", child.iid, epic.iid)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def of_issue(self, operation: str, tool_id: str) -> List[GitLabIssueLink]:
        """Read the links of an issue.

        Args:
            operation (str): The operation that asks.
            tool_id (str): The number of the issue.

        Returns:
            List[GitLabIssueLink]: The linked issues, without the entries GitLab describes in an unexpected shape.
        """
        path = self.client.issue_path(operation, tool_id, "/links")
        self.logger.debug("Reading the links of issue %s.", tool_id)
        return await self.client.get_all(operation, path, GitLabIssueLink)

    async def parent(self, from_id: str, to_id: str) -> ItemLink:
        """Make an issue the child of another, in a group epic when GitLab has them.

        Args:
            from_id (str): The child.
            to_id (str): The parent.

        Returns:
            ItemLink: The link, exact with an epic, else the closest one.
        """
        child = await self._issue(from_id)
        parent = await self._issue(to_id)
        details = await self.client.details(self.OPERATION)
        roadmap_id = self.reader.roadmap_id(parent.title)
        group = details.namespace_path
        if details.namespace_kind == "group" and group and roadmap_id and self.client.project:
            try:
                epic = await self._epic(group, self.client.project, roadmap_id, parent.title)
                await self._attach(group, epic, child)
            except (SEProjectToolRefusedError, SEProjectToolUnauthorizedError):
                self.logger.debug("GitLab refused the epics of group %s.", group)
            else:
                return ItemLink(
                    kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link=self.EPIC_LINK, exact=True
                )
        return await self._closest(LinkKind.PARENT, from_id, to_id, self.EPIC_LINK)

    async def blocked_by(self, from_id: str, to_id: str) -> ItemLink:
        """Make an issue blocked by another.

        Args:
            from_id (str): The blocked issue.
            to_id (str): The blocking issue.

        Returns:
            ItemLink: The link, exact with ``is_blocked_by``, else the closest one.
        """
        if not await self._exists(from_id, to_id, self.BLOCKED_LINK):
            try:
                await self._post(from_id, to_id, self.BLOCKED_LINK)
            except (SEProjectToolRefusedError, SEProjectToolUnauthorizedError):
                self.logger.debug("GitLab refused the %s link.", self.BLOCKED_LINK)
                return await self._closest(LinkKind.BLOCKED_BY, from_id, to_id, self.BLOCKED_LINK)
        return ItemLink(kind=LinkKind.BLOCKED_BY, from_id=from_id, to_id=to_id, tool_link=self.BLOCKED_LINK, exact=True)
