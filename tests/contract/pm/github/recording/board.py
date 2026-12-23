from __future__ import annotations

# Standard library imports
import copy
import json
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qsl

# Third-party imports
from pydantic import JsonValue


class RepositoryBoard:
    """The in-memory state of one repository, its issues, labels, milestones, users and projects."""

    PAGE_SIZE = 100
    PROJECT_PAGE_SIZE = 20
    ANSWERS = Path(__file__).resolve().parent / "answers.json"

    def __init__(self, owner: str, repository: str, columns: Sequence[str], sub_issues: bool) -> None:
        self.owner = owner
        self.repository = repository
        self.columns = list(columns)
        self.sub_issues = sub_issues
        self.base_url = ""
        loaded = json.loads(self.ANSWERS.read_text(encoding="utf-8"))
        self._answers: Dict[str, JsonValue] = loaded
        self._users: Dict[str, Dict[str, str]] = {row["id"]: row for row in loaded["known-users"]}
        self._order: List[str] = []
        self._number: Dict[str, int] = {}
        self._title: Dict[str, str] = {}
        self._body: Dict[str, str] = {}
        self._closed: Dict[str, bool] = {}
        self._issue_labels: Dict[str, List[str]] = {}
        self._issue_milestone: Dict[str, Optional[str]] = {}
        self._assignees: Dict[str, List[str]] = {}
        self._parent: Dict[str, Optional[str]] = {}
        self._comments: Dict[str, List[Optional[str]]] = {}
        self._labels: Dict[str, str] = {}
        self._milestone_titles: Dict[int, str] = {}
        self._milestone_states: Dict[int, str] = {}
        self._project_titles: Dict[str, str] = {}
        self._items: Dict[str, List[str]] = {}
        self._statuses: Dict[str, Dict[str, str]] = {}
        self._operations: Dict[str, Callable[[Dict[str, JsonValue]], Tuple[int, JsonValue]]] = {
            "Viewer": self._viewer,
            "User": self._user_lookup,
            "Repository": self._repository,
            "Projects": self._projects_query,
            "CreateProject": self._create_project,
            "ProjectItems": self._project_items,
            "RepositoryIssues": self._repository_issues,
            "Issue": self._issue_node,
            "CreateIssue": self._create_issue,
            "UpdateIssue": self._update_issue,
            "CloseIssue": self._close_issue,
            "AddProjectItem": self._add_project_item,
            "SetStatus": self._set_status,
            "CreateLabel": self._create_label,
            "RemoveLabels": self._remove_labels,
            "AddAssignees": self._add_assignees,
            "RemoveAssignees": self._remove_assignees,
            "AddSubIssue": self._add_sub_issue,
        }

    @property
    def site(self) -> str:
        return f"{self.base_url}/{self.owner}/{self.repository}"

    def _template(self, name: str) -> Dict[str, JsonValue]:
        found = self._answers[name]
        assert isinstance(found, dict)
        return copy.deepcopy(found)

    def _data(self, payload: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        return 200, {"data": payload}

    def _error(self, name: str, text: str, data: Optional[Dict[str, JsonValue]] = None) -> Tuple[int, JsonValue]:
        error = self._template(name)
        error["message"] = str(error["message"]).replace("{id}", text)
        return 200, {"data": data, "errors": [error]}

    def _text(self, variables: Dict[str, JsonValue], key: str) -> str:
        value = variables.get(key)
        return value if isinstance(value, str) else ""

    def _texts(self, variables: Dict[str, JsonValue], key: str) -> List[str]:
        value = variables.get(key)
        return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []

    def _user(self, user_id: str) -> Dict[str, JsonValue]:
        row = self._users[user_id]
        user = self._template("user")
        user.update({"id": row["id"], "login": row["login"], "name": row["name"]})
        return user

    def _label_id(self, name: str) -> str:
        return next((label_id for label_id, known in self._labels.items() if known.lower() == name.lower()), "")

    def _milestone_number(self, title: Optional[str]) -> Optional[int]:
        return next((number for number, known in self._milestone_titles.items() if known == title), None)

    def _issue(self, issue_id: str) -> Dict[str, JsonValue]:
        issue = self._template("issue")
        number = self._number[issue_id]
        milestone = self._issue_milestone[issue_id]
        parent = self._parent[issue_id]
        assignees: List[JsonValue] = [self._user(user_id) for user_id in self._assignees[issue_id]]
        labels: List[JsonValue] = [{"id": self._label_id(name), "name": name} for name in self._issue_labels[issue_id]]
        issue.update(
            {
                "id": issue_id,
                "number": number,
                "title": self._title[issue_id],
                "url": f"{self.site}/issues/{number}",
                "body": self._body[issue_id],
                "closed": self._closed[issue_id],
                "assignees": {"nodes": assignees},
                "labels": {"nodes": labels},
                "milestone": (
                    None
                    if milestone is None
                    else {
                        "id": f"milestone-{self._milestone_number(milestone)}",
                        "title": milestone,
                        "number": self._milestone_number(milestone),
                    }
                ),
                "parent": None if parent is None else {"id": parent, "title": self._title[parent]},
            }
        )
        return issue

    def _item_id(self, project_id: str, issue_id: str) -> str:
        return f"item-{project_id}-{issue_id}"

    def _item_of(self, item_id: str) -> Optional[Tuple[str, str]]:
        for project_id, issue_ids in self._items.items():
            for issue_id in issue_ids:
                if self._item_id(project_id, issue_id) == item_id:
                    return project_id, issue_id
        return None

    def _status_value(self, project_id: str, issue_id: str) -> JsonValue:
        name = self._statuses[project_id].get(issue_id)
        return None if name is None else {"name": name}

    def _project(self, project_id: str) -> Dict[str, JsonValue]:
        project = self._template("project")
        options: List[JsonValue] = [{"id": f"option-{index}", "name": name} for index, name in enumerate(self.columns)]
        number = project_id.rsplit("-", 1)[-1]
        project.update(
            {
                "id": project_id,
                "title": self._project_titles[project_id],
                "url": f"{self.base_url}/orgs/{self.owner}/projects/{number}",
                "field": {"id": "status-field", "options": options},
            }
        )
        return project

    def _page(self, ids: List[str], after: str, size: int = 100) -> Tuple[List[str], JsonValue]:
        start = int(after) if after.isdigit() else 0
        end = min(start + size, len(ids))
        info: JsonValue = {"hasNextPage": end < len(ids), "endCursor": str(end)}
        return ids[start:end], info

    def _create_issue_row(self, title: str, body: str, labels: Sequence[str], milestone: Optional[str]) -> str:
        number = len(self._order) + 1
        issue_id = f"issue-{number}"
        self._order.append(issue_id)
        self._number[issue_id] = number
        self._title[issue_id] = title
        self._body[issue_id] = body
        self._closed[issue_id] = False
        self._issue_labels[issue_id] = list(labels)
        self._issue_milestone[issue_id] = milestone
        self._assignees[issue_id] = []
        self._parent[issue_id] = None
        self._comments[issue_id] = []
        for name in labels:
            self._ensure_label(name)
        return issue_id

    def _ensure_label(self, name: str) -> str:
        known = self._label_id(name)
        if known:
            return known
        label_id = f"label-{len(self._labels) + 1}"
        self._labels[label_id] = name
        return label_id

    def _viewer(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        return self._data({"viewer": self._user("viewer-1")})

    def _user_lookup(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        login = self._text(variables, "login")
        for user_id, row in self._users.items():
            if row["login"] == login:
                return self._data({"user": self._user(user_id)})
        return self._error("user-not-found", login, {"user": None})

    def _repository(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        ids, info = self._page(list(self._labels), self._text(variables, "after"), self.PAGE_SIZE)
        labels: List[JsonValue] = [{"id": label_id, "name": self._labels[label_id]} for label_id in ids]
        repository: Dict[str, JsonValue] = {
            "id": "repository-1",
            "owner": {"id": "owner-1"},
            "labels": {"pageInfo": info, "nodes": labels},
        }
        return self._data({"repository": repository})

    def _projects_query(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        wanted = self._text(variables, "title").lower()
        matching = [project_id for project_id, title in self._project_titles.items() if wanted in title.lower()]
        page, info = self._page(matching, self._text(variables, "after"), self.PROJECT_PAGE_SIZE)
        nodes: List[JsonValue] = [self._project(project_id) for project_id in page]
        return self._data({"repositoryOwner": {"projectsV2": {"pageInfo": info, "nodes": nodes}}})

    def _create_project(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        project_id = f"project-{len(self._project_titles) + 1}"
        self._project_titles[project_id] = self._text(variables, "title")
        self._items[project_id] = []
        self._statuses[project_id] = {}
        return self._data({"createProjectV2": {"projectV2": self._project(project_id)}})

    def _project_items(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        project_id = self._text(variables, "projectId")
        if project_id not in self._items:
            return self._error("not-found", project_id, {"node": None})
        page, info = self._page(self._items[project_id], self._text(variables, "after"))
        nodes: List[JsonValue] = [
            {
                "id": self._item_id(project_id, issue_id),
                "fieldValueByName": self._status_value(project_id, issue_id),
                "content": self._issue(issue_id),
            }
            for issue_id in page
        ]
        return self._data({"node": {"items": {"pageInfo": info, "nodes": nodes}}})

    def _repository_issues(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        page, info = self._page(self._order, self._text(variables, "after"))
        nodes: List[JsonValue] = [self._issue(issue_id) for issue_id in page]
        return self._data({"repository": {"issues": {"pageInfo": info, "nodes": nodes}}})

    def _issue_node(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        issue_id = self._text(variables, "id")
        if issue_id not in self._number:
            return self._error("not-found", issue_id, {"node": None})
        issue = self._issue(issue_id)
        placed: List[JsonValue] = [
            {
                "id": self._item_id(project_id, issue_id),
                "project": {"id": project_id},
                "fieldValueByName": self._status_value(project_id, issue_id),
            }
            for project_id, issue_ids in self._items.items()
            if issue_id in issue_ids
        ]
        issue["projectItems"] = {"nodes": placed}
        return self._data({"node": issue})

    def _create_issue(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        names = [self._labels[label_id] for label_id in self._texts(variables, "labelIds") if label_id in self._labels]
        milestone_id = self._text(variables, "milestoneId")
        milestone = next(
            (title for number, title in self._milestone_titles.items() if f"milestone-{number}" == milestone_id), None
        )
        issue_id = self._create_issue_row(
            self._text(variables, "title"), self._text(variables, "body"), names, milestone
        )
        return self._data({"createIssue": {"issue": self._issue(issue_id)}})

    def _update_issue(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        issue_id = self._text(variables, "id")
        if issue_id not in self._number:
            return self._error("not-found", issue_id, {"updateIssue": None})
        self._title[issue_id] = self._text(variables, "title")
        self._body[issue_id] = self._text(variables, "body")
        if "labelIds" in variables:
            self._issue_labels[issue_id] = [
                self._labels[label_id] for label_id in self._texts(variables, "labelIds") if label_id in self._labels
            ]
        return self._data({"updateIssue": {"issue": self._issue(issue_id)}})

    def _close_issue(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        issue_id = self._text(variables, "id")
        if issue_id not in self._number:
            return self._error("not-found", issue_id, {"closeIssue": None})
        self._closed[issue_id] = True
        return self._data({"closeIssue": {"issue": self._issue(issue_id)}})

    def _add_project_item(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        project_id, issue_id = self._text(variables, "projectId"), self._text(variables, "contentId")
        if project_id not in self._items:
            return self._error("not-found", project_id, {"addProjectV2ItemById": None})
        if issue_id not in self._number:
            return self._error("not-found", issue_id, {"addProjectV2ItemById": None})
        if issue_id not in self._items[project_id]:
            self._items[project_id].append(issue_id)
        return self._data({"addProjectV2ItemById": {"item": {"id": self._item_id(project_id, issue_id)}}})

    def _set_status(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        item_id = self._text(variables, "itemId")
        placed = self._item_of(item_id)
        option = self._text(variables, "optionId")
        options = {f"option-{index}": name for index, name in enumerate(self.columns)}
        if placed is None:
            return self._error("not-found", item_id, {"updateProjectV2ItemFieldValue": None})
        if option not in options:
            return self._error("not-found", option, {"updateProjectV2ItemFieldValue": None})
        self._statuses[placed[0]][placed[1]] = options[option]
        return self._data({"updateProjectV2ItemFieldValue": {"projectV2Item": {"id": item_id}}})

    def _create_label(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        name = self._text(variables, "name")
        if self._label_id(name):
            return self._error("label-exists", name, {"createLabel": None})
        label_id = self._ensure_label(name)
        return self._data({"createLabel": {"label": {"id": label_id, "name": name}}})

    def _remove_labels(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        issue_id = self._text(variables, "labelableId")
        if issue_id not in self._number:
            return self._error("not-found", issue_id, {"removeLabelsFromLabelable": None})
        gone = {self._labels.get(label_id, "") for label_id in self._texts(variables, "labelIds")}
        self._issue_labels[issue_id] = [name for name in self._issue_labels[issue_id] if name not in gone]
        return self._data({"removeLabelsFromLabelable": {"clientMutationId": None}})

    def _add_assignees(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        issue_id = self._text(variables, "assignableId")
        if issue_id not in self._number:
            return self._error("not-found", issue_id, {"addAssigneesToAssignable": None})
        for user_id in self._texts(variables, "assigneeIds"):
            if user_id not in self._users:
                return self._error("not-found", user_id, {"addAssigneesToAssignable": None})
            if user_id not in self._assignees[issue_id]:
                self._assignees[issue_id].append(user_id)
        return self._data({"addAssigneesToAssignable": {"assignable": self._issue(issue_id)}})

    def _remove_assignees(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        issue_id = self._text(variables, "assignableId")
        if issue_id not in self._number:
            return self._error("not-found", issue_id, {"removeAssigneesFromAssignable": None})
        gone = self._texts(variables, "assigneeIds")
        self._assignees[issue_id] = [user_id for user_id in self._assignees[issue_id] if user_id not in gone]
        return self._data({"removeAssigneesFromAssignable": {"assignable": self._issue(issue_id)}})

    def _add_sub_issue(self, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        parent, child = self._text(variables, "issueId"), self._text(variables, "subIssueId")
        if not self.sub_issues:
            return self._error("sub-issues-off", parent, {"addSubIssue": None})
        for node in (parent, child):
            if node not in self._number:
                return self._error("not-found", node, {"addSubIssue": None})
        self._parent[child] = parent
        return self._data({"addSubIssue": {"issue": {"id": parent}, "subIssue": {"id": child}}})

    def _milestone(self, number: int) -> Dict[str, JsonValue]:
        milestone = self._template("milestone")
        milestone.update(
            {
                "url": f"{self.base_url}/api/v3/repos/{self.owner}/{self.repository}/milestones/{number}",
                "number": number,
                "title": self._milestone_titles[number],
                "state": self._milestone_states[number],
                "node_id": f"milestone-{number}",
            }
        )
        return milestone

    def _comment(self, position: int, body: Optional[str]) -> Dict[str, JsonValue]:
        return {"id": position + 1, "body": body}

    def _comment_rest(
        self, method: str, path: str, raw_query: str, body: Dict[str, JsonValue]
    ) -> Optional[Tuple[int, JsonValue]]:
        root = f"/repos/{self.owner}/{self.repository}/issues/"
        number, _, tail = path[len(root) :].partition("/") if path.startswith(root) else ("", "", "")
        issue_id = next((known for known, value in self._number.items() if str(value) == number), None)
        if tail != "comments" or issue_id is None:
            return None
        written = self._comments[issue_id]
        if method == "GET":
            query = dict(parse_qsl(raw_query))
            size = int(query.get("per_page", "30"))
            start = (int(query.get("page", "1")) - 1) * size
            listed: List[JsonValue] = [
                self._comment(position, text)
                for position, text in enumerate(written)
                if start <= position < start + size
            ]
            return 200, listed
        if method == "POST":
            written.append(str(body.get("body") or ""))
            return 201, self._comment(len(written) - 1, written[-1])
        return None

    def graphql(self, name: str, variables: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        operation = self._operations.get(name)
        if operation is None:
            return 400, self._template("unknown-operation")
        return operation(variables)

    def rest(self, method: str, path: str, raw_query: str, body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        commented = self._comment_rest(method, path, raw_query, body)
        if commented is not None:
            return commented
        root = f"/repos/{self.owner}/{self.repository}/milestones"
        if path == root and method == "GET":
            query = dict(parse_qsl(raw_query))
            state = query.get("state", "open")
            size = int(query.get("per_page", "30"))
            page = int(query.get("page", "1"))
            numbers = [
                number for number in self._milestone_titles if state == "all" or self._milestone_states[number] == state
            ]
            listed: List[JsonValue] = [self._milestone(number) for number in numbers[(page - 1) * size : page * size]]
            return 200, listed
        if path == root and method == "POST":
            title = str(body.get("title") or "")
            if self._milestone_number(title) is not None:
                return 422, self._template("milestone-exists")
            number = len(self._milestone_titles) + 1
            self._milestone_titles[number] = title
            self._milestone_states[number] = "open"
            return 201, self._milestone(number)
        tail = path[len(root) + 1 :] if path.startswith(root + "/") else ""
        if method == "PATCH" and tail.isdigit() and int(tail) in self._milestone_titles:
            wanted = body.get("state")
            if isinstance(wanted, str):
                self._milestone_states[int(tail)] = wanted
            return 200, self._milestone(int(tail))
        return 404, self._template("rest-not-found")

    def seed_issue(self, title: str, body: str = "", labels: Sequence[str] = ()) -> str:
        return self._create_issue_row(title, body, labels, None)

    def seed_labels(self, names: Sequence[str]) -> None:
        for name in names:
            self._ensure_label(name)

    def seed_projects(self, titles: Sequence[str]) -> None:
        for title in titles:
            project_id = f"project-{len(self._project_titles) + 1}"
            self._project_titles[project_id] = title
            self._items[project_id] = []
            self._statuses[project_id] = {}

    def seed_milestones(self, titles: Sequence[str]) -> None:
        for title in titles:
            number = len(self._milestone_titles) + 1
            self._milestone_titles[number] = title
            self._milestone_states[number] = "open"

    def seed_assignee(self, issue_id: str, user_id: str) -> None:
        self._assignees[issue_id].append(user_id)

    def seed_comment(self, issue_id: str, body: Optional[str]) -> None:
        self._comments[issue_id].append(body)

    def comments(self, issue_id: str) -> List[Optional[str]]:
        return list(self._comments[issue_id])

    def issues(self) -> List[Dict[str, JsonValue]]:
        rows: List[Dict[str, JsonValue]] = []
        for issue_id in self._order:
            names: List[JsonValue] = list(self._issue_labels[issue_id])
            users: List[JsonValue] = list(self._assignees[issue_id])
            rows.append(
                {
                    "id": issue_id,
                    "number": self._number[issue_id],
                    "title": self._title[issue_id],
                    "body": self._body[issue_id],
                    "closed": self._closed[issue_id],
                    "labels": names,
                    "milestone": self._issue_milestone[issue_id],
                    "assignees": users,
                    "parent": self._parent[issue_id],
                }
            )
        return rows

    def projects(self) -> List[Dict[str, JsonValue]]:
        rows: List[Dict[str, JsonValue]] = []
        for project_id, title in self._project_titles.items():
            items: List[JsonValue] = list(self._items[project_id])
            statuses: Dict[str, JsonValue] = dict(self._statuses[project_id])
            rows.append({"id": project_id, "title": title, "items": items, "statuses": statuses})
        return rows

    def labels(self) -> List[str]:
        return list(self._labels.values())

    def milestones(self) -> List[Dict[str, JsonValue]]:
        return [
            {"number": number, "title": title, "state": self._milestone_states[number]}
            for number, title in self._milestone_titles.items()
        ]
