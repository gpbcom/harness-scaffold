from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.jira.reader.reader import IssueFields
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState


def _types() -> List[JsonValue]:
    return [
        {"id": "10", "name": "Initiative", "hierarchyLevel": 2, "subtask": False},
        {"id": "11", "name": "Epic", "hierarchyLevel": 1, "subtask": False},
        {"id": "12", "name": "Story", "hierarchyLevel": 0, "subtask": False},
        {"id": "13", "name": "Task", "hierarchyLevel": 0, "subtask": False},
        {"id": "14", "name": "Bug", "hierarchyLevel": 0, "subtask": False},
        {"id": "15", "name": "Sub-task", "hierarchyLevel": -1, "subtask": True},
    ]


def _mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog",
        ready="Ready",
        planned="Planned",
        running="In Progress",
        in_review="In Review",
        done="Done",
    )


def _issue(**overrides: JsonValue) -> Dict[str, JsonValue]:
    fields: Dict[str, JsonValue] = {
        "summary": "T4.10: Jira fields",
        "issuetype": {"id": "13", "name": "Task", "hierarchyLevel": 0},
        "parent": {"key": "SE-2", "fields": {"summary": "E4.3: Adapters"}},
        "issuelinks": [
            {
                "type": {"name": "Blocks"},
                "inwardIssue": {"key": "SE-3", "fields": {"summary": "T4.09: Before"}},
            },
            {
                "type": {"name": "Blocks"},
                "outwardIssue": {"key": "SE-4", "fields": {"summary": "T4.11: After"}},
            },
            {
                "type": {"name": "Relates"},
                "inwardIssue": {"key": "SE-5", "fields": {"summary": "T4.12: Related"}},
            },
            {
                "type": {"name": "Blocks"},
                "inwardIssue": {"key": "SE-6", "fields": {"summary": "No identifier"}},
            },
        ],
        "status": {"name": "In Review", "statusCategory": {"key": "indeterminate"}},
        "assignee": {"accountId": "abc", "displayName": "Ada", "emailAddress": "ada@example.com"},
        "fixVersions": [{"name": "v1"}, {"name": "v2"}],
        "labels": ["engine"],
    }
    fields.update(overrides)
    return {"key": "SE-10", "fields": fields}


