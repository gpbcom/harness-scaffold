from __future__ import annotations

import asyncio
import json
from base64 import b64encode
from typing import Callable, ClassVar, Dict, List, Optional, Tuple, Union
from urllib.request import Request, urlopen

import pytest
from pydantic import JsonValue

from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.jira.jira import JiraAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.jira.api.server import RecordedJiraApi


class TestJiraBoard:
    DOCUMENTS: ClassVar[List[Tuple[str, Dict[str, JsonValue]]]] = [
        ("  \n\n  ", {"type": "doc", "version": 1, "content": []}),
        (
            "  First one.  \n\n\nSecond one.\n",
            {
                "type": "doc",
                "version": 1,
                "content": [
                    {"type": "paragraph", "content": [{"type": "text", "text": "First one."}]},
                    {"type": "paragraph", "content": [{"type": "text", "text": "Second one."}]},
                ],
            },
        ),
    ]

    def _sent(self, api: RecordedJiraApi, method: str, suffix: str) -> List[JsonValue]:
        return [body for verb, path, body in api.requests if verb == method and path.split("?")[0].endswith(suffix)]

    def _document(self, text: str) -> Dict[str, JsonValue]:
        return {
            "type": "doc",
            "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": text}]}],
        }

    def _adapter(
        self,
        api: RecordedJiraApi,
        mapping: ColumnMapping,
        environment: Dict[str, str],
        site: Optional[str] = "recorded",
        project: Optional[str] = RecordedJiraApi.KEY,
    ) -> JiraAdapter:
        return JiraAdapter(
            project=ProjectManagementConfig(
                tool=ProjectManagementTool.JIRA,
                site=api.site if site == "recorded" else site,
                project=project,
            ),
            mapping=mapping,
            credentials=CredentialStore(environment=environment, masks=[]),
        )

    def _item(self, result: Union[BoardItem, Degradation]) -> BoardItem:
        assert isinstance(result, BoardItem)
        return result

    def _create(
        self,
        adapter: JiraAdapter,
        kind: BoardItemKind,
        roadmap_id: str,
        milestone: Optional[str] = None,
    ) -> BoardItem:
        return self._item(
            asyncio.run(adapter.create_item(kind, roadmap_id, "A title", "A body", ["hscaffold"], milestone))
        )

    def _posts(self, api: RecordedJiraApi, suffix: str) -> int:
        return sum(1 for method, path, _ in api.requests if method == "POST" and path.split("?")[0].endswith(suffix))

    def _fields(self, api: RecordedJiraApi, key: str) -> Dict[str, JsonValue]:
        fields = api.issues[key]["fields"]
        assert isinstance(fields, dict)
        return fields

    def _type_id(self, api: RecordedJiraApi, key: str) -> str:
        issue_type = self._fields(api, key)["issuetype"]
        assert isinstance(issue_type, dict)
        type_id = issue_type["id"]
        assert isinstance(type_id, str)
        return type_id

    def _labels(self, api: RecordedJiraApi, key: str) -> List[JsonValue]:
        labels = self._fields(api, key)["labels"]
        assert isinstance(labels, list)
        return labels

    def _post_foreign_issue(self, api: RecordedJiraApi, summary: str) -> None:
        token = b64encode(api.credential().encode("utf-8")).decode("ascii")
        body = {
            "fields": {
                "project": {"key": RecordedJiraApi.KEY},
                "issuetype": {"id": "10003"},
                "summary": summary,
                "labels": [],
            }
        }
        request = Request(
            api.site + "/rest/api/3/issue",
            data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": "Basic " + token, "Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=10) as response:
            assert response.status == 201

    @pytest.mark.parametrize(
        ("kind", "roadmap_id", "type_id"),
        [
            (BoardItemKind.PHASE, "P4", "10001"),
            (BoardItemKind.EPIC, "E4.1", "10002"),
            (BoardItemKind.TICKET, "T4.10", "10003"),
        ],
    )
    def test_an_item_becomes_one_issue_of_its_type_titled_with_its_roadmap_id(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        kind: BoardItemKind,
        roadmap_id: str,
        type_id: str,
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        item = self._create(adapter, kind, roadmap_id)
        assert item.roadmap_id == roadmap_id
        assert item.kind == kind
        assert item.tool_id is not None
        assert self._type_id(jira_api, item.tool_id) == type_id
        assert self._fields(jira_api, item.tool_id)["summary"] == f"{roadmap_id} A title"
        assert len(jira_api.issues) == 1

    @pytest.mark.parametrize(
        ("kind", "roadmap_id"),
        [(BoardItemKind.PHASE, "P4"), (BoardItemKind.EPIC, "E4.1"), (BoardItemKind.TICKET, "T4.10")],
    )
    def test_creating_an_item_again_returns_the_same_issue_without_a_second_post(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        kind: BoardItemKind,
        roadmap_id: str,
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        first = self._create(adapter, kind, roadmap_id)
        second = self._create(adapter, kind, roadmap_id)
        assert second.tool_id == first.tool_id
        assert self._posts(jira_api, "/issue") == 1
        assert len(jira_api.issues) == 1

    def test_a_phase_without_an_initiative_type_becomes_a_version_and_a_label(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(initiative=False)
        adapter = self._adapter(api, jira_mapping, jira_environment)
        result = asyncio.run(adapter.create_item(BoardItemKind.PHASE, "P4", "A title", "A body", [], None))
        assert isinstance(result, Degradation)
        assert result.adapter == "jira"
        assert result.operation == "create_item"
        assert "P4 A title" in result.instead
        assert "label" in result.instead
        assert RecordedJiraApi.KEY in result.reason
        assert [version["name"] for version in api.versions] == ["P4 A title"]
        assert api.issues == {}
        assert self._posts(api, "/issue") == 0

    def test_a_milestone_creates_the_version_once_and_sets_the_fix_version(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        first = self._create(adapter, BoardItemKind.EPIC, "E4.1", milestone="P4 Phase")
        second = self._create(adapter, BoardItemKind.TICKET, "T4.10", milestone="P4 Phase")
        assert [version["name"] for version in jira_api.versions] == ["P4 Phase"]
        assert first.milestone == "P4 Phase"
        assert second.milestone == "P4 Phase"
        assert first.tool_id is not None
        assert self._fields(jira_api, first.tool_id)["fixVersions"] != []
        assert self._item(asyncio.run(adapter.read_item(first.tool_id))).milestone == "P4 Phase"

    @pytest.mark.parametrize(("body", "document"), DOCUMENTS, ids=["blank body", "two paragraphs"])
    def test_creating_an_item_posts_its_whole_body_with_a_document_of_the_paragraphs(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        body: str,
        document: Dict[str, JsonValue],
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T4.10", "A title", body, ["hscaffold", "engine"], None))
        assert self._sent(jira_api, "POST", "/issue") == [
            {
                "fields": {
                    "project": {"key": RecordedJiraApi.KEY},
                    "issuetype": {"id": "10003"},
                    "summary": "T4.10 A title",
                    "description": document,
                    "labels": ["hscaffold", "engine"],
                }
            }
        ]

    def test_creating_an_item_with_a_milestone_posts_its_fix_version(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        self._create(adapter, BoardItemKind.TICKET, "T4.10", milestone="P4 Phase")
        assert self._sent(jira_api, "POST", "/issue") == [
            {
                "fields": {
                    "project": {"key": RecordedJiraApi.KEY},
                    "issuetype": {"id": "10003"},
                    "summary": "T4.10 A title",
                    "description": self._document("A body"),
                    "labels": ["hscaffold"],
                    "fixVersions": [{"name": "P4 Phase"}],
                }
            }
        ]

    @pytest.mark.parametrize(("body", "document"), DOCUMENTS, ids=["blank body", "two paragraphs"])
    def test_updating_an_item_puts_the_summary_the_document_and_the_labels(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        body: str,
        document: Dict[str, JsonValue],
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        ticket = self._create(adapter, BoardItemKind.TICKET, "T4.10")
        assert ticket.tool_id is not None
        asyncio.run(adapter.update_item(ticket.tool_id, "A new title", body, ["new"]))
        assert self._sent(jira_api, "PUT", f"/issue/{ticket.tool_id}") == [
            {"fields": {"summary": "T4.10 A new title", "description": document, "labels": ["new", "hscaffold"]}}
        ]

    @pytest.mark.parametrize(("body", "document"), DOCUMENTS, ids=["blank body", "two paragraphs"])
    def test_filing_an_issue_posts_its_whole_body_without_a_fix_version(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        body: str,
        document: Dict[str, JsonValue],
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        asyncio.run(adapter.file_issue("A bug", body, ["bug"], "abc123", FiledIssueKind.BUG))
        assert self._sent(jira_api, "POST", "/issue") == [
            {
                "fields": {
                    "project": {"key": RecordedJiraApi.KEY},
                    "issuetype": {"id": "10004"},
                    "summary": "A bug",
                    "description": document,
                    "labels": ["bug", "hscaffold-fingerprint-abc123"],
                }
            }
        ]

    def test_linking_a_parent_reads_back_the_roadmap_id_of_the_epic(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        epic = self._create(adapter, BoardItemKind.EPIC, "E4.1")
        ticket = self._create(adapter, BoardItemKind.TICKET, "T4.10")
        assert epic.tool_id is not None
        assert ticket.tool_id is not None
        link = asyncio.run(adapter.link(LinkKind.PARENT, ticket.tool_id, epic.tool_id))
        assert link == ItemLink(
            kind=LinkKind.PARENT, from_id=ticket.tool_id, to_id=epic.tool_id, tool_link="parent", exact=True
        )
        assert self._item(asyncio.run(adapter.read_item(ticket.tool_id))).parent == "E4.1"

    def test_linking_blocked_by_posts_a_blocks_link_and_reads_back_the_blocker(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        blocker = self._create(adapter, BoardItemKind.TICKET, "T4.09")
        blocked = self._create(adapter, BoardItemKind.TICKET, "T4.10")
        assert blocker.tool_id is not None
        assert blocked.tool_id is not None
        link = asyncio.run(adapter.link(LinkKind.BLOCKED_BY, blocked.tool_id, blocker.tool_id))
        assert isinstance(link, ItemLink)
        assert link.kind == LinkKind.BLOCKED_BY
        assert link.tool_link == "is blocked by"
        assert link.exact is True
        assert jira_api.links == [
            {
                "type": {"name": "Blocks"},
                "inwardIssue": {"key": blocker.tool_id},
                "outwardIssue": {"key": blocked.tool_id},
            }
        ]
        assert self._item(asyncio.run(adapter.read_item(blocked.tool_id))).blocked_by == ["T4.09"]

    def test_a_refused_parent_becomes_an_inexact_relates_link(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(refuse_parent=True)
        adapter = self._adapter(api, jira_mapping, jira_environment)
        epic = self._create(adapter, BoardItemKind.EPIC, "E4.1")
        ticket = self._create(adapter, BoardItemKind.TICKET, "T4.10")
        assert epic.tool_id is not None
        assert ticket.tool_id is not None
        link = asyncio.run(adapter.link(LinkKind.PARENT, ticket.tool_id, epic.tool_id))
        assert isinstance(link, ItemLink)
        assert link.exact is False
        assert link.tool_link == "relates to"
        assert [posted["type"] for posted in api.links] == [{"name": "Relates"}]

    def test_updating_an_item_keeps_a_label_a_person_added_and_the_assignee(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        ticket = self._create(adapter, BoardItemKind.TICKET, "T4.10")
        assert ticket.tool_id is not None
        account = asyncio.run(adapter.find_account("Account A"))
        assert account is not None
        asyncio.run(adapter.assign(ticket.tool_id, account))
        self._labels(jira_api, ticket.tool_id).append("added-by-a-person")
        updated = self._item(
            asyncio.run(adapter.update_item(ticket.tool_id, "A new title", "A new body", ["hscaffold", "new"]))
        )
        assert updated.title == "T4.10 A new title"
        assert updated.roadmap_id == "T4.10"
        assert set(updated.labels) == {"hscaffold", "new", "added-by-a-person"}
        assert updated.assignee is not None
        assert updated.assignee.id == account.id

    def test_listing_items_pages_through_every_page_and_leaves_out_an_issue_without_a_roadmap_id(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(page_size=2)
        adapter = self._adapter(api, jira_mapping, jira_environment)
        for number in (1, 2, 3, 4):
            self._create(adapter, BoardItemKind.TICKET, f"T4.{number:02d}")
        self._post_foreign_issue(api, "No roadmap identifier here")
        assert len(api.issues) == 5
        listed = asyncio.run(adapter.list_items())
        assert sorted(item.roadmap_id for item in listed) == ["T4.01", "T4.02", "T4.03", "T4.04"]
        searches = [path for method, path, _ in api.requests if "/search/jql" in path]
        assert len(searches) >= 3

    def test_filing_an_issue_twice_with_one_fingerprint_gives_one_labelled_bug(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        first = asyncio.run(adapter.file_issue("A bug", "Its body", ["bug"], "abc123", FiledIssueKind.BUG))
        second = asyncio.run(adapter.file_issue("A bug", "Its body", ["bug"], "abc123", FiledIssueKind.BUG))
        assert not isinstance(first, Degradation)
        assert not isinstance(second, Degradation)
        assert second.tool_id == first.tool_id
        assert first.fingerprint == "abc123"
        assert first.kind == FiledIssueKind.BUG
        assert first.url == f"{jira_api.site}/browse/{first.tool_id}"
        assert len(jira_api.issues) == 1
        assert self._type_id(jira_api, first.tool_id) == "10004"
        assert "hscaffold-fingerprint-abc123" in self._labels(jira_api, first.tool_id)

    def test_ensuring_a_milestone_twice_creates_one_version(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        asyncio.run(adapter.ensure_milestone("P4 Phase"))
        asyncio.run(adapter.ensure_milestone("P4 Phase"))
        assert self._posts(jira_api, "/version") == 1
        assert [version["name"] for version in jira_api.versions] == ["P4 Phase"]

    def test_closing_a_milestone_releases_its_version(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        asyncio.run(adapter.ensure_milestone("P4 Phase"))
        asyncio.run(adapter.close_milestone("P4 Phase"))
        assert [version["released"] for version in jira_api.versions] == [True]

    def test_closing_an_unknown_milestone_is_refused(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(adapter.close_milestone("No such milestone"))

    def test_ensuring_labels_makes_no_request(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        asyncio.run(adapter.ensure_labels(["one", "two"]))
        assert jira_api.requests == []

    def test_removing_a_label_removes_it_from_the_issue(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        ticket = self._create(adapter, BoardItemKind.TICKET, "T4.10")
        assert ticket.tool_id is not None
        assert "hscaffold" in self._labels(jira_api, ticket.tool_id)
        asyncio.run(adapter.remove_label(ticket.tool_id, "hscaffold"))
        assert "hscaffold" not in self._labels(jira_api, ticket.tool_id)

    def test_finding_an_account_by_its_handle(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        account = asyncio.run(adapter.find_account("Account A"))
        assert isinstance(account, ToolAccount)
        assert account.display_name == "Account A"
        assert account.handle == "Account A"

    def test_finding_an_unknown_account_gives_none(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        assert asyncio.run(adapter.find_account("nobody")) is None

    def test_a_second_account_cannot_take_an_assigned_issue_and_an_unassign_frees_it(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        ticket = self._create(adapter, BoardItemKind.TICKET, "T4.10")
        assert ticket.tool_id is not None
        account_a = asyncio.run(adapter.find_account("Account A"))
        account_b = asyncio.run(adapter.find_account("Account B"))
        assert account_a is not None
        assert account_b is not None
        assigned = self._item(asyncio.run(adapter.assign(ticket.tool_id, account_a)))
        assert assigned.assignee is not None
        assert assigned.assignee.id == account_a.id
        with pytest.raises(SEProjectToolClaimedError) as raised:
            asyncio.run(adapter.assign(ticket.tool_id, account_b))
        assert "Account A" in str(raised.value)
        asyncio.run(adapter.unassign(ticket.tool_id))
        assert self._item(asyncio.run(adapter.read_item(ticket.tool_id))).assignee is None
        taken = self._item(asyncio.run(adapter.assign(ticket.tool_id, account_b)))
        assert taken.assignee is not None
        assert taken.assignee.id == account_b.id

    def test_the_project_is_read_with_its_id_name_and_address(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        assert asyncio.run(adapter.ensure_project()) == ProjectBoard(
            tool_id="10000", name="Harness Scaffold", url=jira_api.site + "/browse/HS"
        )

    def test_an_unknown_project_key_is_refused(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment, project="NOPE")
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(adapter.ensure_project())

    def test_the_board_url_is_the_browse_address_of_the_project(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        assert adapter.board_url() == jira_api.site + "/browse/HS"
        assert jira_api.requests == []

    @pytest.mark.parametrize(("site", "project"), [(None, "HS"), ("recorded", None)])
    def test_the_board_url_is_none_without_a_site_or_a_project(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        site: Optional[str],
        project: Optional[str],
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment, site=site, project=project)
        assert adapter.board_url() is None

    @pytest.mark.parametrize(("site", "project"), [(None, "HS"), ("recorded", None)])
    def test_an_unset_site_or_project_is_refused(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        site: Optional[str],
        project: Optional[str],
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment, site=site, project=project)
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(adapter.ensure_project())
        assert jira_api.requests == []
