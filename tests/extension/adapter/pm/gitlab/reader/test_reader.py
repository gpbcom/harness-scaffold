from __future__ import annotations

# Standard library imports
import logging
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.gitlab.link.link import GitLabIssueLink
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class TestGitLabIssueReader:
    FINGERPRINT: str = "<!-- hscaffold-fingerprint: abc123 -->"

    @pytest.fixture
    def mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Open",
            ready="Ready",
            planned="status::Planned",
            running="status::Running",
            in_review="In review",
            done="Done",
        )

    @pytest.fixture
    def issue(self) -> Dict[str, JsonValue]:
        return {
            "id": 115,
            "iid": 15,
            "project_id": 3,
            "title": "T4.11 GitLab adapter",
            "web_url": "https://gitlab.com/demo/repo/-/issues/15",
            "description": "Body.\nSecond line.",
            "state": "opened",
            "labels": ["backend", "status::Planned"],
            "milestone": {"id": 4, "title": "Sprint 4"},
            "epic": {"id": 43, "iid": 3, "title": "E4.3 Project management"},
            "assignees": [
                {"id": 1, "username": "ada", "name": "Ada Lovelace"},
                {"id": 2, "username": "bob", "name": "Bob"},
            ],
        }

    @pytest.fixture
    def links(self) -> List[GitLabIssueLink]:
        return [
            GitLabIssueLink(iid=20, project_id=3, title="T4.10 Jira adapter", link_type="is_blocked_by"),
            GitLabIssueLink(iid=21, project_id=3, title="T4.09 Linear adapter", link_type="blocks"),
            GitLabIssueLink(iid=22, project_id=3, title="T4.08 Notion adapter", link_type="is_blocked_by"),
            GitLabIssueLink(iid=23, project_id=3, title="T4.07 Trello adapter", link_type="relates_to"),
            GitLabIssueLink(iid=24, project_id=9, title="T4.06 Other project", link_type="is_blocked_by"),
        ]

    def model(self, issue: Dict[str, JsonValue]) -> GitLabIssue:
        return GitLabIssue.model_validate(issue, extra="ignore")

    def read(
        self,
        issue: Dict[str, JsonValue],
        links: List[GitLabIssueLink],
        mapping: Optional[ColumnMapping],
    ) -> Optional[BoardItem]:
        return GitLabIssueReader(mapping).read(self.model(issue), links)

    def test_the_reader_keeps_its_mapping_and_logger(self, mapping: ColumnMapping) -> None:
        logger = logging.getLogger("test-reader")
        reader = GitLabIssueReader(mapping, logger)
        assert reader.mapping == mapping
        assert reader.logger is logger

    def test_the_reader_has_gitlab_s_own_constants(self) -> None:
        assert GitLabIssueReader.OPEN_COLUMN == "Open"
        assert GitLabIssueReader.CLOSED_COLUMN == "Closed"
        assert GitLabIssueReader.SCOPE_SEPARATOR == "::"

    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("P4 Git hosts", "P4"),
            ("P4: Git hosts", "P4"),
            ("E4.3 Project management", "E4.3"),
            ("T4.11 GitLab adapter", "T4.11"),
            ("T4.11: GitLab adapter", "T4.11"),
            ("T4.11", "T4.11"),
            ("T4.111 Not eleven", "T4.111"),
            ("T4.11x", None),
            ("A bug", None),
            ("Fix T4.11", None),
        ],
    )
    def test_the_roadmap_id_opens_the_title(self, title: str, expected: Optional[str]) -> None:
        assert GitLabIssueReader().roadmap_id(title) == expected

    @pytest.mark.parametrize(
        ("roadmap_id", "kind"),
        [("P4", BoardItemKind.PHASE), ("E4.3", BoardItemKind.EPIC), ("T4.11", BoardItemKind.TICKET)],
    )
    def test_the_kind_follows_the_first_letter(self, roadmap_id: str, kind: BoardItemKind) -> None:
        assert GitLabIssueReader().kind_of(roadmap_id) == kind

    def test_a_full_issue_becomes_a_board_item(
        self, issue: Dict[str, JsonValue], links: List[GitLabIssueLink], mapping: ColumnMapping
    ) -> None:
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.roadmap_id == "T4.11"
        assert item.kind == BoardItemKind.TICKET
        assert item.title == "T4.11 GitLab adapter"
        assert item.tool_id == "15"
        assert item.url == "https://gitlab.com/demo/repo/-/issues/15"
        assert item.parent == "E4.3"
        assert item.blocked_by == ["T4.10", "T4.08"]
        assert item.column == TicketState.PLANNED
        assert item.closed is False
        assert item.assignee == ToolAccount(id="ada", display_name="Ada Lovelace")
        assert item.milestone == "Sprint 4"
        assert item.pull_request is None
        assert item.labels == ["backend", "status::Planned"]

    @pytest.mark.parametrize("key", ["iid", "title"])
    @pytest.mark.parametrize("value", [None, "15", 1.5, True])
    def test_an_issue_with_no_int_iid_or_title_is_refused_by_its_model(
        self, issue: Dict[str, JsonValue], key: str, value: JsonValue
    ) -> None:
        if key == "title" and value in ("15", 1.5, True):
            value = 12
        issue[key] = value
        with pytest.raises(SEInvalidModelException):
            self.model(issue)

    def test_an_issue_without_the_iid_key_is_refused_by_its_model(self, issue: Dict[str, JsonValue]) -> None:
        del issue["iid"]
        with pytest.raises(ValidationError):
            self.model(issue)

    @pytest.mark.parametrize("title", ["A bug", "T4.111x", "Fix T4.11"])
    def test_an_issue_with_no_roadmap_id_is_no_item_and_logs(
        self,
        issue: Dict[str, JsonValue],
        links: List[GitLabIssueLink],
        mapping: ColumnMapping,
        caplog: pytest.LogCaptureFixture,
        title: str,
    ) -> None:
        issue["title"] = title
        with caplog.at_level(logging.DEBUG):
            assert self.read(issue, links, mapping) is None
        assert caplog.records

    def test_an_issue_with_a_fingerprint_marker_is_no_item(
        self, issue: Dict[str, JsonValue], links: List[GitLabIssueLink], mapping: ColumnMapping
    ) -> None:
        issue["description"] = f"Filed by the engine.\n{self.FINGERPRINT}\nMore."
        assert self.read(issue, links, mapping) is None

    @pytest.mark.parametrize(
        ("description", "expected"),
        [
            ("Body.\n<!-- hscaffold-fingerprint: abc123 -->\nMore.", "abc123"),
            ("<!-- hscaffold-fingerprint: abc123 -->", "abc123"),
            ("Body mentioning <!-- hscaffold-fingerprint: abc123 --> inline.", None),
            ("Body.", None),
            ("", None),
            (None, None),
        ],
    )
    def test_the_fingerprint_is_a_whole_line_of_the_description(
        self, issue: Dict[str, JsonValue], description: Optional[str], expected: Optional[str]
    ) -> None:
        issue["description"] = description
        assert GitLabIssueReader().fingerprint_of(self.model(issue)) == expected

    def test_an_issue_without_a_description_has_no_fingerprint(self, issue: Dict[str, JsonValue]) -> None:
        del issue["description"]
        assert GitLabIssueReader().fingerprint_of(self.model(issue)) is None

    def test_missing_optional_keys_give_the_defaults(self, mapping: ColumnMapping) -> None:
        minimal: Dict[str, JsonValue] = {
            "id": 101,
            "iid": 1,
            "project_id": 3,
            "title": "T1.01 Minimal",
            "state": "opened",
            "web_url": "https://gitlab.com/demo/repo/-/issues/1",
        }
        item = self.read(minimal, [], mapping)
        assert item is not None
        assert item.url == "https://gitlab.com/demo/repo/-/issues/1"
        assert item.column == TicketState.BACKLOG
        assert item.closed is False
        assert item.assignee is None
        assert item.parent is None
        assert item.blocked_by == []
        assert item.labels == []
        assert item.milestone is None

    @pytest.mark.parametrize(
        ("labels", "expected"),
        [
            (["Ready"], TicketState.READY),
            (["backend", "In review"], TicketState.IN_REVIEW),
            (["status::Running"], TicketState.RUNNING),
            (["status::Planned", "Ready"], TicketState.READY),
            (["backend"], TicketState.BACKLOG),
            ([], TicketState.BACKLOG),
            (["Closed"], TicketState.BACKLOG),
        ],
    )
    def test_an_open_issue_is_in_the_column_of_its_label_else_open(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping, labels: List[str], expected: TicketState
    ) -> None:
        issue["labels"] = list(labels)
        assert GitLabIssueReader(mapping).column_of(self.model(issue)) == expected

    @pytest.mark.parametrize("labels", [[], ["Ready"], ["status::Running"], ["Done"]])
    def test_a_closed_issue_is_done_whatever_its_labels(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping, labels: List[str]
    ) -> None:
        issue["state"] = "closed"
        issue["labels"] = list(labels)
        assert GitLabIssueReader(mapping).column_of(self.model(issue)) == TicketState.DONE

    def test_a_closed_issue_is_read_as_closed_and_done(
        self, issue: Dict[str, JsonValue], links: List[GitLabIssueLink], mapping: ColumnMapping
    ) -> None:
        issue["state"] = "closed"
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.closed is True
        assert item.column == TicketState.DONE

    def test_the_column_is_none_without_a_mapping(self, issue: Dict[str, JsonValue]) -> None:
        assert GitLabIssueReader().column_of(self.model(issue)) is None
        issue["state"] = "closed"
        assert GitLabIssueReader().column_of(self.model(issue)) is None

    def test_an_open_issue_is_in_no_column_when_the_mapping_has_no_open_column(
        self, issue: Dict[str, JsonValue]
    ) -> None:
        mapping = ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="Review", done="Done"
        )
        issue["labels"] = ["backend"]
        assert GitLabIssueReader(mapping).column_of(self.model(issue)) is None

    def test_an_issue_read_without_a_mapping_has_no_column(
        self, issue: Dict[str, JsonValue], links: List[GitLabIssueLink]
    ) -> None:
        item = self.read(issue, links, None)
        assert item is not None
        assert item.column is None

    def test_the_parent_is_the_roadmap_id_of_the_epic_s_title(
        self, issue: Dict[str, JsonValue], links: List[GitLabIssueLink], mapping: ColumnMapping
    ) -> None:
        links.append(GitLabIssueLink(iid=30, project_id=3, title="P4 Git hosts", link_type="relates_to"))
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.parent == "E4.3"

    @pytest.mark.parametrize("epic", [None, {"id": 43, "iid": 3, "title": "Plain epic"}])
    def test_a_ticket_without_a_usable_epic_takes_the_first_higher_related_issue(
        self,
        issue: Dict[str, JsonValue],
        links: List[GitLabIssueLink],
        mapping: ColumnMapping,
        epic: Optional[Dict[str, JsonValue]],
    ) -> None:
        issue["epic"] = epic
        links.insert(0, GitLabIssueLink(iid=30, project_id=3, title="T4.05 Same kind", link_type="relates_to"))
        links.insert(1, GitLabIssueLink(iid=31, project_id=3, title="E4.2 Epic", link_type="relates_to"))
        links.insert(2, GitLabIssueLink(iid=32, project_id=3, title="P4 Phase", link_type="relates_to"))
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.parent == "E4.2"

    def test_an_epic_takes_a_related_phase_as_parent_never_an_epic(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["title"] = "E4.3 Project management"
        issue["epic"] = None
        links: List[GitLabIssueLink] = [
            GitLabIssueLink(iid=30, project_id=3, title="E4.2 Other epic", link_type="relates_to"),
            GitLabIssueLink(iid=31, project_id=3, title="T4.01 A ticket", link_type="relates_to"),
            GitLabIssueLink(iid=32, project_id=3, title="P4 Phase", link_type="relates_to"),
        ]
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.kind == BoardItemKind.EPIC
        assert item.parent == "P4"

    def test_a_ticket_with_only_same_kind_related_issues_has_no_parent(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["epic"] = None
        links: List[GitLabIssueLink] = [
            GitLabIssueLink(iid=30, project_id=3, title="T4.05 Same kind", link_type="relates_to"),
        ]
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.parent is None

    def test_a_related_issue_of_a_higher_kind_in_another_project_is_not_a_parent(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["epic"] = None
        links: List[GitLabIssueLink] = [
            GitLabIssueLink(iid=30, project_id=9, title="P4 Phase", link_type="relates_to"),
        ]
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.parent is None

    def test_only_the_is_blocked_by_links_block_the_issue_in_order(
        self, issue: Dict[str, JsonValue], links: List[GitLabIssueLink], mapping: ColumnMapping
    ) -> None:
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.blocked_by == ["T4.10", "T4.08"]

    def test_a_linked_issue_of_another_project_is_ignored(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        links: List[GitLabIssueLink] = [
            GitLabIssueLink(iid=24, project_id=9, title="T4.06 Other project", link_type="is_blocked_by"),
        ]
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.blocked_by == []

    def test_a_blocking_link_with_no_roadmap_id_is_left_out(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        links: List[GitLabIssueLink] = [
            GitLabIssueLink(iid=24, project_id=3, title="A plain issue", link_type="is_blocked_by"),
            GitLabIssueLink(iid=25, project_id=3, title="T4.10 Jira adapter", link_type="is_blocked_by"),
        ]
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.blocked_by == ["T4.10"]

    def test_the_assignee_is_the_first_one_with_its_username_as_id(self) -> None:
        user = GitLabUser(id=1, username="ada", name="Ada Lovelace")
        assert GitLabIssueReader().account_of(user) == ToolAccount(id="ada", display_name="Ada Lovelace")

    @pytest.mark.parametrize(
        "user", [{"username": "ada"}, {"username": "ada", "name": None}, {"username": "ada", "name": ""}]
    )
    def test_an_account_with_no_name_shows_its_username(self, user: Dict[str, JsonValue]) -> None:
        model = GitLabUser.model_validate({"id": 1, **user})
        assert GitLabIssueReader().account_of(model) == ToolAccount(id="ada", display_name="ada")

    @pytest.mark.parametrize(
        "user", [None, {}, {"id": 1, "name": "Ada"}, {"id": 1, "username": None}, {"id": 1, "username": ""}, "ada", 4]
    )
    def test_a_user_with_no_username_is_refused_by_its_model(self, user: JsonValue) -> None:
        with pytest.raises((ValidationError, SEInvalidModelException)):
            GitLabUser.model_validate(user)

    def test_an_issue_with_no_assignee_has_none(
        self, issue: Dict[str, JsonValue], links: List[GitLabIssueLink], mapping: ColumnMapping
    ) -> None:
        issue["assignees"] = []
        item = self.read(issue, links, mapping)
        assert item is not None
        assert item.assignee is None

    def test_the_stale_columns_are_the_other_mapped_columns_and_the_scope_labels(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["labels"] = ["backend", "status::Running", "Ready", "status::Custom", "area::api", "In review"]
        stale = GitLabIssueReader(mapping).stale_columns(self.model(issue), "status::Planned")
        assert stale == ["status::Running", "Ready", "status::Custom", "In review"]

    def test_the_stale_columns_never_hold_the_wanted_one_nor_a_label_a_person_added(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["labels"] = ["Done", "area::api", "Ready", "backend"]
        assert GitLabIssueReader(mapping).stale_columns(self.model(issue), "Ready") == ["Done"]

    def test_a_plain_column_has_no_scope_so_no_scope_labels_go(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["labels"] = ["status::Custom", "Ready"]
        assert GitLabIssueReader(mapping).stale_columns(self.model(issue), "Done") == ["Ready"]

    def test_the_scope_is_the_text_before_the_last_separator(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["labels"] = ["a::b::x", "a::y", "a::b::z"]
        assert GitLabIssueReader(mapping).stale_columns(self.model(issue), "a::b::w") == ["a::b::x", "a::b::z"]

    def test_the_stale_columns_are_empty_without_labels(
        self, issue: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        issue["labels"] = []
        assert GitLabIssueReader(mapping).stale_columns(self.model(issue), "Ready") == []

    def test_the_reader_logs_what_it_reads(
        self,
        issue: Dict[str, JsonValue],
        links: List[GitLabIssueLink],
        mapping: ColumnMapping,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            self.read(issue, links, mapping)
        assert caplog.records
