from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict, Iterator, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind, PmCapability
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from tests.contract.pm.github.recording.api import RecordedGitHubApi


class TestGitHubProjectLink:
    def _create(self, adapter: GitHubProjectAdapter) -> Dict[str, str]:
        ids: Dict[str, str] = {}
        epic = asyncio.run(adapter.create_item(BoardItemKind.EPIC, "E1.1", "An epic", "Epic body.", [], None))
        first = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T1.01", "First", "First body.", ["alpha"], None))
        second = asyncio.run(
            adapter.create_item(BoardItemKind.TICKET, "T1.02", "Second", "Second body.", ["beta"], None)
        )
        for item in (epic, first, second):
            assert isinstance(item, BoardItem)
            assert item.tool_id is not None
            ids[item.roadmap_id] = item.tool_id
        return ids

    def _issue(self, api: RecordedGitHubApi, tool_id: str) -> Dict[str, JsonValue]:
        return next(issue for issue in api.issues() if issue["id"] == tool_id)

    def test_a_parent_link_sends_add_sub_issue_with_the_epic_and_the_ticket(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        ids = self._create(github_adapter)
        recorded_api.operations.clear()
        recorded_api.variables.clear()
        asyncio.run(github_adapter.link(LinkKind.PARENT, ids["T1.01"], ids["E1.1"]))
        position = recorded_api.operations.index("AddSubIssue")
        assert recorded_api.variables[position]["issueId"] == ids["E1.1"]
        assert recorded_api.variables[position]["subIssueId"] == ids["T1.01"]

    def test_a_parent_link_is_the_sub_issue_of_the_tool(self, github_adapter: GitHubProjectAdapter) -> None:
        ids = self._create(github_adapter)
        link = asyncio.run(github_adapter.link(LinkKind.PARENT, ids["T1.01"], ids["E1.1"]))
        assert link == ItemLink(
            kind=LinkKind.PARENT, from_id=ids["T1.01"], to_id=ids["E1.1"], tool_link="sub-issue", exact=True
        )

    def test_the_linked_ticket_reads_back_its_parent(self, github_adapter: GitHubProjectAdapter) -> None:
        ids = self._create(github_adapter)
        asyncio.run(github_adapter.link(LinkKind.PARENT, ids["T1.01"], ids["E1.1"]))
        item = asyncio.run(github_adapter.read_item(ids["T1.01"]))
        assert isinstance(item, BoardItem)
        assert item.parent == "E1.1"

    def _without_sub_issues(
        self, credential_store: CredentialStore, column_mapping: ColumnMapping
    ) -> Iterator[Tuple[GitHubProjectAdapter, RecordedGitHubApi]]:
        api = RecordedGitHubApi(sub_issues=False)
        api.start()
        try:
            client = GitHubApiClient(api.graphql_url, api.rest_url, store=credential_store)
            config = ProjectManagementConfig(
                tool=ProjectManagementTool.GITHUB_PROJECTS, site=api.site, project="Roadmap"
            )
            yield GitHubProjectAdapter(project=config, mapping=column_mapping, client=client), api
        finally:
            api.stop()

    @pytest.mark.parametrize("calls", [1, 2])
    def test_without_sub_issues_the_parent_link_is_a_task_list_line_written_once(
        self, calls: int, credential_store: CredentialStore, column_mapping: ColumnMapping
    ) -> None:
        for adapter, api in self._without_sub_issues(credential_store, column_mapping):
            ids = self._create(adapter)
            number = self._issue(api, ids["T1.01"])["number"]
            for _ in range(calls):
                link = asyncio.run(adapter.link(LinkKind.PARENT, ids["T1.01"], ids["E1.1"]))
            assert link == ItemLink(
                kind=LinkKind.PARENT, from_id=ids["T1.01"], to_id=ids["E1.1"], tool_link="task-list", exact=False
            )
            assert str(self._issue(api, ids["E1.1"])["body"]).count(f"- [ ] #{number} T1.01") == 1

    def test_a_blocked_by_link_is_a_mention_in_the_body(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        ids = self._create(github_adapter)
        link = asyncio.run(github_adapter.link(LinkKind.BLOCKED_BY, ids["T1.02"], ids["T1.01"]))
        assert link == ItemLink(
            kind=LinkKind.BLOCKED_BY,
            from_id=ids["T1.02"],
            to_id=ids["T1.01"],
            tool_link="blocked-by-mention",
            exact=False,
        )

    def test_a_blocked_by_mention_is_written_once_even_after_a_second_call(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        ids = self._create(github_adapter)
        number = self._issue(recorded_api, ids["T1.01"])["number"]
        asyncio.run(github_adapter.link(LinkKind.BLOCKED_BY, ids["T1.02"], ids["T1.01"]))
        asyncio.run(github_adapter.link(LinkKind.BLOCKED_BY, ids["T1.02"], ids["T1.01"]))
        body = str(self._issue(recorded_api, ids["T1.02"])["body"])
        assert body.count(f"Blocked by #{number} T1.01") == 1

    def test_the_blocked_ticket_reads_back_its_prerequisite(self, github_adapter: GitHubProjectAdapter) -> None:
        ids = self._create(github_adapter)
        asyncio.run(github_adapter.link(LinkKind.BLOCKED_BY, ids["T1.02"], ids["T1.01"]))
        item = asyncio.run(github_adapter.read_item(ids["T1.02"]))
        assert isinstance(item, BoardItem)
        assert item.blocked_by == ["T1.01"]

    def test_the_adapter_declares_parent_links_and_not_blocked_by_links(
        self, github_adapter: GitHubProjectAdapter
    ) -> None:
        capabilities = github_adapter.describe().capabilities
        assert PmCapability.PARENT_LINKS in capabilities
        assert "BLOCKED_BY_LINKS" not in {capability.name for capability in capabilities}

    @pytest.mark.parametrize(
        ("kind", "child", "target"),
        [(LinkKind.PARENT, "T1.01", "E1.1"), (LinkKind.BLOCKED_BY, "T1.02", "T1.01")],
    )
    def test_a_link_never_changes_the_assignees_or_the_labels(
        self,
        kind: LinkKind,
        child: str,
        target: str,
        github_adapter: GitHubProjectAdapter,
        recorded_api: RecordedGitHubApi,
    ) -> None:
        ids = self._create(github_adapter)
        recorded_api.seed_assignee(ids[child], "account-a")
        recorded_api.seed_assignee(ids[target], "account-b")
        before: List[Dict[str, JsonValue]] = [self._issue(recorded_api, ids[key]) for key in (child, target)]
        asyncio.run(github_adapter.link(kind, ids[child], ids[target]))
        after = [self._issue(recorded_api, ids[key]) for key in (child, target)]
        assert [(issue["assignees"], issue["labels"]) for issue in after] == [
            (issue["assignees"], issue["labels"]) for issue in before
        ]
