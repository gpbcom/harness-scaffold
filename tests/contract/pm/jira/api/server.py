from __future__ import annotations

# Standard library imports
import base64
import json
import re
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple
from urllib.parse import parse_qsl

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.jira.api.handler import StandInJiraHandler


class RecordedJiraApi:
    KEY: ClassVar[str] = "HS"
    PROJECT_ID: ClassVar[str] = "10000"
    PROJECT_NAME: ClassVar[str] = "Harness Scaffold"
    EMAIL: ClassVar[str] = "bot@example.com"
    TOKEN: ClassVar[str] = "jira-api-token-7c1e9a"
    STATUSES: ClassVar[Tuple[str, ...]] = (
        "Backlog",
        "Selected for development",
        "Planned",
        "In progress",
        "In review",
        "Done",
    )
    RECORDING: ClassVar[Path] = Path(__file__).resolve().parents[1] / "recording" / "project.json"
    PREFIX: ClassVar[str] = "/rest/api/3"
    LINK_WORDS: ClassVar[Dict[str, Tuple[str, str]]] = {
        "Blocks": ("is blocked by", "blocks"),
        "Relates": ("relates to", "relates to"),
    }

    def __init__(
        self,
        workflow: str = "open",
        initiative: bool = True,
        missing_statuses: Optional[List[str]] = None,
        refuse_parent: bool = False,
        rate_limited: int = 0,
        granted: Optional[List[str]] = None,
        page_size: int = 50,
    ) -> None:
        recording = json.loads(self.RECORDING.read_text(encoding="utf-8"))
        self.workflow = workflow
        self.refuse_parent = refuse_parent
        self.rate_limited = rate_limited
        self.granted = granted
        self.page_size = page_size
        self.site = ""
        self.requests: List[Tuple[str, str, JsonValue]] = []
        self.issues: Dict[str, Dict[str, JsonValue]] = {}
        self.links: List[Dict[str, JsonValue]] = []
        self.versions: List[Dict[str, JsonValue]] = []
        self._recording: Dict[str, JsonValue] = recording
        self._types = [
            entry for entry in self._objects(recording["issueTypes"]) if initiative or entry["name"] != "Initiative"
        ]
        self._steps = [name for name in self.STATUSES if name not in (missing_statuses or [])]
        self._status_objects = {entry["name"]: entry for entry in self._objects(recording["statuses"])}
        self._users = self._objects(recording["users"])
        self._link_count = 0
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @staticmethod
    def _object(value: JsonValue) -> Dict[str, JsonValue]:
        return value if isinstance(value, dict) else {}

    @staticmethod
    def _objects(value: JsonValue) -> List[Dict[str, JsonValue]]:
        return [entry for entry in value if isinstance(entry, dict)] if isinstance(value, list) else []

    @staticmethod
    def _error(
        status: int, message: Optional[str] = None, errors: Optional[Dict[str, str]] = None
    ) -> Tuple[int, JsonValue]:
        messages: List[JsonValue] = [message] if message else []
        problems: Dict[str, JsonValue] = {key: value for key, value in (errors or {}).items()}
        return status, {"errorMessages": messages, "errors": problems}

    def _authorised(self, authorization: str) -> bool:
        wanted = base64.b64encode(self.credential().encode("utf-8")).decode("ascii")
        return authorization == f"Basic {wanted}"

    def _type(self, type_id: str) -> Optional[Dict[str, JsonValue]]:
        return next((entry for entry in self._types if entry["id"] == type_id), None)

    def _status(self, name: str) -> Dict[str, JsonValue]:
        return dict(self._status_objects[name])

    def _user(self, account_id: str) -> Optional[Dict[str, JsonValue]]:
        return next((entry for entry in self._users if entry["accountId"] == account_id), None)

    def _offered(self, current: str) -> List[str]:
        if current not in self._steps:
            return [] if self.workflow == "linear" else list(self._steps)
        position = self._steps.index(current)
        if self.workflow == "linear":
            return self._steps[position + 1 : position + 2]
        return [name for name in self._steps if name != current]

    def _transition_id(self, name: str) -> str:
        return str(11 + self.STATUSES.index(name))

    def _labels(self, key: str) -> List[JsonValue]:
        labels = self._object(self.issues[key]["fields"]).get("labels")
        return labels if isinstance(labels, list) else []

    def _summary_of(self, key: str) -> JsonValue:
        return self._object(self.issues[key]["fields"]).get("summary")

    def _reference(self, key: str) -> Dict[str, JsonValue]:
        return {"key": key, "fields": {"summary": self._summary_of(key)}}

    def _parent_problem(self, fields: Dict[str, JsonValue]) -> Optional[Tuple[int, JsonValue]]:
        parent = self._object(fields.get("parent"))
        if "parent" not in fields or not parent:
            return None
        if self.refuse_parent:
            return self._error(
                400, errors={"parent": "Given parent work item does not belong to appropriate hierarchy."}
            )
        if str(parent.get("key")) not in self.issues:
            return self._error(400, errors={"parent": "Given parent work item does not exist."})
        return None

    def _create(self, payload: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        fields = self._object(payload.get("fields"))
        summary = fields.get("summary")
        if not isinstance(summary, str) or not summary.strip():
            return self._error(400, errors={"summary": "You must specify a summary of the issue."})
        issue_type = self._type(str(self._object(fields.get("issuetype")).get("id")))
        if issue_type is None:
            return self._error(400, errors={"issuetype": "Specify a valid issue type."})
        problem = self._parent_problem(fields)
        if problem is not None:
            return problem
        fix_versions: List[JsonValue] = []
        for wanted in self._objects(fields.get("fixVersions")):
            found = next((entry for entry in self.versions if entry["name"] == wanted.get("name")), None)
            if found is None:
                return self._error(400, errors={"fixVersions": f"Version name '{wanted.get('name')}' is not valid."})
            fix_versions.append({"id": found["id"], "name": found["name"]})
        number = len(self.issues) + 1
        key = f"{self.KEY}-{number}"
        identifier = f"101{number:02d}"
        labels = fields.get("labels")
        issue_fields: Dict[str, JsonValue] = {
            "summary": summary,
            "description": fields.get("description"),
            "status": self._status(self._steps[0]),
            "labels": list(labels) if isinstance(labels, list) else [],
            "assignee": None,
            "fixVersions": fix_versions,
            "issuetype": dict(issue_type),
            "issuelinks": [],
        }
        self.issues[key] = {
            "id": identifier,
            "key": key,
            "self": f"{self.site}{self.PREFIX}/issue/{identifier}",
            "fields": issue_fields,
        }
        if "parent" in fields and self._object(fields.get("parent")):
            issue_fields["parent"] = self._reference(str(self._object(fields["parent"])["key"]))
        return 201, {"id": identifier, "key": key, "self": self.issues[key]["self"]}

    def _edit(self, key: str, payload: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if key not in self.issues:
            return self._error(404, "Issue does not exist or you do not have permission to see it.")
        issue_fields = self._object(self.issues[key]["fields"])
        fields = self._object(payload.get("fields"))
        problem = self._parent_problem(fields)
        if problem is not None:
            return problem
        for name in ("summary", "description", "labels"):
            if name in fields:
                issue_fields[name] = fields[name]
        if "parent" in fields:
            parent = self._object(fields["parent"])
            if parent:
                issue_fields["parent"] = self._reference(str(parent["key"]))
            else:
                issue_fields.pop("parent", None)
        labels = issue_fields.get("labels")
        current = list(labels) if isinstance(labels, list) else []
        for operation in self._objects(self._object(payload.get("update")).get("labels")):
            if "remove" in operation:
                current = [label for label in current if label != operation["remove"]]
            if "add" in operation and operation["add"] not in current:
                current.append(operation["add"])
        issue_fields["labels"] = current
        return 204, None

    def _assign(self, key: str, payload: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if key not in self.issues:
            return self._error(404, "Issue does not exist or you do not have permission to see it.")
        issue_fields = self._object(self.issues[key]["fields"])
        account_id = payload.get("accountId")
        if account_id is None:
            issue_fields["assignee"] = None
            return 204, None
        user = self._user(str(account_id))
        if user is None:
            return self._error(404, "User does not exist.")
        issue_fields["assignee"] = {
            "accountId": user["accountId"],
            "displayName": user["displayName"],
            "accountType": "atlassian",
        }
        return 204, None

    def _transitions(self, key: str) -> Tuple[int, JsonValue]:
        if key not in self.issues:
            return self._error(404, "Issue does not exist or you do not have permission to see it.")
        current = str(self._object(self._object(self.issues[key]["fields"]).get("status")).get("name"))
        offered: List[JsonValue] = [
            {"id": self._transition_id(name), "name": name, "to": self._status(name)} for name in self._offered(current)
        ]
        return 200, {"transitions": offered}

    def _transition(self, key: str, payload: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if key not in self.issues:
            return self._error(404, "Issue does not exist or you do not have permission to see it.")
        issue_fields = self._object(self.issues[key]["fields"])
        current = str(self._object(issue_fields.get("status")).get("name"))
        wanted = str(self._object(payload.get("transition")).get("id"))
        for name in self._offered(current):
            if self._transition_id(name) == wanted:
                issue_fields["status"] = self._status(name)
                return 204, None
        return self._error(400, f"Transition id '{wanted}' is not valid for this issue.")

    def _link(self, payload: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        kind = str(self._object(payload.get("type")).get("name"))
        inward = str(self._object(payload.get("inwardIssue")).get("key"))
        outward = str(self._object(payload.get("outwardIssue")).get("key"))
        if kind not in self.LINK_WORDS:
            return self._error(400, f"No issue link type with name '{kind}' found.")
        if inward not in self.issues or outward not in self.issues:
            return self._error(404, "Issue does not exist or you do not have permission to see it.")
        self._link_count += 1
        words = self.LINK_WORDS[kind]
        described: Dict[str, JsonValue] = {"name": kind, "inward": words[0], "outward": words[1]}
        identifier = f"1000{self._link_count}"
        blocked = self._object(self.issues[outward]["fields"])
        blocker = self._object(self.issues[inward]["fields"])
        for holder, side, other in ((blocked, "inwardIssue", inward), (blocker, "outwardIssue", outward)):
            held = holder["issuelinks"]
            if isinstance(held, list):
                held.append({"id": identifier, "type": described, side: self._reference(other)})
        self.links.append(payload)
        return 201, None

    def _search(self, query: Dict[str, str]) -> Tuple[int, JsonValue]:
        jql = query.get("jql", "")
        everything = re.fullmatch(rf'project = "{self.KEY}" ORDER BY key ASC', jql)
        labelled = re.fullmatch(rf'project = "{self.KEY}" AND labels = "(.*)"', jql)
        if everything is None and labelled is None:
            return self._error(400, f"Unsupported query: {jql}")
        keys = sorted(self.issues, key=lambda key: int(key.rsplit("-", 1)[1]))
        if labelled is not None:
            keys = [key for key in keys if labelled.group(1) in self._labels(key)]
        size = max(1, min(int(query.get("maxResults", "50")), self.page_size))
        token = query.get("nextPageToken", "0")
        start = int(token) if token.isdigit() else 0
        page: List[JsonValue] = [self.issues[key] for key in keys[start : start + size]]
        answer: Dict[str, JsonValue] = {"issues": page, "isLast": start + size >= len(keys)}
        if start + size < len(keys):
            answer["nextPageToken"] = str(start + size)
        return 200, answer

    def _statuses(self) -> List[JsonValue]:
        answer: List[JsonValue] = []
        for entry in self._types:
            listed: List[JsonValue] = [self._status(name) for name in self._steps]
            answer.append({"id": entry["id"], "name": entry["name"], "subtask": entry["subtask"], "statuses": listed})
        return answer

    def _version(self, method: str, version_id: Optional[str], payload: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if method == "POST":
            created: Dict[str, JsonValue] = {
                "id": f"2000{len(self.versions) + 1}",
                "name": payload.get("name"),
                "released": False,
                "projectId": int(self.PROJECT_ID),
            }
            self.versions.append(created)
            return 201, created
        found = next((entry for entry in self.versions if entry["id"] == version_id), None)
        if found is None:
            return self._error(404, "The version does not exist.")
        found.update({name: value for name, value in payload.items() if name in ("name", "released")})
        return 200, found

    def _project(self, key: str, section: Optional[str]) -> Tuple[int, JsonValue]:
        if key != self.KEY:
            return self._error(404, f"No project could be found with key '{key}'.")
        match section:
            case None:
                types: List[JsonValue] = [dict(entry) for entry in self._types]
                return 200, {"id": self.PROJECT_ID, "key": self.KEY, "name": self.PROJECT_NAME, "issueTypes": types}
            case "statuses":
                return 200, self._statuses()
            case "versions":
                listed: List[JsonValue] = [dict(entry) for entry in self.versions]
                return 200, listed
        return self._error(404, "Not found.")

    def _permissions(self, query: Dict[str, str]) -> Tuple[int, JsonValue]:
        asked = [name for name in query.get("permissions", "").split(",") if name]
        held = asked if self.granted is None else [name for name in asked if name in self.granted]
        answer: Dict[str, JsonValue] = {name: {"key": name, "havePermission": name in held} for name in asked}
        return 200, {"permissions": answer}

    def _search_users(self, query: Dict[str, str]) -> Tuple[int, JsonValue]:
        needle = query.get("query", "").casefold()
        found: List[JsonValue] = [dict(user) for user in self._users if needle in str(user["displayName"]).casefold()]
        return 200, found

    def _required(self, method: str, parts: List[str]) -> Optional[str]:
        match (method, parts):
            case ("POST", ["version"]) | ("PUT", ["version", _]):
                return "ADMINISTER_PROJECTS"
            case ("POST", ["issue"]):
                return "CREATE_ISSUES"
            case ("POST", ["issueLink"]):
                return "LINK_ISSUES"
            case ("PUT", ["issue", _, "assignee"]):
                return "ASSIGN_ISSUES"
            case ("POST", ["issue", _, "transitions"]):
                return "TRANSITION_ISSUES"
            case ("PUT", ["issue", _]):
                return "EDIT_ISSUES"
        return None

    def _route(
        self, method: str, path: str, query: Dict[str, str], payload: Dict[str, JsonValue]
    ) -> Tuple[int, JsonValue]:
        if not path.startswith(self.PREFIX + "/"):
            return self._error(404, "Not found.")
        parts = path[len(self.PREFIX) + 1 :].split("/")
        required = self._required(method, parts)
        if self.granted is not None and required is not None and required not in self.granted:
            return self._error(403, "You do not have permission to do this.")
        match (method, parts):
            case ("GET", ["myself"]):
                return 200, self._recording["myself"]
            case ("GET", ["mypermissions"]):
                return self._permissions(query)
            case ("GET", ["project", key]):
                return self._project(key, None)
            case ("GET", ["project", key, section]):
                return self._project(key, section)
            case ("POST", ["version"]):
                return self._version(method, None, payload)
            case ("PUT", ["version", version_id]):
                return self._version(method, version_id, payload)
            case ("GET", ["search", "jql"]):
                return self._search(query)
            case ("POST", ["issue"]):
                return self._create(payload)
            case ("GET", ["issue", key]):
                if key in self.issues:
                    return 200, self.issues[key]
                return self._error(404, "Issue does not exist or you do not have permission to see it.")
            case ("PUT", ["issue", key]):
                return self._edit(key, payload)
            case ("PUT", ["issue", key, "assignee"]):
                return self._assign(key, payload)
            case ("GET", ["issue", key, "transitions"]):
                return self._transitions(key)
            case ("POST", ["issue", key, "transitions"]):
                return self._transition(key, payload)
            case ("POST", ["issueLink"]):
                return self._link(payload)
            case ("GET", ["user", "search"]):
                return self._search_users(query)
        return self._error(404, "Not found.")

    def answer(
        self, method: str, path: str, raw_query: str, body: str, authorization: str
    ) -> Tuple[int, Dict[str, str], bytes]:
        parsed: JsonValue = json.loads(body) if body.strip() else None
        written = path + (f"?{raw_query}" if raw_query else "")
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        with self._lock:
            self.requests.append((method, written, parsed))
            if self.rate_limited > 0:
                self.rate_limited -= 1
                headers["Retry-After"] = "0"
                status, content = self._error(429, "Rate limit exceeded.")
            elif not self._authorised(authorization):
                status, content = self._error(401, "Client must be authenticated to access this resource.")
            else:
                query = dict(parse_qsl(raw_query, keep_blank_values=True))
                status, content = self._route(method, path, query, self._object(parsed))
        if content is None:
            return status, {}, b""
        return status, headers, json.dumps(content).encode("utf-8")

    def credential(self) -> str:
        return f"{self.EMAIL}:{self.TOKEN}"

    def start(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), StandInJiraHandler)
        self._server.daemon_threads = True
        setattr(self._server, "recorded", self)  # noqa: B010
        self.site = f"http://127.0.0.1:{self._server.server_address[1]}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
        if self._thread is not None:
            self._thread.join(timeout=10)
            self._thread = None