class TestIssueFields:
    @pytest.fixture
    def fields(self) -> IssueFields:
        return IssueFields("https://acme.atlassian.net/")

    def test_the_site_is_stored_without_a_trailing_slash(self, fields: IssueFields) -> None:
        assert fields.site == "https://acme.atlassian.net"

    def test_the_url_of_an_issue_is_under_browse(self, fields: IssueFields) -> None:
        assert fields.url("SE-10") == "https://acme.atlassian.net/browse/SE-10"

    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("Jira fields", "T4.10 Jira fields"),
            ("  Jira fields  ", "T4.10 Jira fields"),
            ("T4.10: Jira fields", "T4.10: Jira fields"),
            ("  T4.10 Jira fields ", "T4.10 Jira fields"),
        ],
    )
    def test_the_summary_carries_the_roadmap_id_once(self, fields: IssueFields, title: str, expected: str) -> None:
        assert fields.summary("T4.10", title) == expected

    @pytest.mark.parametrize(
        ("summary", "expected"),
        [
            ("P4", "P4"),
            ("P4 Adapters", "P4"),
            ("E4.3", "E4.3"),
            ("T4.10", "T4.10"),
            ("T4.10: x", "T4.10"),
            ("  T4.10 x", "T4.10"),
            ("Fix T4.10", None),
            ("T4.10x", None),
            ("Adapters", None),
            ("", None),
        ],
    )
    def test_the_roadmap_id_is_read_from_the_start_of_the_summary(
        self, fields: IssueFields, summary: str, expected: Optional[str]
    ) -> None:
        assert fields.roadmap_id(summary) == expected

    def test_a_blank_body_gives_a_document_without_content(self, fields: IssueFields) -> None:
        assert fields.document("  \n\n  ") == {"type": "doc", "version": 1, "content": []}

    def test_two_paragraphs_give_two_paragraph_nodes(self, fields: IssueFields) -> None:
        document = fields.document("  First one.  \n\n\nSecond one.\n")
        assert document == {
            "type": "doc",
            "version": 1,
            "content": [
                {"type": "paragraph", "content": [{"type": "text", "text": "First one."}]},
                {"type": "paragraph", "content": [{"type": "text", "text": "Second one."}]},
            ],
        }

    @pytest.mark.parametrize(
        ("kind", "expected"),
        [
            (BoardItemKind.PHASE, "10"),
            (BoardItemKind.EPIC, "11"),
            (BoardItemKind.TICKET, "13"),
        ],
    )
    def test_the_issue_type_of_each_kind_is_found(
        self, fields: IssueFields, kind: BoardItemKind, expected: str
    ) -> None:
        assert fields.issue_type(_types(), kind) == expected

    def test_a_phase_has_no_type_without_an_initiative_type(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [
            entry for entry in _types() if isinstance(entry, dict) and entry["name"] != "Initiative"
        ]
        assert fields.issue_type(types, BoardItemKind.PHASE) is None

    def test_a_phase_takes_the_lowest_level_from_two_up(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [
            {"id": "20", "name": "Theme", "hierarchyLevel": 3, "subtask": False},
            {"id": "21", "name": "Initiative", "hierarchyLevel": 2, "subtask": False},
        ]
        assert fields.issue_type(types, BoardItemKind.PHASE) == "21"

    def test_an_epic_has_no_type_without_one_at_level_one(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [{"id": "12", "name": "Story", "hierarchyLevel": 0, "subtask": False}]
        assert fields.issue_type(types, BoardItemKind.EPIC) is None

    def test_an_epic_type_named_epic_comes_first(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [
            {"id": "30", "name": "Feature", "hierarchyLevel": 1, "subtask": False},
            {"id": "31", "name": "Epic", "hierarchyLevel": 1, "subtask": False},
        ]
        assert fields.issue_type(types, BoardItemKind.EPIC) == "31"

    def test_a_ticket_without_a_task_type_takes_the_first_type_of_level_zero(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [
            {"id": "12", "name": "Story", "hierarchyLevel": 0, "subtask": False},
            {"id": "14", "name": "Bug", "hierarchyLevel": 0, "subtask": False},
        ]
        assert fields.issue_type(types, BoardItemKind.TICKET) == "12"

    def test_a_ticket_has_no_type_when_only_a_subtask_is_at_level_zero(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [{"id": "15", "name": "Sub-task", "hierarchyLevel": 0, "subtask": True}]
        assert fields.issue_type(types, BoardItemKind.TICKET) is None

    @pytest.mark.parametrize("types", [None, "text", 4, {}, [], ["x", 3, None, {"id": "1"}]])
    @pytest.mark.parametrize("kind", list(BoardItemKind))
    def test_malformed_issue_types_give_no_type(
        self, fields: IssueFields, types: JsonValue, kind: BoardItemKind
    ) -> None:
        assert fields.issue_type(types, kind) is None

    def test_the_bug_type_is_the_one_named_bug(self, fields: IssueFields) -> None:
        assert fields.bug_type(_types()) == "14"

    def test_the_bug_type_is_matched_without_regard_to_case(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [{"id": "40", "name": "BUG", "hierarchyLevel": 0, "subtask": False}]
        assert fields.bug_type(types) == "40"

    def test_the_bug_type_falls_back_to_the_task_type(self, fields: IssueFields) -> None:
        types: List[JsonValue] = [entry for entry in _types() if isinstance(entry, dict) and entry["name"] != "Bug"]
        assert fields.bug_type(types) == "13"

    def test_the_bug_type_is_none_for_a_malformed_list(self, fields: IssueFields) -> None:
        assert fields.bug_type("nothing") is None

    def test_the_create_body_without_a_milestone_has_no_fix_versions(self, fields: IssueFields) -> None:
        body = fields.create_body("SE", "13", "T4.10 x", "Hello.", ["a"], None)
        assert body == {
            "fields": {
                "project": {"key": "SE"},
                "issuetype": {"id": "13"},
                "summary": "T4.10 x",
                "description": fields.document("Hello."),
                "labels": ["a"],
            }
        }

    def test_the_create_body_with_a_milestone_names_the_fix_version(self, fields: IssueFields) -> None:
        body = fields.create_body("SE", "13", "T4.10 x", "", [], "v1")
        assert body["fields"]["fixVersions"] == [{"name": "v1"}]  # type: ignore[index,call-overload]

    def test_the_create_body_copies_the_labels(self, fields: IssueFields) -> None:
        labels = ["a"]
        body = fields.create_body("SE", "13", "x", "", labels, None)
        labels.append("b")
        assert body["fields"]["labels"] == ["a"]  # type: ignore[index,call-overload]

    def test_an_account_keeps_its_id_and_name_and_never_the_email(self, fields: IssueFields) -> None:
        account = fields.account({"accountId": "abc", "displayName": "Ada", "emailAddress": "ada@example.com"})
        assert account is not None
        assert (account.id, account.display_name) == ("abc", "Ada")
        assert "ada@example.com" not in account.model_dump_json()

    @pytest.mark.parametrize(
        "user",
        [None, "Ada", 3, [], {}, {"accountId": "abc"}, {"displayName": "Ada"}, {"accountId": 1, "displayName": "Ada"}],
    )
    def test_an_account_is_none_for_anything_but_an_id_and_a_name(self, fields: IssueFields, user: JsonValue) -> None:
        assert fields.account(user) is None

    def test_a_full_issue_becomes_a_board_item(self, fields: IssueFields) -> None:
        item = fields.to_item(_issue(), _mapping())
        assert item is not None
        assert item.roadmap_id == "T4.10"
        assert item.kind == BoardItemKind.TICKET
        assert item.title == "T4.10: Jira fields"
        assert item.tool_id == "SE-10"
        assert item.url == "https://acme.atlassian.net/browse/SE-10"
        assert item.parent == "E4.3"
        assert item.blocked_by == ["T4.09"]
        assert item.column == TicketState.IN_REVIEW
        assert item.closed is False
        assert item.assignee is not None
        assert item.assignee.id == "abc"
        assert item.milestone == "v1"
        assert item.labels == ["engine"]

    @pytest.mark.parametrize(
        ("level", "kind"),
        [
            (3, BoardItemKind.PHASE),
            (2, BoardItemKind.PHASE),
            (1, BoardItemKind.EPIC),
            (0, BoardItemKind.TICKET),
            (-1, BoardItemKind.TICKET),
        ],
    )
    def test_the_kind_comes_from_the_hierarchy_level(
        self, fields: IssueFields, level: int, kind: BoardItemKind
    ) -> None:
        item = fields.to_item(_issue(issuetype={"id": "1", "hierarchyLevel": level}), None)
        assert item is not None
        assert item.kind == kind

    def test_the_column_is_none_without_a_mapping(self, fields: IssueFields) -> None:
        item = fields.to_item(_issue(), None)
        assert item is not None
        assert item.column is None

    def test_the_column_is_none_for_a_status_the_mapping_does_not_know(self, fields: IssueFields) -> None:
        item = fields.to_item(_issue(status={"name": "Odd", "statusCategory": {"key": "new"}}), _mapping())
        assert item is not None
        assert item.column is None

    def test_an_issue_of_the_done_category_is_closed(self, fields: IssueFields) -> None:
        item = fields.to_item(_issue(status={"name": "Done", "statusCategory": {"key": "done"}}), _mapping())
        assert item is not None
        assert item.closed is True
        assert item.column == TicketState.DONE

    def test_an_issue_without_a_parent_milestone_or_assignee_has_defaults(self, fields: IssueFields) -> None:
        issue = _issue(parent=None, fixVersions=[], assignee=None, issuelinks=[], labels=[])
        item = fields.to_item(issue, None)
        assert item is not None
        assert item.parent is None
        assert item.milestone is None
        assert item.assignee is None
        assert item.blocked_by == []
        assert item.labels == []

    @pytest.mark.parametrize("summary", ["No identifier here", "", None, 3])
    def test_an_issue_without_a_roadmap_id_is_not_an_item(self, fields: IssueFields, summary: JsonValue) -> None:
        assert fields.to_item(_issue(summary=summary), _mapping()) is None

    @pytest.mark.parametrize(
        "issue",
        [
            None,
            "text",
            3,
            [],
            {},
            {"key": "SE-1"},
            {"key": "SE-1", "fields": None},
            {"key": "SE-1", "fields": []},
            {"key": "SE-1", "fields": {}},
        ],
    )
    def test_a_malformed_issue_gives_none_and_never_a_crash(self, fields: IssueFields, issue: JsonValue) -> None:
        assert fields.to_item(issue, _mapping()) is None

    @pytest.mark.parametrize(
        "overrides",
        [
            {"issuetype": None},
            {"parent": "SE-2"},
            {"parent": {"fields": None}},
            {"issuelinks": "none"},
            {"issuelinks": ["x", 1, None, {"type": None}, {"type": {"name": "Blocks"}, "inwardIssue": "SE-3"}]},
            {"status": None},
            {"status": {"name": 3, "statusCategory": "done"}},
            {"assignee": "Ada"},
            {"fixVersions": "v1"},
            {"fixVersions": [None, 3]},
            {"labels": None},
        ],
    )
    def test_malformed_fields_give_defaults_and_never_a_crash(
        self, fields: IssueFields, overrides: Dict[str, JsonValue]
    ) -> None:
        item = fields.to_item(_issue(**overrides), _mapping())
        assert item is not None
        assert item.roadmap_id == "T4.10"
        assert item.closed is False

    def test_the_column_is_found_without_regard_to_the_case_of_the_status(self, fields: IssueFields) -> None:
        mapping = _mapping().model_copy(update={"running": "in progress"})
        item = fields.to_item(_issue(status={"name": "In Progress", "statusCategory": {"key": "new"}}), mapping)
        assert item is not None
        assert item.column == TicketState.RUNNING
