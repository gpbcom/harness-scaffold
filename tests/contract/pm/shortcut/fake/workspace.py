from __future__ import annotations

# Standard library imports
import json
import threading
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, cast

# Third-party imports
from pydantic import JsonValue


class ShortcutWorkspace:
    NOT_FOUND = (404, {"message": "Resource not found."})

    def __init__(self, recording: Path) -> None:
        data = cast(Dict[str, JsonValue], json.loads(recording.read_text(encoding="utf-8")))
        self.member = cast(Dict[str, JsonValue], data["member"])
        self.groups = cast(List[Dict[str, JsonValue]], data["groups"])
        self.workflows = cast(List[Dict[str, JsonValue]], data["workflows"])
        self.members = cast(List[Dict[str, JsonValue]], data["members"])
        self.labels = cast(List[Dict[str, JsonValue]], data["labels"])
        self.stories = cast(List[Dict[str, JsonValue]], data["stories"])
        self.epics = cast(List[Dict[str, JsonValue]], data["epics"])
        self.objectives = cast(List[Dict[str, JsonValue]], data["objectives"])
        self.links = cast(List[Dict[str, JsonValue]], data["story_links"])
        self.forbidden: Set[Tuple[str, str]] = set()
        self.objectives_refused = False
        self.counter = 1000
        self._lock = threading.Lock()

    def _states(self) -> List[Dict[str, JsonValue]]:
        states: List[Dict[str, JsonValue]] = []
        for workflow in self.workflows:
            states.extend(cast(List[Dict[str, JsonValue]], workflow["states"]))
        return sorted(states, key=lambda state: cast(int, state["position"]))

    def _state(self, state_id: JsonValue) -> Optional[Dict[str, JsonValue]]:
        for state in self._states():
            if state["id"] == state_id:
                return state
        return None

    def _next_id(self) -> int:
        self.counter += 1
        return self.counter - 1

    def _find(self, items: List[Dict[str, JsonValue]], item_id: JsonValue) -> Optional[Dict[str, JsonValue]]:
        for item in items:
            if item["id"] == item_id:
                return item
        return None

    def _label(self, name: str) -> Dict[str, JsonValue]:
        for label in self.labels:
            if label["name"] == name:
                return label
        label = {"id": self._next_id(), "name": name, "archived": False}
        self.labels.append(label)
        return label

    def _label_refs(self, names: JsonValue) -> JsonValue:
        refs: List[JsonValue] = []
        for entry in cast(List[Dict[str, JsonValue]], names):
            label = self._label(str(entry["name"]))
            refs.append({"id": label["id"], "name": label["name"]})
        return refs

    def _story_view(self, story: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        state = self._state(story["workflow_state_id"])
        view = dict(story)
        view["completed"] = state is not None and state["type"] == "done"
        return view

    def _forbidden_move(self, story: Dict[str, JsonValue], target: JsonValue) -> Optional[Tuple[int, JsonValue]]:
        source = self._state(story["workflow_state_id"])
        destination = self._state(target)
        if source is None or destination is None:
            return None
        move = (str(source["name"]), str(destination["name"]))
        if move not in self.forbidden:
            return None
        return 422, {"message": f"The workflow does not allow a move from {move[0]} to {move[1]}."}

    def _create_story(self, body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        states = self._states()
        state_id = body.get("workflow_state_id", states[0]["id"])
        if self._state(state_id) is None:
            return 400, {"message": "Unknown workflow state."}
        story_id = self._next_id()
        story: Dict[str, JsonValue] = {
            "id": story_id,
            "name": body["name"],
            "description": body.get("description", ""),
            "app_url": f"https://app.shortcut.com/stand-in/story/{story_id}",
            "story_type": body.get("story_type", "feature"),
            "group_id": body["group_id"],
            "workflow_state_id": state_id,
            "epic_id": body.get("epic_id"),
            "owner_ids": body.get("owner_ids", []),
            "labels": self._label_refs(body.get("labels", [])),
            "story_links": [],
            "completed": False,
            "archived": False,
        }
        self.stories.append(story)
        return 201, self._story_view(story)

    def _update_story(self, story: Dict[str, JsonValue], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        known = {str(member["id"]) for member in self.members}
        owners = cast(List[str], body.get("owner_ids", []))
        if any(owner not in known for owner in owners):
            return 400, {"message": "Unknown member."}
        epic_id = body.get("epic_id")
        if epic_id is not None and self._find(self.epics, epic_id) is None:
            return 400, {"message": "Unknown epic."}
        if "workflow_state_id" in body:
            target = body["workflow_state_id"]
            if self._state(target) is None:
                return 400, {"message": "Unknown workflow state."}
            refusal = self._forbidden_move(story, target)
            if refusal is not None:
                return refusal
        for key in ("name", "description", "workflow_state_id", "owner_ids", "epic_id"):
            if key in body:
                story[key] = body[key]
        if "labels" in body:
            story["labels"] = self._label_refs(body["labels"])
        return 200, self._story_view(story)

    def _create_link(self, body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        subject = self._find(self.stories, body["subject_id"])
        target = self._find(self.stories, body["object_id"])
        if body["subject_id"] == body["object_id"]:
            return 400, {"message": "A story cannot link to itself."}
        if subject is None or target is None:
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        for link in self.links:
            if (link["subject_id"], link["object_id"], link["verb"]) == (
                body["subject_id"],
                body["object_id"],
                body["verb"],
            ):
                return 201, link
        link = {
            "id": self._next_id(),
            "subject_id": body["subject_id"],
            "object_id": body["object_id"],
            "verb": body["verb"],
        }
        self.links.append(link)
        for story, role in ((subject, "subject"), (target, "object")):
            cast(List[JsonValue], story["story_links"]).append({**link, "type": role})
        return 201, link

    def _create_epic(self, body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        epic_id = self._next_id()
        epic: Dict[str, JsonValue] = {
            "id": epic_id,
            "name": body["name"],
            "description": body.get("description", ""),
            "app_url": f"https://app.shortcut.com/stand-in/epic/{epic_id}",
            "group_ids": body.get("group_ids", []),
            "objective_ids": body.get("objective_ids", []),
            "archived": False,
        }
        self.epics.append(epic)
        return 201, epic

    def _objective(self, method: str, parts: List[str], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if self.objectives_refused:
            return 400, {"message": "Objectives are not enabled for this workspace."}
        if method == "GET" and len(parts) == 1:
            return 200, cast(JsonValue, self.objectives)
        if method == "POST" and len(parts) == 1:
            objective_id = self._next_id()
            objective: Dict[str, JsonValue] = {
                "id": objective_id,
                "name": body["name"],
                "description": body.get("description", ""),
                "state": "to do",
                "app_url": f"https://app.shortcut.com/stand-in/objective/{objective_id}",
            }
            self.objectives.append(objective)
            return 201, objective
        found = self._find(self.objectives, int(parts[1])) if method == "PUT" and parts[1].isdigit() else None
        if found is None:
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        found["state"] = body["state"]
        return 200, found

    def _label_route(self, method: str, body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if method == "GET":
            return 200, cast(JsonValue, self.labels)
        if any(label["name"] == body["name"] for label in self.labels):
            return 422, {"message": "A label with that name already exists."}
        return 201, self._label(str(body["name"]))

    def _story_route(self, method: str, parts: List[str], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        if method == "POST" and parts == ["stories", "search"]:
            matching = [story for story in self.stories if story["group_id"] == body["group_id"]]
            views = [self._story_view(story) for story in matching]
            if not body.get("includes_description"):
                views = [{key: value for key, value in view.items() if key != "description"} for view in views]
            return 200, cast(JsonValue, views)
        if method == "POST" and len(parts) == 1:
            return self._create_story(body)
        story = self._find(self.stories, int(parts[1])) if len(parts) == 2 and parts[1].isdigit() else None
        if story is None or method == "POST":
            return cast(Tuple[int, JsonValue], self.NOT_FOUND)
        if method == "GET":
            return 200, self._story_view(story)
        return self._update_story(story, body)

    def _route(self, method: str, parts: List[str], body: Dict[str, JsonValue]) -> Tuple[int, JsonValue]:
        head = parts[0] if parts else ""
        match (method, head):
            case ("GET", "member") if len(parts) == 1:
                return 200, self.member
            case ("GET", "groups") if len(parts) == 1:
                return 200, cast(JsonValue, self.groups)
            case ("GET", "workflows") if len(parts) == 1:
                return 200, cast(JsonValue, self.workflows)
            case ("GET", "members") if len(parts) == 1:
                return 200, cast(JsonValue, self.members)
            case ("GET" | "POST", "labels") if len(parts) == 1:
                return self._label_route(method, body)
            case (_, "stories"):
                return self._story_route(method, parts, body)
            case ("POST", "story-links") if len(parts) == 1:
                return self._create_link(body)
            case ("GET", "epics") if len(parts) == 1:
                return 200, cast(JsonValue, self.epics)
            case ("POST", "epics") if len(parts) == 1:
                return self._create_epic(body)
            case (_, "objectives") if len(parts) <= 2:
                return self._objective(method, parts, body)
        return cast(Tuple[int, JsonValue], self.NOT_FOUND)

    def forbid(self, from_state: str, to_state: str) -> None:
        with self._lock:
            self.forbidden.add((from_state, to_state))

    def refuse_objectives(self) -> None:
        with self._lock:
            self.objectives_refused = True

    def answer(self, method: str, path: str, body: Optional[Dict[str, JsonValue]]) -> Tuple[int, JsonValue]:
        parts = [part for part in path.split("/") if part]
        with self._lock:
            status, answer = self._route(method, parts, body or {})
        return status, json.loads(json.dumps(answer))
