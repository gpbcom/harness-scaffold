from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue


def a_user(user_id: str = "user-1") -> Dict[str, JsonValue]:
    return {"id": user_id, "login": "octocat", "name": "The Octocat"}


def a_label(label_id: str = "label-1", name: str = "bug") -> Dict[str, JsonValue]:
    return {"id": label_id, "name": name}


def a_reference(node_id: str = "node-1") -> Dict[str, JsonValue]:
    return {"id": node_id}


def a_page_info(has_next_page: bool = False, end_cursor: Optional[str] = "1") -> Dict[str, JsonValue]:
    return {"hasNextPage": has_next_page, "endCursor": end_cursor}


def a_page(nodes: List[JsonValue]) -> Dict[str, JsonValue]:
    return {"pageInfo": a_page_info(), "nodes": nodes}


def a_placement() -> Dict[str, JsonValue]:
    return {"id": "item-1", "project": {"id": "project-1"}, "fieldValueByName": {"name": "Ready"}}


def an_issue(issue_id: str = "issue-1", placed: bool = False) -> Dict[str, JsonValue]:
    issue: Dict[str, JsonValue] = {
        "id": issue_id,
        "number": 1,
        "title": "T1.01 First ticket",
        "url": "https://github.com/octo-org/roadmap/issues/1",
        "body": "Body\n\n<!-- hscaffold-kind: ticket -->",
        "closed": False,
        "assignees": {"nodes": [a_user()]},
        "labels": {"nodes": [a_label()]},
        "milestone": {"id": "milestone-1", "title": "M1", "number": 1},
        "parent": {"id": "issue-0", "title": "E1.1 Epic"},
    }
    if placed:
        issue["projectItems"] = {"nodes": [a_placement()]}
    return issue


def a_project(project_id: str = "project-1") -> Dict[str, JsonValue]:
    return {
        "id": project_id,
        "title": "Roadmap",
        "url": "https://github.com/orgs/octo-org/projects/1",
        "field": {
            "id": "status-field",
            "options": [{"id": "option-0", "name": "Backlog"}, {"id": "option-1", "name": "Ready"}],
        },
    }


def a_project_item() -> Dict[str, JsonValue]:
    return {"id": "item-1", "fieldValueByName": {"name": "Ready"}, "content": an_issue()}


def a_milestone_resource() -> Dict[str, JsonValue]:
    return {"number": 1, "title": "M1", "state": "open", "node_id": "milestone-1"}
