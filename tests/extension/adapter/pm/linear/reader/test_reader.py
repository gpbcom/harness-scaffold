from __future__ import annotations

from typing import Dict, Optional

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.pm.linear.reader.reader import LinearIssueReader
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


def a_mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog",
        ready="Ready",
        planned="Planned",
        running="Running",
        in_review="In review",
        done="Done",
    )


def an_issue(
    title: str = "T4.12 Linear adapter",
    state_name: str = "Backlog",
    state_type: str = "unstarted",
    assignee: Optional[Dict[str, JsonValue]] = None,
    parent: Optional[Dict[str, JsonValue]] = None,
    project: Optional[Dict[str, JsonValue]] = None,
    labels: Optional[Dict[str, JsonValue]] = None,
    inverse_relations: Optional[Dict[str, JsonValue]] = None,
) -> LinearIssue:
    return LinearIssue.model_validate(
        {
            "id": "issue-1",
            "identifier": "ENG-12",
            "title": title,
            "description": None,
            "url": "https://linear.app/team/issue/ENG-12",
            "priority": 0,
            "state": {"id": "state-1", "name": state_name, "type": state_type},
            "assignee": assignee,
            "parent": parent,
            "project": project,
            "labels": labels or {"nodes": []},
            "inverseRelations": inverse_relations or {"nodes": []},
        }
    )


class TestLinearIssueReader:
    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("T4.12 Linear adapter", "T4.12"),
            ("E4.3: Project management", "E4.3"),
            ("P4", "P4"),
            ("A bug", None),
        ],
    )
    def test_the_roadmap_id_is_the_one_that_opens_the_title(self, title: str, expected: Optional[str]) -> None:
        assert LinearIssueReader().roadmap_id(title) == expected

    @pytest.mark.parametrize(
        ("roadmap_id", "kind"),
        [("P4", BoardItemKind.PHASE), ("E4.3", BoardItemKind.EPIC), ("T4.12", BoardItemKind.TICKET)],
    )
    def test_the_kind_follows_the_letter_of_the_roadmap_id(self, roadmap_id: str, kind: BoardItemKind) -> None:
        assert LinearIssueReader().kind_of(roadmap_id) == kind

    def test_an_issue_without_a_roadmap_id_is_not_read(self) -> None:
        assert LinearIssueReader().read(an_issue(title="A bug")) is None

    def test_an_issue_is_read_as_a_board_item(self) -> None:
        item = LinearIssueReader().read(an_issue())
        assert isinstance(item, BoardItem)
        assert item.roadmap_id == "T4.12"
        assert item.kind == BoardItemKind.TICKET
        assert item.title == "T4.12 Linear adapter"
        assert item.tool_id == "issue-1"
        assert item.url == "https://linear.app/team/issue/ENG-12"
        assert item.parent is None
        assert item.blocked_by == []
        assert item.assignee is None
        assert item.milestone is None
        assert item.labels == []

    def test_the_title_is_kept_as_is(self) -> None:
        item = LinearIssueReader().read(an_issue(title="E4.3: Project management"))
        assert item is not None
        assert item.title == "E4.3: Project management"
        assert item.kind == BoardItemKind.EPIC

    @pytest.mark.parametrize(
        ("state_name", "state"),
        [
            ("Backlog", TicketState.BACKLOG),
            ("Ready", TicketState.READY),
            ("Planned", TicketState.PLANNED),
            ("Running", TicketState.RUNNING),
            ("In review", TicketState.IN_REVIEW),
            ("Done", TicketState.DONE),
        ],
    )
    def test_the_column_is_given_by_the_mapping(self, state_name: str, state: TicketState) -> None:
        item = LinearIssueReader(a_mapping()).read(an_issue(state_name=state_name))
        assert item is not None
        assert item.column == state

    def test_without_a_mapping_the_column_is_none(self) -> None:
        item = LinearIssueReader().read(an_issue(state_name="Running"))
        assert item is not None
        assert item.column is None

    @pytest.mark.parametrize(
        ("state_type", "closed"),
        [("completed", True), ("canceled", True), ("started", False), ("unstarted", False)],
    )
    def test_an_issue_is_closed_when_completed_or_canceled(self, state_type: str, closed: bool) -> None:
        item = LinearIssueReader().read(an_issue(state_type=state_type))
        assert item is not None
        assert item.closed is closed

    def test_the_parent_is_the_roadmap_id_of_the_parent_issue(self) -> None:
        issue = an_issue(parent={"id": "parent-1", "title": "E4.3: Project management"})
        item = LinearIssueReader().read(issue)
        assert item is not None
        assert item.parent == "E4.3"

    def test_a_parent_without_a_roadmap_id_gives_no_parent(self) -> None:
        issue = an_issue(parent={"id": "parent-1", "title": "Misc"})
        item = LinearIssueReader().read(issue)
        assert item is not None
        assert item.parent is None

    def test_blocked_by_lists_the_blocking_roadmap_ids_in_order(self) -> None:
        issue = an_issue(
            inverse_relations={
                "nodes": [
                    {"type": "blocks", "issue": {"id": "a", "title": "T4.10 First"}},
                    {"type": "related", "issue": {"id": "b", "title": "T4.99 Related"}},
                    {"type": "blocks", "issue": {"id": "c", "title": "Untitled"}},
                    {"type": "blocks", "issue": {"id": "d", "title": "T4.11 Second"}},
                ]
            }
        )
        item = LinearIssueReader().read(issue)
        assert item is not None
        assert item.blocked_by == ["T4.10", "T4.11"]

    def test_the_assignee_is_a_tool_account_without_a_handle(self) -> None:
        issue = an_issue(
            assignee={"id": "user-1", "name": "Ada Lovelace", "displayName": "ada", "email": "ada@example.com"}
        )
        item = LinearIssueReader().read(issue)
        assert item is not None
        assert item.assignee == ToolAccount(id="user-1", display_name="Ada Lovelace")
        assert item.assignee is not None
        assert item.assignee.handle is None

    def test_the_milestone_is_the_project_name(self) -> None:
        issue = an_issue(project={"id": "project-1", "name": "P4 Project management", "state": "planned"})
        item = LinearIssueReader().read(issue)
        assert item is not None
        assert item.milestone == "P4 Project management"

    def test_the_labels_are_the_label_names_in_order(self) -> None:
        issue = an_issue(labels={"nodes": [{"id": "l1", "name": "backend"}, {"id": "l2", "name": "bug"}]})
        item = LinearIssueReader().read(issue)
        assert item is not None
        assert item.labels == ["backend", "bug"]
