from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Type, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.jira.assignee.assignee import JiraAssignee
from hscaffold.extension.adapter.pm.jira.client.client import JiraClient
from hscaffold.extension.adapter.pm.jira.reader.reader import JiraReader
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.core.credential.token.token import CredentialToken
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import (
    BoardItemKind,
    FiledIssueKind,
    LinkKind,
    PmCapability,
    TicketState,
)
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolColumnError,
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class JiraAdapter(ProjectToolAdapter):
    """The Jira Cloud project-management adapter, on the REST API v3 (REQ-T04-03).

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``jira``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What Jira does natively.
        FIELDS (ClassVar[str]): The issue fields every read asks for.
        PAGE_SIZE_ITEMS (ClassVar[int]): The number of issues one search page asks for.
        FINGERPRINT_LABEL (ClassVar[str]): The label that makes the filing of an issue idempotent.
        PERMISSIONS (ClassVar[Dict[str, Tuple[str, ...]]]): The Jira permissions each operation needs.
        NEEDED (ClassVar[Tuple[str, ...]]): Every permission the adapter needs, sorted.
        ACCOUNT_TYPE (ClassVar[str]): The type of the accounts of people.
        CREDENTIAL_ACTION (ClassVar[str]): What a person does when the credential is missing or malformed.
        REFUSED_ACTION (ClassVar[str]): What a person does when Jira refuses or does not hold what is asked.
        SETTINGS_ACTION (ClassVar[str]): What a person does when the site or the project is not set.
        credentials (CredentialStore): The store the token is read from.
        client (Optional[JiraClient]): The client, built at the first call that needs it.
        reader (Optional[JiraReader]): The reader of Jira's JSON, built with the client.
        logger (Logger): Logger of the adapter.

    Notes:
        - The constructor reads no credential and makes no call.
        - **Neither the email nor the token is ever returned, logged or quoted in an error.**
    """

    ID: ClassVar[str] = "jira"
    DISPLAY_NAME: ClassVar[str] = "Jira"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {
            PmCapability.ASSIGNEES,
            PmCapability.BLOCKED_BY_LINKS,
            PmCapability.LABELS,
            PmCapability.MILESTONES,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        }
    )
    FIELDS: ClassVar[str] = "summary,status,labels,assignee,fixVersions,parent,issuetype,issuelinks"
    PAGE_SIZE_ITEMS: ClassVar[int] = 100
    FINGERPRINT_LABEL: ClassVar[str] = "hscaffold-fingerprint-{fingerprint}"
    PERMISSIONS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "check_access": ("BROWSE_PROJECTS",),
        "ensure_project": ("BROWSE_PROJECTS",),
        "columns": ("BROWSE_PROJECTS",),
        "check_columns": ("BROWSE_PROJECTS",),
        "read_item": ("BROWSE_PROJECTS",),
        "list_items": ("BROWSE_PROJECTS",),
        "find_account": ("BROWSE_PROJECTS", "USER_PICKER"),
        "board_url": ("BROWSE_PROJECTS",),
        "create_item": ("ADMINISTER_PROJECTS", "BROWSE_PROJECTS", "CREATE_ISSUES", "RESOLVE_ISSUES"),
        "file_issue": ("BROWSE_PROJECTS", "CREATE_ISSUES"),
        "update_item": ("BROWSE_PROJECTS", "EDIT_ISSUES"),
        "ensure_labels": ("EDIT_ISSUES",),
        "remove_label": ("EDIT_ISSUES",),
        "link": ("EDIT_ISSUES", "LINK_ISSUES"),
        "move_item": ("BROWSE_PROJECTS", "TRANSITION_ISSUES"),
        "close_item": ("BROWSE_PROJECTS", "TRANSITION_ISSUES"),
        "assign": ("ASSIGN_ISSUES", "BROWSE_PROJECTS"),
        "unassign": ("ASSIGN_ISSUES",),
        "ensure_milestone": ("ADMINISTER_PROJECTS", "BROWSE_PROJECTS"),
        "close_milestone": ("ADMINISTER_PROJECTS", "BROWSE_PROJECTS"),
    }
    NEEDED: ClassVar[Tuple[str, ...]] = (
        "ADMINISTER_PROJECTS",
        "ASSIGN_ISSUES",
        "BROWSE_PROJECTS",
        "CREATE_ISSUES",
        "EDIT_ISSUES",
        "LINK_ISSUES",
        "RESOLVE_ISSUES",
        "TRANSITION_ISSUES",
        "USER_PICKER",
    )
    ACCOUNT_TYPE: ClassVar[str] = "atlassian"
    CREDENTIAL_ACTION: ClassVar[str] = (
        "Run hscaffold credentials set jira, or set HSCAFFOLD_JIRA_TOKEN, to <email>:<api-token>."
    )
    REFUSED_ACTION: ClassVar[str] = "Check the Jira project, then try again."
    SETTINGS_ACTION: ClassVar[str] = "Set project-management.site and project-management.project in harness.yaml."

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        credentials: Optional[CredentialStore] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter, reading no credential and making no call.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            credentials (Optional[CredentialStore]): The store the token is read from, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        self.credentials = credentials if credentials else CredentialStore()
        self.client: Optional[JiraClient] = None
        self.reader: Optional[JiraReader] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _settings(self, operation: str) -> Tuple[str, str]:
        """Read the site and the project key of the configuration.

        Args:
            operation (str): The operation that needs them.

        Returns:
            Tuple[str, str]: The site and the project key.

        Raises:
            SEProjectToolRefusedError: If the site or the project is not set.
        """
        self.logger.debug("Reading the Jira site and project for %s.", operation)
        site = self.project.site if self.project else None
        key = self.project.project if self.project else None
        if not site or not key:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                "The Jira site or project is not set.",
                self.SETTINGS_ACTION,
            )
        return site.rstrip("/"), key

    def _connect(self, operation: str) -> Tuple[JiraClient, JiraReader]:
        """Return the client and the issue reader, building them at the first call.

        Args:
            operation (str): The operation that needs them.

        Returns:
            Tuple[JiraClient, JiraReader]: The client and the issue reader.

        Raises:
            SEProjectToolRefusedError: If the site or the project is not set.
            SEProjectToolUnauthorizedError: If the credential is missing or is not ``<email>:<api-token>``.
        """
        site, _ = self._settings(operation)
        if self.client is not None and self.reader is not None:
            return self.client, self.reader
        try:
            secret = self.credentials.read_token(CredentialName.JIRA).secret()
        except SECredentialError as error:
            self.logger.debug("The Jira credential cannot be read: %s.", type(error).__name__)
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                "No Jira credential is available.",
                self.CREDENTIAL_ACTION,
            ) from error
        email, separator, token = secret.partition(":")
        if not separator or not email.strip() or not token.strip():
            raise self._unsupported(
                SEProjectToolUnauthorizedError,
                operation,
                "The Jira credential is not <email>:<api-token>.",
                self.CREDENTIAL_ACTION,
            )
        self.logger.debug("Built the Jira client for %s.", CredentialToken.variable_of(CredentialName.JIRA))
        self.client = JiraClient(site, email.strip(), token.strip(), adapter_id=self.ID)
        self.reader = JiraReader(site)
        return self.client, self.reader

    def _reader(self, operation: str) -> JiraReader:
        """Return the issue reader.

        Args:
            operation (str): The operation that needs it.

        Returns:
            JiraReader: The reader.
        """
        self.logger.debug("Reading the issue reader for %s.", operation)
        _, reader = self._connect(operation)
        return reader

    def _key(self, operation: str) -> str:
        """Return the project key.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The project key.
        """
        return self._settings(operation)[1]

    def _mapping(self, operation: str) -> ColumnMapping:
        """Return the column mapping.

        Args:
            operation (str): The operation that needs it.

        Returns:
            ColumnMapping: The mapping.

        Raises:
            SEProjectToolColumnError: If the adapter has no mapping.
        """
        self.logger.debug("Reading the column mapping for %s.", operation)
        if self.mapping is None:
            raise self._unsupported(
                SEProjectToolColumnError,
                operation,
                "The adapter has no column mapping.",
                "Set the columns of the ticket states in harness.yaml.",
            )
        return self.mapping

    def _unsupported(
        self, error_class: Type[SEProjectToolError], operation: str, cause: str, action: str
    ) -> SEProjectToolError:
        """Build the error of a failed operation, for ``raise self._unsupported(...)``.

        Args:
            error_class (Type[SEProjectToolError]): The class of the error.
            operation (str): The operation that failed.
            cause (str): Why it failed.
            action (str): What the person can do.

        Returns:
            SEProjectToolError: The error, logged at ``ERROR`` by the base.
        """
        return self._error(error_class, operation, cause, action)

    def _dict(self, operation: str, value: JsonValue) -> Dict[str, JsonValue]:
        """Read a JSON object.

        Args:
            operation (str): The operation that reads it.
            value (JsonValue): The value.

        Returns:
            Dict[str, JsonValue]: The object.

        Raises:
            SEProjectToolRefusedError: If the value is not an object.
        """
        self.logger.debug("Reading a JSON object for %s.", operation)
        if not isinstance(value, dict):
            raise self._unsupported(
                SEProjectToolRefusedError, operation, "Jira answered with an unexpected document.", self.REFUSED_ACTION
            )
        return value

    def _list(self, operation: str, value: JsonValue) -> List[JsonValue]:
        """Read a JSON list.

        Args:
            operation (str): The operation that reads it.
            value (JsonValue): The value.

        Returns:
            List[JsonValue]: The list.

        Raises:
            SEProjectToolRefusedError: If the value is not a list.
        """
        self.logger.debug("Reading a JSON list for %s.", operation)
        if not isinstance(value, list):
            raise self._unsupported(
                SEProjectToolRefusedError, operation, "Jira answered with an unexpected document.", self.REFUSED_ACTION
            )
        return value

    def _text(self, operation: str, value: JsonValue, name: str) -> str:
        """Read a string member of a JSON object.

        Args:
            operation (str): The operation that reads it.
            value (JsonValue): The object.
            name (str): The member.

        Returns:
            str: The string.

        Raises:
            SEProjectToolRefusedError: If the member is not a string.
        """
        self.logger.debug("Reading the member %s for %s.", name, operation)
        member = self._dict(operation, value).get(name)
        if not isinstance(member, str):
            raise self._unsupported(
                SEProjectToolRefusedError, operation, f"Jira answered with no {name}.", self.REFUSED_ACTION
            )
        return member

    def _status_of(self, operation: str, issue: JsonValue) -> str:
        """Read the status name of an issue.

        Args:
            operation (str): The operation that reads it.
            issue (JsonValue): The issue.

        Returns:
            str: The status name.
        """
        self.logger.debug("Reading the status of an issue for %s.", operation)
        fields = self._dict(operation, self._dict(operation, issue).get("fields"))
        return self._text(operation, fields.get("status"), "name")

    def _item(self, operation: str, issue: JsonValue) -> BoardItem:
        """Read an issue into a board item.

        Args:
            operation (str): The operation that reads it.
            issue (JsonValue): The issue.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: If the summary holds no roadmap ID.
        """
        self.logger.debug("Reading an issue into an item for %s.", operation)
        item = self._reader(operation).to_item(issue, self.mapping)
        if item is None:
            raise self._unsupported(
                SEProjectToolRefusedError, operation, "The issue has no roadmap ID in its summary.", self.REFUSED_ACTION
            )
        return item

    def _document(self, body: str) -> Dict[str, JsonValue]:
        """Build an Atlassian document from a text.

        Args:
            body (str): The text, its paragraphs split on blank lines.

        Returns:
            Dict[str, JsonValue]: The document, with one paragraph per non-blank paragraph.
        """
        content: List[JsonValue] = []
        for paragraph in re.split(r"\n\s*\n", body):
            text = paragraph.strip()
            if text:
                content.append({"type": "paragraph", "content": [{"type": "text", "text": text}]})
        self.logger.debug("Built a document of %d paragraphs.", len(content))
        return {"type": "doc", "version": 1, "content": content}

    def _create_body(
        self,
        project_key: str,
        issue_type_id: str,
        summary: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Dict[str, JsonValue]:
        """Build the body that creates an issue.

        Args:
            project_key (str): The project key.
            issue_type_id (str): The issue type id.
            summary (str): The summary.
            body (str): The description text.
            labels (List[str]): The labels.
            milestone (Optional[str]): The fix version name, or ``None``.

        Returns:
            Dict[str, JsonValue]: The body, with ``fixVersions`` only when a milestone is given.
        """
        fields: Dict[str, JsonValue] = {
            "project": {"key": project_key},
            "issuetype": {"id": issue_type_id},
            "summary": summary,
            "description": self._document(body),
            "labels": list(labels),
        }
        if milestone is not None:
            fields["fixVersions"] = [{"name": milestone}]
        self.logger.debug("Built the body of an issue of project %s.", project_key)
        return {"fields": fields}

    def _quote(self, value: str) -> str:
        """Quote a value for a JQL string.

        Args:
            value (str): The value.

        Returns:
            str: The value, with its backslashes and double quotes escaped.
        """
        return value.replace("\\", "\\\\").replace('"', '\\"')

    async def _call(
        self,
        operation: str,
        method: str,
        path: str,
        query: Optional[Dict[str, str]] = None,
        body: Optional[JsonValue] = None,
    ) -> JsonValue:
        """Make one Jira call.

        Args:
            operation (str): The operation that calls.
            method (str): The HTTP method.
            path (str): The path below the REST API.
            query (Optional[Dict[str, str]]): The query parameters, if any.
            body (Optional[JsonValue]): The JSON body, if any.

        Returns:
            JsonValue: The decoded answer.
        """
        self.logger.debug("Calling Jira for %s.", operation)
        client, _ = self._connect(operation)
        return await client.request(operation, method, path, query, body, self.PERMISSIONS.get(operation, ()))

    async def _issue(self, operation: str, tool_id: str) -> JsonValue:
        """Read one issue.

        Args:
            operation (str): The operation that reads it.
            tool_id (str): The issue key.

        Returns:
            JsonValue: The issue.
        """
        return await self._call(operation, "GET", f"/issue/{tool_id}", {"fields": self.FIELDS})

    async def _search(self, operation: str, jql: str) -> List[JsonValue]:
        """Search issues, page by page.

        Args:
            operation (str): The operation that searches.
            jql (str): The query.

        Returns:
            List[JsonValue]: Every issue found.
        """
        found: List[JsonValue] = []
        token: Optional[str] = None
        while True:
            query = {"jql": jql, "fields": self.FIELDS, "maxResults": str(self.PAGE_SIZE_ITEMS)}
            if token is not None:
                query["nextPageToken"] = token
            page = self._dict(operation, await self._call(operation, "GET", "/search/jql", query))
            found.extend(self._list(operation, page.get("issues", [])))
            following = page.get("nextPageToken")
            if page.get("isLast") is True or not isinstance(following, str):
                break
            token = following
        self.logger.debug("Found %d issues for %s.", len(found), operation)
        return found

    async def _versions(self, operation: str) -> List[Dict[str, JsonValue]]:
        """List the versions of the project.

        Args:
            operation (str): The operation that lists them.

        Returns:
            List[Dict[str, JsonValue]]: The versions.
        """
        self.logger.debug("Listing the versions for %s.", operation)
        key = self._key(operation)
        entries = self._list(operation, await self._call(operation, "GET", f"/project/{key}/versions"))
        return [entry for entry in entries if isinstance(entry, dict)]

    async def _relate(self, operation: str, link_type: str, blocked: str, blocker: str) -> None:
        """Post an issue link.

        Args:
            operation (str): The operation that links.
            link_type (str): The name of the link type.
            blocked (str): The key of the issue the link starts from.
            blocker (str): The key of the issue the link points to.
        """
        body: JsonValue = {
            "type": {"name": link_type},
            "inwardIssue": {"key": blocker},
            "outwardIssue": {"key": blocked},
        }
        await self._call(operation, "POST", "/issueLink", None, body)
        self.logger.info("Linked %s to %s with %s.", blocked, blocker, link_type)

    async def _walk_to(self, operation: str, tool_id: str, state: TicketState) -> BoardItem:
        """Walk an issue through the workflow to the column of a state.

        Args:
            operation (str): The operation that moves.
            tool_id (str): The issue key.
            state (TicketState): The state to reach.

        Returns:
            BoardItem: The item once moved.

        Raises:
            SEProjectToolColumnError: If the adapter has no mapping or the status does not exist.
            SEProjectToolTransitionError: If the workflow offers no way to the status.
        """
        mapping = self._mapping(operation)
        target = mapping.column_for(state)
        if target.casefold() not in {name.casefold() for name in await self.columns()}:
            raise self._unsupported(
                SEProjectToolColumnError,
                operation,
                f"The state {state.value} maps to the status {target}, which the project does not have.",
                "Add the status to the workflow or change the column mapping.",
            )
        current = self._status_of(operation, await self._issue(operation, tool_id))
        reader = self._reader(operation)
        visited = [current]
        for step in range(len(ColumnMapping.STATES)):
            if current.casefold() == target.casefold():
                break
            available = reader.transitions(await self._call(operation, "GET", f"/issue/{tool_id}/transitions"))
            waypoints = reader.waypoints(mapping, reader.state_of(mapping, current), state)
            chosen = reader.next_transition(available, target, waypoints, visited)
            if chosen is None:
                allowed = ", ".join(entry[2] for entry in available) or "none"
                raise self._unsupported(
                    SEProjectToolTransitionError,
                    operation,
                    f"No transition leads from {current} to {target}, and the workflow allows {allowed}.",
                    "Move the issue by hand in Jira or change the workflow.",
                )
            body: JsonValue = {"transition": {"id": chosen[0]}}
            await self._call(operation, "POST", f"/issue/{tool_id}/transitions", None, body)
            self.logger.info("Moved %s from %s to %s (step %d).", tool_id, current, chosen[2], step + 1)
            current = chosen[2]
            visited.append(current)
        if current.casefold() != target.casefold():
            raise self._unsupported(
                SEProjectToolTransitionError,
                operation,
                f"The issue is still in {current} after {len(ColumnMapping.STATES)} transitions towards {target}.",
                "Move the issue by hand in Jira or change the workflow.",
            )
        return await self.read_item(tool_id)

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Give the address of the project, without a call.

        Returns:
            Optional[str]: The address, ``None`` when the site or the project is not set.
        """
        site = self.project.site if self.project else None
        key = self.project.project if self.project else None
        if not site or not key:
            self.logger.debug("The site or the project is not set: there is no board address.")
            return None
        return f"{site.rstrip('/')}/browse/{key}"

    async def check_access(self) -> AccessCheck:
        """Check what the account in use may do.

        Returns:
            AccessCheck: The account, the permissions granted and the permissions needed.
        """
        operation = "check_access"
        key = self._key(operation)
        reader = self._reader(operation)
        myself = await self._call(operation, "GET", "/myself")
        query = {"projectKey": key, "permissions": ",".join(self.NEEDED)}
        answer = self._dict(operation, await self._call(operation, "GET", "/mypermissions", query))
        permissions = self._dict(operation, answer.get("permissions"))
        granted = sorted(
            name
            for name, entry in permissions.items()
            if isinstance(entry, dict) and entry.get("havePermission") is True
        )
        self.logger.info("Checked the access of the Jira account: %d permissions granted.", len(granted))
        return AccessCheck(account=reader.account(myself), granted=granted, needed=list(self.NEEDED))

    async def ensure_project(self) -> ProjectBoard:
        """Read the project, which is never created.

        Returns:
            ProjectBoard: The project.

        Raises:
            SEProjectToolRefusedError: If the project does not exist.
        """
        operation = "ensure_project"
        key = self._key(operation)
        project = await self._call(operation, "GET", f"/project/{key}")
        board = ProjectBoard(
            tool_id=self._text(operation, project, "id"),
            name=self._text(operation, project, "name"),
            url=self._reader(operation).url(key),
        )
        self.logger.info("Found the Jira project %s.", key)
        return board

    async def columns(self) -> List[str]:
        """List the statuses of the project.

        Returns:
            List[str]: The distinct status names, in first-seen order.
        """
        operation = "columns"
        key = self._key(operation)
        names: List[str] = []
        for issue_type in self._list(operation, await self._call(operation, "GET", f"/project/{key}/statuses")):
            statuses = self._dict(operation, issue_type).get("statuses", [])
            for status in self._list(operation, statuses):
                name = self._text(operation, status, "name")
                if name not in names:
                    names.append(name)
        self.logger.debug("Found %d statuses.", len(names))
        return names

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is not a status of the project.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing.
        """
        statuses = {name.casefold() for name in await self.columns()}
        missing: List[TicketState] = []
        for state in ColumnMapping.STATES:
            column = mapping.column_for(state)
            if column.casefold() not in statuses:
                self.logger.warning("The state %s maps to the status %s, which the project lacks.", state.value, column)
                missing.append(state)
        return missing

    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        """Create one issue, unless one already carries the roadmap ID.

        Args:
            kind (BoardItemKind): The kind of item.
            roadmap_id (str): The roadmap ID.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            milestone (Optional[str]): The fix version, if any.

        Returns:
            Union[BoardItem, Degradation]: The item, the existing one when there is one, or a degradation for a phase
                in a project with no issue type above an epic.

        Raises:
            SEProjectToolRefusedError: If the project has no issue type for the kind.
        """
        operation = "create_item"
        key = self._key(operation)
        reader = self._reader(operation)
        summary = reader.summary(roadmap_id, title)
        for existing in await self.list_items():
            if existing.roadmap_id == roadmap_id:
                self.logger.info("Found %s already as %s.", roadmap_id, existing.tool_id)
                return existing
        project = self._dict(operation, await self._call(operation, "GET", f"/project/{key}"))
        type_id = reader.issue_type(project.get("issueTypes"), kind)
        if type_id is None and kind == BoardItemKind.PHASE:
            await self.ensure_milestone(summary)
            return self._degrade(
                operation,
                f"The project {key} has no issue type above an epic",
                f"create the version {summary} and the label {roadmap_id}",
            )
        if type_id is None:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"The project {key} has no issue type for a {kind.value}.",
                self.REFUSED_ACTION,
            )
        if milestone is not None:
            await self.ensure_milestone(milestone)
        payload: JsonValue = self._create_body(key, type_id, summary, body, labels, milestone)
        created = await self._call(operation, "POST", "/issue", None, payload)
        new_key = self._text(operation, created, "key")
        self.logger.info("Created %s as %s.", roadmap_id, new_key)
        return await self.read_item(new_key)

    async def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> BoardItem:
        """Update one issue, keeping the labels a person added and never sending the assignee.

        Args:
            tool_id (str): The issue key.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.

        Returns:
            BoardItem: The item once updated.
        """
        operation = "update_item"
        reader = self._reader(operation)
        current = self._item(operation, await self._issue(operation, tool_id))
        merged: List[JsonValue] = [*labels, *(label for label in current.labels if label not in labels)]
        fields: JsonValue = {
            "summary": reader.summary(current.roadmap_id, title),
            "description": self._document(body),
            "labels": merged,
        }
        await self._call(operation, "PUT", f"/issue/{tool_id}", None, {"fields": fields})
        self.logger.info("Updated %s.", tool_id)
        return await self.read_item(tool_id)

    async def read_item(self, tool_id: str) -> BoardItem:
        """Read one issue.

        Args:
            tool_id (str): The issue key.

        Returns:
            BoardItem: The item.
        """
        return self._item("read_item", await self._issue("read_item", tool_id))

    async def list_items(self) -> List[BoardItem]:
        """List the issues of the project that carry a roadmap ID.

        Returns:
            List[BoardItem]: The items, by key.
        """
        operation = "list_items"
        key = self._key(operation)
        reader = self._reader(operation)
        issues = await self._search(operation, f'project = "{self._quote(key)}" ORDER BY key ASC')
        items = [item for item in (reader.to_item(issue, self.mapping) for issue in issues) if item is not None]
        self.logger.debug("Listed %d items of %d issues.", len(items), len(issues))
        return items

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> ItemLink:
        """Link two issues, with a relates link when Jira refuses the parent.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The key of the issue the link starts from.
            to_id (str): The key of the issue the link points to.

        Returns:
            ItemLink: The link, inexact for the relates link.
        """
        operation = "link"
        match kind:
            case LinkKind.PARENT:
                payload: JsonValue = {"fields": {"parent": {"key": to_id}}}
                try:
                    await self._call(operation, "PUT", f"/issue/{from_id}", None, payload)
                except SEProjectToolRefusedError:
                    self.logger.warning("Jira refused the parent of %s: linking it as related instead.", from_id)
                    await self._relate(operation, "Relates", from_id, to_id)
                    return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link="relates to", exact=False)
                self.logger.info("Set the parent of %s to %s.", from_id, to_id)
                return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link="parent", exact=True)
            case LinkKind.BLOCKED_BY:
                await self._relate(operation, self._reader(operation).BLOCKS_LINK, from_id, to_id)
                return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link="is blocked by", exact=True)

    async def move_item(self, tool_id: str, state: TicketState) -> BoardItem:
        """Move one issue to the status of a state, through the workflow.

        Args:
            tool_id (str): The issue key.
            state (TicketState): The state to move to.

        Returns:
            BoardItem: The item once moved.
        """
        return await self._walk_to("move_item", tool_id, state)

    async def close_item(self, tool_id: str) -> BoardItem:
        """Move one issue to the status of the done state.

        Args:
            tool_id (str): The issue key.

        Returns:
            BoardItem: The item once closed.
        """
        return await self._walk_to("close_item", tool_id, TicketState.DONE)

    async def ensure_milestone(self, name: str) -> None:
        """Create a version unless it exists.

        Args:
            name (str): The name of the version.
        """
        operation = "ensure_milestone"
        key = self._key(operation)
        if any(version.get("name") == name for version in await self._versions(operation)):
            self.logger.debug("The version %s exists.", name)
            return
        project = await self._call(operation, "GET", f"/project/{key}")
        body: JsonValue = {"name": name, "projectId": int(self._text(operation, project, "id"))}
        await self._call(operation, "POST", "/version", None, body)
        self.logger.info("Created the version %s.", name)

    async def close_milestone(self, name: str) -> None:
        """Release a version.

        Args:
            name (str): The name of the version.

        Raises:
            SEProjectToolRefusedError: If the project has no such version.
        """
        operation = "close_milestone"
        for version in await self._versions(operation):
            if version.get("name") == name:
                identifier = self._text(operation, version, "id")
                await self._call(operation, "PUT", f"/version/{identifier}", None, {"released": True})
                self.logger.info("Released the version %s.", name)
                return
        raise self._unsupported(
            SEProjectToolRefusedError, operation, f"The project has no version {name}.", self.REFUSED_ACTION
        )

    async def ensure_labels(self, labels: List[str]) -> None:
        """Do nothing, as Jira creates a label with its first issue.

        Args:
            labels (List[str]): The labels.
        """
        self.logger.debug("Jira creates its %d labels with their first issue.", len(labels))

    async def assign(self, tool_id: str, account: ToolAccount) -> BoardItem:
        """Assign one issue to an account.

        Args:
            tool_id (str): The issue key.
            account (ToolAccount): The account.

        Returns:
            BoardItem: The item, the same one when the account holds it already.

        Raises:
            SEProjectToolClaimedError: If another account holds the issue.
        """
        operation = "assign"
        issue = await self._issue(operation, tool_id)
        item = self._item(operation, issue)
        assignee = JiraAssignee()
        holder = assignee.holder(self._dict(operation, issue))
        if assignee.check(operation, tool_id, holder, account):
            self.logger.debug("%s is held by the account already.", tool_id)
            return item
        await self._call(operation, "PUT", f"/issue/{tool_id}/assignee", None, {"accountId": account.id})
        self.logger.info("Assigned %s to %s.", tool_id, account.id)
        return await self.read_item(tool_id)

    async def unassign(self, tool_id: str) -> None:
        """Remove the assignee of one issue.

        Args:
            tool_id (str): The issue key.
        """
        await self._call("unassign", "PUT", f"/issue/{tool_id}/assignee", None, {"accountId": None})
        self.logger.info("Unassigned %s.", tool_id)

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the Jira account of a handle.

        Args:
            handle (str): The handle.

        Returns:
            Optional[ToolAccount]: The first account of a person, ``None`` when there is none.
        """
        operation = "find_account"
        reader = self._reader(operation)
        users = self._list(operation, await self._call(operation, "GET", "/user/search", {"query": handle}))
        for user in users:
            if isinstance(user, dict) and user.get("accountType") == self.ACCOUNT_TYPE:
                found = reader.account(user)
                if found is not None:
                    self.logger.info("Found a Jira account for the handle.")
                    return ToolAccount(id=found.id, display_name=found.display_name, handle=handle)
        self.logger.debug("No Jira account matches the handle.")
        return None

    async def remove_label(self, tool_id: str, label: str) -> None:
        """Remove one label from one issue.

        Args:
            tool_id (str): The issue key.
            label (str): The label.
        """
        body: JsonValue = {"update": {"labels": [{"remove": label}]}}
        await self._call("remove_label", "PUT", f"/issue/{tool_id}", None, body)
        self.logger.info("Removed the label %s from %s.", label, tool_id)

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> FiledIssue:
        """File one issue, where one fingerprint gives one issue.

        Args:
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            FiledIssue: The issue, the existing one for a known fingerprint.

        Raises:
            SEProjectToolRefusedError: If the project has no issue type for a bug.
        """
        operation = "file_issue"
        key = self._key(operation)
        reader = self._reader(operation)
        label = self.FINGERPRINT_LABEL.format(fingerprint=fingerprint)
        jql = f'project = "{self._quote(key)}" AND labels = "{self._quote(label)}"'
        found = await self._search(operation, jql)
        if found:
            existing = self._text(operation, found[0], "key")
            self.logger.info("Found the fingerprint already as %s.", existing)
            return FiledIssue(tool_id=existing, url=reader.url(existing), fingerprint=fingerprint, kind=kind)
        project = self._dict(operation, await self._call(operation, "GET", f"/project/{key}"))
        type_id = reader.bug_type(project.get("issueTypes"))
        if type_id is None:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"The project {key} has no issue type for a bug.",
                self.REFUSED_ACTION,
            )
        payload: JsonValue = self._create_body(key, type_id, title, body, [*labels, label], None)
        created = self._text(operation, await self._call(operation, "POST", "/issue", None, payload), "key")
        self.logger.info("Filed the issue %s.", created)
        return FiledIssue(tool_id=created, url=reader.url(created), fingerprint=fingerprint, kind=kind)
