from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Dict, List, Set, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.linear.fake.graphql_selection import GraphqlSelection

Answer = Tuple[int, Dict[str, JsonValue]]


class LinearWorkspace:
    """The in-memory workspace of the recorded Linear API, and its GraphQL operations."""

    PAGE_SIZE = 50

    def __init__(self, recording: Path) -> None:
        loaded = json.loads(recording.read_text(encoding="utf-8"))
        self.organization: Dict[str, JsonValue] = loaded["organization"]
        self.viewer: Dict[str, JsonValue] = loaded["viewer"]
        self.team: Dict[str, JsonValue] = loaded["team"]
        self.states: List[Dict[str, JsonValue]] = loaded["states"]
        self.labels: List[Dict[str, JsonValue]] = loaded["labels"]
        self.users: List[Dict[str, JsonValue]] = loaded["users"]
        self.projects: List[Dict[str, JsonValue]] = loaded["projects"]
        self.issues: List[Dict[str, JsonValue]] = loaded["issues"]
        self.relations: List[Dict[str, JsonValue]] = []
        self.forbidden: Set[Tuple[str, str]] = set()
        self.projects_refused = False
        self.tree: Dict[str, JsonValue] = {}
        self.selection = GraphqlSelection()
        self.counters: Dict[str, int] = {"issue": len(self.issues), "label": 0, "project": 0, "relation": 0}

    def forbid(self, from_state: str, to_state: str) -> None:
        self.forbidden.add((from_state, to_state))

    def refuse_projects(self) -> None:
        self.projects_refused = True

    def answer(self, operation_name: str, variables: Dict[str, JsonValue], tree: Dict[str, JsonValue]) -> Answer:
        self.tree = tree
        operations: Dict[str, Callable[[Dict[str, JsonValue]], Answer]] = {
            "Viewer": self._viewer,
            "Team": self._team,
            "TeamLabels": self._team_labels,
            "Issues": self._issues,
            "Issue": self._issue,
            "IssueCreate": self._issue_create,
            "IssueUpdate": self._issue_update,
            "IssueRelationCreate": self._relation_create,
            "Users": self._users,
            "IssueLabelCreate": self._label_create,
            "Projects": self._projects,
            "ProjectCreate": self._project_create,
            "ProjectUpdate": self._project_update,
        }
        operation = operations.get(operation_name)
        if operation is None:
            return 400, self._errors("Unknown operation: " + operation_name + ".", "GRAPHQL_VALIDATION_FAILED")
        return operation(variables)

    def _errors(self, message: str, code: str) -> Dict[str, JsonValue]:
        return {"data": None, "errors": [{"message": message, "extensions": {"code": code}}]}

    def _text(self, record: Dict[str, JsonValue], key: str) -> str:
        value = record.get(key)
        return value if isinstance(value, str) else ""

    def _object(self, record: Dict[str, JsonValue], key: str) -> Dict[str, JsonValue]:
        value = record.get(key)
        return value if isinstance(value, dict) else {}

    def _ids(self, record: Dict[str, JsonValue], key: str) -> List[str]:
        value = record.get(key)
        return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []

    def _next_id(self, kind: str) -> Tuple[int, str]:
        self.counters[kind] += 1
        return self.counters[kind], f"{kind}-{self.counters[kind]}"

    def _find(self, records: List[Dict[str, JsonValue]], identifier: str) -> Dict[str, JsonValue]:
        return next((record for record in records if record["id"] == identifier), {})

    def _brief(self, record: Dict[str, JsonValue], keys: Tuple[str, ...]) -> Dict[str, JsonValue]:
        return {key: record[key] for key in keys}

    def _node(self, record: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        state = self._find(self.states, self._text(record, "stateId"))
        assignee = self._find(self.users, self._text(record, "assigneeId"))
        parent = self._find(self.issues, self._text(record, "parentId"))
        project = self._find(self.projects, self._text(record, "projectId"))
        labels = [
            self._brief(self._find(self.labels, label), ("id", "name")) for label in self._ids(record, "labelIds")
        ]
        blockers: List[JsonValue] = []
        for relation in self.relations:
            if relation["relatedIssueId"] == record["id"]:
                blocker = self._find(self.issues, self._text(relation, "issueId"))
                blockers.append({"type": "blocks", "issue": self._brief(blocker, ("id", "title"))})
        return {
            "id": record["id"],
            "identifier": record["identifier"],
            "title": record["title"],
            "description": record["description"],
            "url": "https://linear.app/stand-in/issue/" + self._text(record, "identifier"),
            "priority": record.get("priority", 0),
            "state": self._brief(state, ("id", "name", "type")),
            "assignee": self._brief(assignee, ("id", "name", "displayName", "email")) if assignee else None,
            "parent": self._brief(parent, ("id", "title")) if parent else None,
            "project": self._brief(project, ("id", "name", "state")) if project else None,
            "labels": {"nodes": list(labels)},
            "inverseRelations": {"nodes": blockers},
        }

    def _page(self, records: List[JsonValue], after: JsonValue, path: List[str]) -> Dict[str, JsonValue]:
        size = self.selection.first_at(self.tree, path) or self.PAGE_SIZE
        start = int(after) if isinstance(after, str) else 0
        more = start + size < len(records)
        cursor: JsonValue = str(start + size) if more else None
        return {"nodes": records[start : start + size], "pageInfo": {"hasNextPage": more, "endCursor": cursor}}

    def _success(self, name: str, field: str, value: JsonValue) -> Answer:
        return 200, {"data": {name: {"success": True, field: value}}}

    def _viewer(self, variables: Dict[str, JsonValue]) -> Answer:
        return 200, {"data": {"viewer": dict(self.viewer)}}

    def _team(self, variables: Dict[str, JsonValue]) -> Answer:
        nodes: List[JsonValue] = []
        if variables.get("key") == self.team["key"]:
            nodes.append(
                {
                    **self.team,
                    "states": {"nodes": list(self.states)},
                    "labels": self._page(
                        [self._brief(label, ("id", "name")) for label in self.labels], None, ["teams", "labels"]
                    ),
                }
            )
        return 200, {"data": {"organization": dict(self.organization), "teams": {"nodes": nodes}}}

    def _team_labels(self, variables: Dict[str, JsonValue]) -> Answer:
        if variables.get("id") != self.team["id"]:
            return 200, {"data": {"team": None}}
        labels: List[JsonValue] = [self._brief(label, ("id", "name")) for label in self.labels]
        page = self._page(labels, variables.get("after"), ["team", "labels"])
        return 200, {"data": {"team": {"labels": page}}}

    def _issues(self, variables: Dict[str, JsonValue]) -> Answer:
        nodes: List[JsonValue] = []
        after = variables.get("after")
        size = self.selection.first_at(self.tree, ["issues"]) or self.PAGE_SIZE
        start = int(after) if isinstance(after, str) else 0
        nodes = [self._node(record) for record in self.issues[start : start + size]]
        more = start + size < len(self.issues)
        cursor: JsonValue = str(start + size) if more else None
        return 200, {"data": {"issues": {"nodes": nodes, "pageInfo": {"hasNextPage": more, "endCursor": cursor}}}}

    def _issue(self, variables: Dict[str, JsonValue]) -> Answer:
        record = self._find(self.issues, str(variables.get("id")))
        if not record:
            return 200, self._errors("Entity not found: Issue", "INVALID_INPUT")
        return 200, {"data": {"issue": self._node(record)}}

    def _issue_create(self, variables: Dict[str, JsonValue]) -> Answer:
        fields = self._object(variables, "input")
        number, identifier = self._next_id("issue")
        backlog = next(state for state in self.states if state["type"] == "backlog")
        state_id = self._text(fields, "stateId") or self._text(backlog, "id")
        record: Dict[str, JsonValue] = {
            "id": identifier,
            "identifier": f"ENG-{number}",
            "title": self._text(fields, "title"),
            "description": self._text(fields, "description"),
            "stateId": state_id,
            "assigneeId": None,
            "parentId": None,
            "projectId": fields.get("projectId"),
            "labelIds": list(self._ids(fields, "labelIds")),
        }
        self.issues.append(record)
        return self._success("issueCreate", "issue", self._node(record))

    def _issue_update(self, variables: Dict[str, JsonValue]) -> Answer:
        record = self._find(self.issues, str(variables.get("id")))
        if not record:
            return 200, self._errors("Entity not found: Issue", "INVALID_INPUT")
        fields = self._object(variables, "input")
        if fields.get("parentId") == record["id"]:
            return 200, self._errors("An issue cannot be its own parent.", "INVALID_INPUT")
        if "stateId" in fields:
            before = self._text(self._find(self.states, self._text(record, "stateId")), "name")
            after = self._text(self._find(self.states, self._text(fields, "stateId")), "name")
            if (before, after) in self.forbidden:
                message = f"The workflow does not allow a move from {before} to {after}."
                return 200, self._errors(message, "INVALID_INPUT")
        for key in ("title", "description", "assigneeId", "parentId", "projectId", "labelIds", "stateId"):
            if key in fields:
                record[key] = fields[key]
        return self._success("issueUpdate", "issue", self._node(record))

    def _relation_create(self, variables: Dict[str, JsonValue]) -> Answer:
        fields = self._object(variables, "input")
        for relation in self.relations:
            if relation["issueId"] == fields.get("issueId") and relation["relatedIssueId"] == fields.get(
                "relatedIssueId"
            ):
                return self._success("issueRelationCreate", "issueRelation", {"id": relation["id"], "type": "blocks"})
        _, identifier = self._next_id("relation")
        self.relations.append(
            {"id": identifier, "issueId": fields.get("issueId"), "relatedIssueId": fields.get("relatedIssueId")}
        )
        return self._success("issueRelationCreate", "issueRelation", {"id": identifier, "type": "blocks"})

    def _users(self, variables: Dict[str, JsonValue]) -> Answer:
        users: List[JsonValue] = [dict(user) for user in self.users]
        return 200, {"data": {"users": self._page(users, variables.get("after"), ["users"])}}

    def _label_create(self, variables: Dict[str, JsonValue]) -> Answer:
        fields = self._object(variables, "input")
        _, identifier = self._next_id("label")
        label: Dict[str, JsonValue] = {"id": identifier, "name": self._text(fields, "name")}
        self.labels.append(label)
        return self._success("issueLabelCreate", "issueLabel", dict(label))

    def _refusal(self) -> Answer:
        return 200, self._errors("Projects are not enabled for this workspace.", "INVALID_INPUT")

    def _projects(self, variables: Dict[str, JsonValue]) -> Answer:
        if self.projects_refused:
            return self._refusal()
        projects: List[JsonValue] = [self._brief(project, ("id", "name", "state")) for project in self.projects]
        return 200, {"data": {"projects": self._page(projects, variables.get("after"), ["projects"])}}

    def _project_create(self, variables: Dict[str, JsonValue]) -> Answer:
        if self.projects_refused:
            return self._refusal()
        fields = self._object(variables, "input")
        _, identifier = self._next_id("project")
        project: Dict[str, JsonValue] = {"id": identifier, "name": self._text(fields, "name"), "state": "planned"}
        self.projects.append(project)
        return self._success("projectCreate", "project", dict(project))

    def _project_update(self, variables: Dict[str, JsonValue]) -> Answer:
        if self.projects_refused:
            return self._refusal()
        project = self._find(self.projects, str(variables.get("id")))
        if not project:
            return 200, self._errors("Entity not found: Project", "INVALID_INPUT")
        fields = self._object(variables, "input")
        if "state" in fields:
            project["state"] = fields["state"]
        return self._success("projectUpdate", "project", dict(project))
