from __future__ import annotations

# Standard library imports
import json
import threading
from pathlib import Path
from typing import Dict, List, Optional, Tuple, cast

# Third-party imports
from pydantic import JsonValue


class GitLabWorkspace:
    NOT_FOUND: Tuple[int, JsonValue] = (404, {"message": "404 Not Found"})
    FORBIDDEN: Tuple[int, JsonValue] = (403, {"message": "403 Forbidden"})
    LINK_TYPES = ("relates_to", "blocks", "is_blocked_by")
    REVERSED = {"relates_to": "relates_to", "blocks": "is_blocked_by", "is_blocked_by": "blocks"}

    def __init__(self, recording: Path) -> None:
        data = cast(Dict[str, JsonValue], json.loads(recording.read_text(encoding="utf-8")))
        self.project = cast(Dict[str, JsonValue], data["project"])
        self.user = cast(Dict[str, JsonValue], data["user"])
        self.users = cast(List[Dict[str, JsonValue]], data["users"])
        self.labels = cast(List[Dict[str, JsonValue]], data["labels"])
        self.boards = cast(List[Dict[str, JsonValue]], data["boards"])
        self.milestones = cast(List[Dict[str, JsonValue]], data["milestones"])
        self.issues = cast(List[Dict[str, JsonValue]], data["issues"])
        self.epics = cast(List[Dict[str, JsonValue]], data["epics"])
        self.links = cast(List[Dict[str, JsonValue]], data["links"])
        self.epics_refused = False
        self.blocking_refused = False
        self.scopes_missing = False
        self.counter = 1000
        self._lock = threading.Lock()

    def _next_id(self) -> int:
        self.counter += 1
        return self.counter - 1

    def _find(self, items: List[Dict[str, JsonValue]], key: str, value: JsonValue) -> Optional[Dict[str, JsonValue]]:
        for item in items:
            if item[key] == value:
                return item
        return None

    def _own_project(self, reference: str) -> bool:
        return reference in (str(self.project["id"]), str(self.project["path_with_namespace"]))

    def _namespace(self) -> Dict[str, JsonValue]:
        return cast(Dict[str, JsonValue], self.project["namespace"])

    def _own_group(self, reference: str) -> bool:
        namespace = self._namespace()
        return namespace["kind"] == "group" and reference in (str(namespace["id"]), str(namespace["full_path"]))

    def _names(self, text: JsonValue) -> List[str]:
        return [name.strip() for name in str(text or "").split(",") if name.strip()]

    def _label(self, name: str) -> Dict[str, JsonValue]:
        found = self._find(self.labels, "name", name)
        if found is not None:
            return found
        label: Dict[str, JsonValue] = {"id": self._next_id(), "name": name, "color": "#428BCA"}
        self.labels.append(label)
        return label

    def _issue_view(self, issue: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        view = dict(issue)
        epic = self._find(self.epics, "id", issue.get("epic_id"))
        view["epic"] = {"id": epic["id"], "iid": epic["iid"], "title": epic["title"]} if epic else None
        view.pop("epic_id", None)
        return view

    def _milestone_ref(self, milestone_id: JsonValue) -> Optional[Dict[str, JsonValue]]:
        milestone = self._find(self.milestones, "id", milestone_id)
        return {"id": milestone["id"], "title": milestone["title"]} if milestone else None

    def _assignees(self, ids: List[JsonValue]) -> Optional[List[JsonValue]]:
        found: List[JsonValue] = []
        for user_id in ids:
            if user_id in (0, "0"):
                continue
            user = self._find(self.users, "id", user_id)
            if user is None:
                return None
            found.append({"id": user["id"], "username": user["username"], "name": user["name"]})
        return found

    def _create_issue(self, body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if not body.get("title"):
            return 400, {"message": "title is missing"}
        milestone = None
        if body.get("milestone_id") is not None:
            milestone = self._milestone_ref(body["milestone_id"])
            if milestone is None:
                return 404, {"message": "404 Milestone Not Found"}
        iid = max([int(str(issue["iid"])) for issue in self.issues], default=0) + 1
        names = self._names(body.get("labels"))
        for name in names:
            self._label(name)
        issue: Dict[str, JsonValue] = {
            "id": self._next_id(),
            "iid": iid,
            "project_id": self.project["id"],
            "title": body["title"],
            "description": body.get("description", ""),
            "state": "opened",
            "labels": cast(JsonValue, names),
            "milestone": cast(JsonValue, milestone),
            "assignees": [],
            "epic_id": None,
            "web_url": f"{self.project['web_url']}/-/issues/{iid}",
        }
        self.issues.append(issue)
        return 201, self._issue_view(issue)

    def _update_issue(self, issue: Dict[str, JsonValue], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if "assignee_ids" in body:
            assignees = self._assignees(cast(List[JsonValue], body["assignee_ids"] or []))
            if assignees is None:
                return 400, {"message": "assignee_ids is invalid"}
            issue["assignees"] = cast(JsonValue, assignees)
        for key in ("title", "description"):
            if key in body:
                issue[key] = body[key]
        names = cast(List[str], list(cast(List[str], issue["labels"])))
        for name in self._names(body.get("add_labels")):
            self._label(name)
            if name not in names:
                names.append(name)
        removed = self._names(body.get("remove_labels"))
        issue["labels"] = cast(JsonValue, [name for name in names if name not in removed])
        match body.get("state_event"):
            case "close":
                issue["state"] = "closed"
            case "reopen":
                issue["state"] = "opened"
        return 200, self._issue_view(issue)

    def _issue_route(self, method: str, parts: List[str], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if len(parts) == 3 and method == "GET":
            return 200, cast(JsonValue, [self._issue_view(issue) for issue in self.issues])
        if len(parts) == 3 and method == "POST":
            return self._create_issue(body)
        issue = self._find(self.issues, "iid", int(parts[3])) if len(parts) >= 4 and parts[3].isdigit() else None
        if issue is None:
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        if len(parts) == 4 and method == "GET":
            return 200, self._issue_view(issue)
        if len(parts) == 4 and method == "PUT":
            return self._update_issue(issue, body)
        if len(parts) == 5 and parts[4] == "links" and method in ("GET", "POST"):
            return self._link_route(method, issue, body)
        return cast(Tuple[int, JsonValue], self.NOT_FOUND)

    def _link_route(
        self, method: str, issue: Dict[str, JsonValue], body: Dict[str, JsonValue]
    ) -> Tuple[int, JsonValue]:
        if method == "GET":
            return 200, cast(JsonValue, self._links_of(issue))
        link_type = str(body.get("link_type", "relates_to"))
        if link_type not in self.LINK_TYPES:
            return 400, {"message": "link_type does not have a valid value"}
        if self.blocking_refused and link_type != "relates_to":
            return cast(Tuple[int, JsonValue], self.FORBIDDEN)
        if not self._own_project(str(body.get("target_project_id", ""))):
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        target = self._find(self.issues, "iid", int(str(body.get("target_issue_iid", 0))))
        if target is None:
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        for link in self.links:
            if {link["source_id"], link["target_id"]} == {issue["id"], target["id"]}:
                return 409, {"message": "Issue(s) already assigned"}
        new_link: Dict[str, JsonValue] = {
            "id": self._next_id(),
            "source_id": issue["id"],
            "target_id": target["id"],
            "link_type": link_type,
        }
        self.links.append(new_link)
        return 201, {
            "source_issue": self._issue_view(issue),
            "target_issue": self._issue_view(target),
            "link_type": link_type,
        }

    def _links_of(self, issue: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        linked: List[Dict[str, JsonValue]] = []
        for link in self.links:
            if link["source_id"] == issue["id"]:
                other_id, link_type = link["target_id"], str(link["link_type"])
            elif link["target_id"] == issue["id"]:
                other_id, link_type = link["source_id"], self.REVERSED[str(link["link_type"])]
            else:
                continue
            other = self._find(self.issues, "id", other_id)
            assert other is not None
            linked.append({**self._issue_view(other), "link_type": link_type, "issue_link_id": link["id"]})
        return linked

    def _label_route(self, method: str, body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if method == "GET":
            return 200, cast(JsonValue, self.labels)
        if not body.get("name") or not body.get("color"):
            return 400, {"message": "name, color are missing"}
        if self._find(self.labels, "name", body["name"]) is not None:
            return 409, {"message": "Label already exists"}
        return 201, self._label(str(body["name"])) | {"color": body["color"]}

    def _board_route(self, method: str, parts: List[str], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if len(parts) == 3 and method == "GET":
            return 200, cast(JsonValue, self.boards)
        if len(parts) == 3 and method == "POST":
            if not body.get("name"):
                return 400, {"message": "name is missing"}
            board: Dict[str, JsonValue] = {"id": self._next_id(), "name": body["name"], "lists": []}
            self.boards.append(board)
            return 201, board
        board_found = self._find(self.boards, "id", int(parts[3])) if parts[3].isdigit() else None
        if board_found is None or len(parts) != 5 or parts[4] != "lists" or method != "POST":
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        label = self._find(self.labels, "id", body.get("label_id"))
        if label is None:
            return 400, {"message": "label_id is invalid"}
        lists = cast(List[Dict[str, JsonValue]], board_found["lists"])
        entry: Dict[str, JsonValue] = {
            "id": self._next_id(),
            "position": len(lists) + 1,
            "label": {"id": label["id"], "name": label["name"]},
        }
        lists.append(entry)
        return 201, entry

    def _milestone_route(
        self, method: str, parts: List[str], query: Dict[str, str], body: Dict[str, JsonValue]
    ) -> Tuple[int, JsonValue]:
        if len(parts) == 3 and method == "GET":
            title = query.get("title")
            return 200, cast(JsonValue, [m for m in self.milestones if title is None or m["title"] == title])
        if len(parts) == 3 and method == "POST":
            if not body.get("title"):
                return 400, {"message": "title is missing"}
            milestone: Dict[str, JsonValue] = {"id": self._next_id(), "title": body["title"], "state": "active"}
            self.milestones.append(milestone)
            return 201, milestone
        found = self._find(self.milestones, "id", int(parts[3])) if len(parts) == 4 and parts[3].isdigit() else None
        if found is None or method != "PUT":
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        if body.get("state_event") == "close":
            found["state"] = "closed"
        elif body.get("state_event") == "activate":
            found["state"] = "active"
        return 200, found

    def _project_route(
        self, method: str, parts: List[str], query: Dict[str, str], body: Dict[str, JsonValue]
    ) -> Tuple[int, JsonValue]:
        if not self._own_project(parts[1]):
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        if len(parts) == 2 and method == "GET":
            return 200, self.project
        tail = parts[2] if len(parts) > 2 else ""
        if tail == "labels" and len(parts) == 3:
            return self._label_route(method, body)
        if tail == "boards" and (len(parts) == 3 or len(parts) == 5):
            return self._board_route(method, parts, body)
        if tail == "milestones":
            return self._milestone_route(method, parts, query, body)
        if tail == "issues":
            return self._issue_route(method, parts, body)
        return cast(Tuple[int, JsonValue], self.NOT_FOUND)

    def _epic_route(self, method: str, parts: List[str], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if self.epics_refused:
            return cast(Tuple[int, JsonValue], self.FORBIDDEN)
        if not self._own_group(parts[1]) or len(parts) < 3 or parts[2] != "epics":
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        if len(parts) == 3 and method == "GET":
            return 200, cast(JsonValue, self.epics)
        if len(parts) == 3 and method == "POST":
            if not body.get("title"):
                return 400, {"message": "title is missing"}
            iid = len(self.epics) + 1
            epic: Dict[str, JsonValue] = {
                "id": self._next_id(),
                "iid": iid,
                "title": body["title"],
                "description": body.get("description", ""),
            }
            self.epics.append(epic)
            return 201, epic
        epic_found = self._find(self.epics, "iid", int(parts[3])) if parts[3].isdigit() else None
        issue = self._find(self.issues, "id", int(parts[5])) if len(parts) == 6 and parts[5].isdigit() else None
        if method != "POST" or len(parts) != 6 or parts[4] != "issues" or epic_found is None or issue is None:
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        issue["epic_id"] = epic_found["id"]
        return 201, {"id": issue["id"], "epic": epic_found["id"], "issue": self._issue_view(issue)}

    def _route(
        self, method: str, parts: List[str], query: Dict[str, str], body: Dict[str, JsonValue]
    ) -> Tuple[int, JsonValue]:
        head = parts[0] if parts else ""
        match (method, head):
            case ("GET", "user") if len(parts) == 1:
                return 200, self.user
            case ("GET", "users") if len(parts) == 1:
                name = query.get("username")
                return 200, cast(
                    JsonValue, [u for u in self.users if name is None or str(u["username"]).lower() == name.lower()]
                )
            case ("GET", "personal_access_tokens") if parts == ["personal_access_tokens", "self"]:
                if self.scopes_missing:
                    return cast(Tuple[int, JsonValue], self.NOT_FOUND)
                return 200, {"scopes": ["api"]}
            case (_, "projects") if len(parts) >= 2:
                return self._project_route(method, parts, query, body)
            case (_, "groups") if len(parts) >= 2:
                return self._epic_route(method, parts, body)
        return cast(Tuple[int, JsonValue], self.NOT_FOUND)

    def without_boards(self) -> None:
        with self._lock:
            self.boards.clear()
            self.labels.clear()

    def without_epics(self) -> None:
        with self._lock:
            self.epics_refused = True

    def without_blocking(self) -> None:
        with self._lock:
            self.blocking_refused = True

    def without_scopes(self) -> None:
        with self._lock:
            self.scopes_missing = True

    def in_user_namespace(self) -> None:
        with self._lock:
            self.project["namespace"] = {"id": 7, "kind": "user", "full_path": "acme"}

    def answer(
        self, method: str, parts: List[str], query: Dict[str, str], body: Optional[Dict[str, JsonValue]]
    ) -> Tuple[int, JsonValue]:
        with self._lock:
            status, answer = self._route(method, parts, query, body or {})
        return status, json.loads(json.dumps(answer))
