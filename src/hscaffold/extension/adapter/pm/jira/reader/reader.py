from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class JiraReader:
    """Reads and builds the JSON of Jira issues and workflow transitions (Jira Cloud REST API v3).

    Attributes:
        ROADMAP_ID_PATTERN (ClassVar[str]): The roadmap ID at the start of a summary.
        PHASE_LEVEL_MIN (ClassVar[int]): The lowest hierarchy level of a phase type.
        EPIC_LEVEL (ClassVar[int]): The hierarchy level of an epic type.
        TICKET_LEVEL (ClassVar[int]): The hierarchy level of a ticket type.
        TASK_TYPE (ClassVar[str]): The name of the preferred ticket type.
        EPIC_TYPE (ClassVar[str]): The name of the preferred epic type.
        BUG_TYPE (ClassVar[str]): The name of the bug type.
        DONE_CATEGORY (ClassVar[str]): The status category key of a closed issue.
        BLOCKS_LINK (ClassVar[str]): The name of the link type that blocks.
        site (str): The Jira site URL, without a trailing slash.
        logger (Logger): The logger of the class.

    Notes:
        - It makes no network calls.
        - It never reads or keeps ``emailAddress``.
        - A transition is a tuple of its id, its name and the name of the status it leads to.
        - Choosing one transition at a time lets the adapter walk a workflow that has no direct one.
    """

    ROADMAP_ID_PATTERN: ClassVar[str] = r"^(?:P\d+|E\d+\.\d+|T\d+\.\d+)(?=[\s:]|$)"
    PHASE_LEVEL_MIN: ClassVar[int] = 2
    EPIC_LEVEL: ClassVar[int] = 1
    TICKET_LEVEL: ClassVar[int] = 0
    TASK_TYPE: ClassVar[str] = "Task"
    EPIC_TYPE: ClassVar[str] = "Epic"
    BUG_TYPE: ClassVar[str] = "Bug"
    DONE_CATEGORY: ClassVar[str] = "done"
    BLOCKS_LINK: ClassVar[str] = "Blocks"

    def __init__(self, site: str, logger: Optional[Logger] = None) -> None:
        """Store the site.

        Args:
            site (str): The Jira site URL.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.site = site.rstrip("/")
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _object(self, value: JsonValue, key: str) -> Optional[Dict[str, JsonValue]]:
        """Return the object held under a key of an object.

        Args:
            value (JsonValue): The parent value.
            key (str): The key.

        Returns:
            Optional[Dict[str, JsonValue]]: The object, or ``None`` when absent or not an object.
        """
        if not isinstance(value, dict):
            return None
        child = value.get(key)
        self.logger.debug("Read the key %s.", key)
        return child if isinstance(child, dict) else None

    def _text(self, value: JsonValue, key: str) -> Optional[str]:
        """Return the string held under a key of an object.

        Args:
            value (JsonValue): The parent value.
            key (str): The key.

        Returns:
            Optional[str]: The string, or ``None`` when absent or not a string.
        """
        if not isinstance(value, dict):
            return None
        child = value.get(key)
        self.logger.debug("Read the key %s.", key)
        return child if isinstance(child, str) else None

    def _list(self, value: JsonValue, key: str) -> List[JsonValue]:
        """Return the list held under a key of an object.

        Args:
            value (JsonValue): The parent value.
            key (str): The key.

        Returns:
            List[JsonValue]: The list, empty when absent or not a list.
        """
        if not isinstance(value, dict):
            return []
        child = value.get(key)
        self.logger.debug("Read the key %s.", key)
        return child if isinstance(child, list) else []

    def _types(self, issue_types: JsonValue) -> List[Dict[str, JsonValue]]:
        """Keep the well-formed issue types.

        Args:
            issue_types (JsonValue): The ``issueTypes`` list of a project.

        Returns:
            List[Dict[str, JsonValue]]: The entries holding an id, a name, an integer level and a subtask flag.
        """
        if not isinstance(issue_types, list):
            self.logger.debug("The issue types are not a list.")
            return []
        kept: List[Dict[str, JsonValue]] = []
        for entry in issue_types:
            if not isinstance(entry, dict):
                continue
            level = entry.get("hierarchyLevel")
            if (
                isinstance(entry.get("id"), str)
                and isinstance(entry.get("name"), str)
                and isinstance(level, int)
                and not isinstance(level, bool)
                and isinstance(entry.get("subtask"), bool)
            ):
                kept.append(entry)
        self.logger.debug("Kept %d well-formed issue types.", len(kept))
        return kept

    def _level_of(self, entry: Dict[str, JsonValue]) -> int:
        """Return the hierarchy level of a well-formed issue type.

        Args:
            entry (Dict[str, JsonValue]): The issue type.

        Returns:
            int: The level.
        """
        level = entry["hierarchyLevel"]
        self.logger.debug("Read the level of an issue type.")
        return level if isinstance(level, int) else 0

    def _kind_of(self, issue_type: Optional[Dict[str, JsonValue]]) -> BoardItemKind:
        """Return the kind of an issue from its issue type.

        Args:
            issue_type (Optional[Dict[str, JsonValue]]): The ``issuetype`` of the issue.

        Returns:
            BoardItemKind: The kind, ``TICKET`` when the level is unknown.
        """
        level = issue_type.get("hierarchyLevel") if issue_type else None
        self.logger.debug("Read the kind from the level %r.", level)
        if isinstance(level, int) and not isinstance(level, bool):
            if level >= self.PHASE_LEVEL_MIN:
                return BoardItemKind.PHASE
            if level == self.EPIC_LEVEL:
                return BoardItemKind.EPIC
        return BoardItemKind.TICKET

    def _blocked_by(self, fields: JsonValue) -> List[str]:
        """Return the roadmap IDs of the issues that block an issue.

        Args:
            fields (JsonValue): The ``fields`` of the issue.

        Returns:
            List[str]: The roadmap IDs, in link order.
        """
        blocked_by: List[str] = []
        for link in self._list(fields, "issuelinks"):
            if self._text(self._object(link, "type"), "name") != self.BLOCKS_LINK:
                continue
            summary = self._text(self._object(self._object(link, "inwardIssue"), "fields"), "summary")
            roadmap_id = self.roadmap_id(summary) if summary is not None else None
            if roadmap_id is not None:
                blocked_by.append(roadmap_id)
        self.logger.debug("Found %d blocking issues.", len(blocked_by))
        return blocked_by

    def _milestone(self, fields: JsonValue) -> Optional[str]:
        """Return the name of the first fix version.

        Args:
            fields (JsonValue): The ``fields`` of the issue.

        Returns:
            Optional[str]: The name, or ``None`` when there is none.
        """
        for version in self._list(fields, "fixVersions"):
            name = self._text(version, "name")
            if name is not None:
                return name
        self.logger.debug("The issue has no fix version.")
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def url(self, key: str) -> str:
        """Return the URL of an issue.

        Args:
            key (str): The issue key.

        Returns:
            str: The URL under ``/browse``.
        """
        return f"{self.site}/browse/{key}"

    def summary(self, roadmap_id: str, title: str) -> str:
        """Return the summary of an issue, carrying the roadmap ID once.

        Args:
            roadmap_id (str): The roadmap ID.
            title (str): The title.

        Returns:
            str: The stripped title when it starts with the ID, else the ID and the stripped title.
        """
        stripped = title.strip()
        self.logger.debug("Building the summary of %s.", roadmap_id)
        if stripped.startswith(roadmap_id):
            return stripped
        return f"{roadmap_id} {stripped}"

    def roadmap_id(self, summary: str) -> Optional[str]:
        """Read the roadmap ID at the start of a summary.

        Args:
            summary (str): The summary.

        Returns:
            Optional[str]: The roadmap ID, or ``None`` when the summary holds none.
        """
        match = re.match(self.ROADMAP_ID_PATTERN, summary.strip())
        self.logger.debug("Read the roadmap ID of a summary: %s.", match.group(0) if match else None)
        return match.group(0) if match else None

    def document(self, body: str) -> Dict[str, JsonValue]:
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

    def issue_type(self, issue_types: JsonValue, kind: BoardItemKind) -> Optional[str]:
        """Find the id of the issue type of a kind.

        Args:
            issue_types (JsonValue): The ``issueTypes`` list of a project.
            kind (BoardItemKind): The kind.

        Returns:
            Optional[str]: The id, or ``None`` when the project has no such type.
        """
        types = [entry for entry in self._types(issue_types) if entry["subtask"] is False]
        found: Optional[Dict[str, JsonValue]] = None
        match kind:
            case BoardItemKind.PHASE:
                phases = [entry for entry in types if self._level_of(entry) >= self.PHASE_LEVEL_MIN]
                found = min(phases, key=self._level_of) if phases else None
            case BoardItemKind.EPIC:
                epics = [entry for entry in types if self._level_of(entry) == self.EPIC_LEVEL]
                named = [entry for entry in epics if entry["name"] == self.EPIC_TYPE]
                found = (named or epics)[0] if epics else None
            case BoardItemKind.TICKET:
                tickets = [entry for entry in types if self._level_of(entry) == self.TICKET_LEVEL]
                named = [entry for entry in tickets if entry["name"] == self.TASK_TYPE]
                found = (named or tickets)[0] if tickets else None
        identifier = self._text(found, "id")
        self.logger.debug("The issue type of %s is %s.", kind.value, identifier)
        return identifier

    def bug_type(self, issue_types: JsonValue) -> Optional[str]:
        """Find the id of the bug issue type.

        Args:
            issue_types (JsonValue): The ``issueTypes`` list of a project.

        Returns:
            Optional[str]: The id of the bug type, else the ticket type, else ``None``.
        """
        for entry in self._types(issue_types):
            name = entry["name"]
            if entry["subtask"] is False and isinstance(name, str) and name.casefold() == self.BUG_TYPE.casefold():
                self.logger.debug("Found the bug type %s.", entry["id"])
                return self._text(entry, "id")
        self.logger.debug("No bug type: using the ticket type.")
        return self.issue_type(issue_types, BoardItemKind.TICKET)

    def create_body(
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
            "description": self.document(body),
            "labels": list(labels),
        }
        if milestone is not None:
            fields["fixVersions"] = [{"name": milestone}]
        self.logger.debug("Built the body of an issue of project %s.", project_key)
        return {"fields": fields}

    def account(self, user: JsonValue) -> Optional[ToolAccount]:
        """Read the account of a Jira user.

        Args:
            user (JsonValue): The user object.

        Returns:
            Optional[ToolAccount]: The account, or ``None`` without an id and a name.

        Notes:
            - **It never reads or keeps ``emailAddress``.**
        """
        account_id = self._text(user, "accountId")
        display_name = self._text(user, "displayName")
        if account_id is None or display_name is None:
            self.logger.debug("The user holds no account id and display name.")
            return None
        return ToolAccount(id=account_id, display_name=display_name)

    def state_of(self, mapping: ColumnMapping, status_name: str) -> Optional[TicketState]:
        """Return the state whose column is the status, without regard to case.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.
            status_name (str): The name of the Jira status.

        Returns:
            Optional[TicketState]: The first state whose column matches, or ``None`` when none does.
        """
        for state in mapping.STATES:
            if mapping.column_for(state).casefold() == status_name.casefold():
                self.logger.debug("The status %s is the state %s.", status_name, state.value)
                return state
        self.logger.debug("The status %s maps to no state.", status_name)
        return None

    def to_item(self, issue: JsonValue, mapping: Optional[ColumnMapping]) -> Optional[BoardItem]:
        """Read an issue into a board item.

        Args:
            issue (JsonValue): The answer of ``GET /rest/api/3/issue/<key>``.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.

        Returns:
            Optional[BoardItem]: The item, or ``None`` when the summary holds no roadmap ID.
        """
        fields = self._object(issue, "fields")
        key = self._text(issue, "key")
        summary = self._text(fields, "summary")
        roadmap_id = self.roadmap_id(summary) if summary is not None else None
        if fields is None or key is None or summary is None or roadmap_id is None:
            self.logger.debug("The issue holds no roadmap ID.")
            return None
        parent_summary = self._text(self._object(self._object(fields, "parent"), "fields"), "summary")
        parent = self.roadmap_id(parent_summary) if parent_summary is not None else None
        status = self._object(fields, "status")
        status_name = self._text(status, "name")
        column = self.state_of(mapping, status_name) if mapping is not None and status_name is not None else None
        closed = self._text(self._object(status, "statusCategory"), "key") == self.DONE_CATEGORY
        labels = [label for label in self._list(fields, "labels") if isinstance(label, str)]
        self.logger.debug("Read the issue %s as %s.", key, roadmap_id)
        return BoardItem(
            roadmap_id=roadmap_id,
            kind=self._kind_of(self._object(fields, "issuetype")),
            title=summary,
            tool_id=key,
            url=self.url(key),
            parent=parent,
            blocked_by=self._blocked_by(fields),
            column=column,
            closed=closed,
            assignee=self.account(fields.get("assignee")),
            milestone=self._milestone(fields),
            labels=labels,
        )

    def transitions(self, answer: JsonValue) -> List[Tuple[str, str, str]]:
        """Read the transitions Jira offers.

        Args:
            answer (JsonValue): The answer of ``GET /rest/api/3/issue/<key>/transitions``.

        Returns:
            List[Tuple[str, str, str]]: The id, name and target status of each well-formed entry, in order.
        """
        offered: List[Tuple[str, str, str]] = []
        entries = answer.get("transitions") if isinstance(answer, dict) else None
        if not isinstance(entries, list):
            self.logger.debug("The answer holds no list of transitions.")
            return offered
        for entry in entries:
            if not isinstance(entry, dict):
                self.logger.debug("Skipped a transition that is not an object.")
                continue
            identifier = entry.get("id")
            name = entry.get("name")
            target = entry.get("to")
            status = target.get("name") if isinstance(target, dict) else None
            if isinstance(identifier, str) and isinstance(name, str) and isinstance(status, str):
                offered.append((identifier, name, status))
            else:
                self.logger.debug("Skipped a malformed transition.")
        self.logger.debug("Read %d transitions.", len(offered))
        return offered

    def waypoints(self, mapping: ColumnMapping, current: Optional[TicketState], target: TicketState) -> List[str]:
        """List the columns strictly between the current state and the target, nearest to the target first.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.
            current (Optional[TicketState]): The current state, or ``None`` when it is unknown.
            target (TicketState): The state to reach.

        Returns:
            List[str]: The columns, without the target's column and without duplicates.
        """
        states = mapping.STATES
        goal = states.index(target)
        if current is None:
            indexes = range(goal - 1, -1, -1)
        elif states.index(current) < goal:
            indexes = range(goal - 1, states.index(current), -1)
        else:
            indexes = range(goal + 1, states.index(current))
        target_column = mapping.column_for(target).casefold()
        columns: List[str] = []
        for index in indexes:
            column = mapping.column_for(states[index])
            if column.casefold() != target_column and column not in columns:
                columns.append(column)
        self.logger.debug("Waypoints to %s: %s.", target.value, columns)
        return columns

    def next_transition(
        self,
        available: List[Tuple[str, str, str]],
        target: str,
        waypoints: List[str],
        visited: List[str],
    ) -> Optional[Tuple[str, str, str]]:
        """Choose the next transition of a move.

        Args:
            available (List[Tuple[str, str, str]]): The transitions Jira offers.
            target (str): The status to reach.
            waypoints (List[str]): The intermediate statuses, nearest to the target first.
            visited (List[str]): The statuses already walked through.

        Returns:
            Optional[Tuple[str, str, str]]: The chosen transition, or ``None`` when none fits.
        """
        wanted = target.casefold()
        for transition in available:
            if transition[2].casefold() == wanted:
                self.logger.debug("Chose the direct transition %s.", transition[0])
                return transition
        seen = {status.casefold() for status in visited}
        for waypoint in waypoints:
            key = waypoint.casefold()
            if key in seen:
                continue
            for transition in available:
                if transition[2].casefold() == key:
                    self.logger.debug("Chose transition %s through %s.", transition[0], waypoint)
                    return transition
        self.logger.debug("No transition leads towards %s.", target)
        return None
