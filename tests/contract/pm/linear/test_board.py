from __future__ import annotations

import asyncio
from typing import List

import pytest

from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.linear.linear import LinearAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.linear.answer.issue.issue import LinearIssueAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.label.label import LinearIssueLabelCreateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.update.update import LinearIssueUpdateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.project import LinearProjectsAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.team.team import LinearTeamAnswer
from hscaffold.model.extension.adapter.pm.linear.project.project import LinearProject
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.linear.fake.server import LinearStandIn


class TestLinearBoard:
    def _item(self, adapter: LinearAdapter, kind: BoardItemKind, roadmap_id: str, milestone: str = "") -> BoardItem:
        created = asyncio.run(
            adapter.create_item(kind, roadmap_id, f"Title of {roadmap_id}", "Body.", [], milestone or None)
        )
        assert isinstance(created, BoardItem)
        return created

    def _projects(self, client: LinearGraphqlClient) -> List[LinearProject]:
        answer = asyncio.run(
            client.execute("read", "Projects", LinearGraphqlClient.PROJECTS, {"after": None}, LinearProjectsAnswer)
        )
        return answer.projects.nodes

    def _team_labels(self, client: LinearGraphqlClient) -> List[str]:
        answer = asyncio.run(client.execute("read", "Team", LinearGraphqlClient.TEAM, {"key": "ENG"}, LinearTeamAnswer))
        return [label.name for label in answer.teams.nodes[0].labels.nodes]

    @pytest.mark.parametrize(
        ("kind", "roadmap_id"),
        [(BoardItemKind.PHASE, "P4"), (BoardItemKind.EPIC, "E4.3"), (BoardItemKind.TICKET, "T4.12")],
    )
    def test_one_item_is_made_per_phase_epic_and_ticket(
        self, linear_adapter: LinearAdapter, kind: BoardItemKind, roadmap_id: str
    ) -> None:
        item = self._item(linear_adapter, kind, roadmap_id)
        assert item.kind == kind
        assert item.title.startswith(roadmap_id)
        assert item.roadmap_id == roadmap_id
        assert [listed.roadmap_id for listed in asyncio.run(linear_adapter.list_items())] == [roadmap_id]

    def test_creating_a_ticket_twice_returns_the_same_item_and_one_issue(self, linear_adapter: LinearAdapter) -> None:
        first = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12")
        second = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12")
        assert second.tool_id == first.tool_id
        assert len(asyncio.run(linear_adapter.list_items())) == 1

    def test_a_parent_link_makes_the_epic_the_parent(self, linear_adapter: LinearAdapter) -> None:
        epic = self._item(linear_adapter, BoardItemKind.EPIC, "E4.3")
        ticket = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12")
        link = asyncio.run(linear_adapter.link(LinkKind.PARENT, str(ticket.tool_id), str(epic.tool_id)))
        assert link.tool_link == "parent"  # type: ignore[union-attr]
        assert link.exact is True  # type: ignore[union-attr]
        read = asyncio.run(linear_adapter.read_item(str(ticket.tool_id)))
        assert isinstance(read, BoardItem)
        assert read.parent == "E4.3"

    def test_a_blocked_by_link_names_the_blocker(self, linear_adapter: LinearAdapter) -> None:
        blocker = self._item(linear_adapter, BoardItemKind.TICKET, "T4.08")
        ticket = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12")
        link = asyncio.run(linear_adapter.link(LinkKind.BLOCKED_BY, str(ticket.tool_id), str(blocker.tool_id)))
        assert link.tool_link == "blocks"  # type: ignore[union-attr]
        assert link.exact is True  # type: ignore[union-attr]
        read = asyncio.run(linear_adapter.read_item(str(ticket.tool_id)))
        assert isinstance(read, BoardItem)
        assert read.blocked_by == ["T4.08"]

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_a_self_link_is_not_exact_and_sends_no_request(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn, kind: LinkKind
    ) -> None:
        ticket = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12")
        before = len(linear_stand_in.requests)
        link = asyncio.run(linear_adapter.link(kind, str(ticket.tool_id), str(ticket.tool_id)))
        assert link.exact is False  # type: ignore[union-attr]
        assert len(linear_stand_in.requests) == before

    def test_an_update_keeps_a_label_a_person_added_and_the_assignee(
        self, linear_adapter: LinearAdapter, linear_client: LinearGraphqlClient
    ) -> None:
        ticket = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12")
        tool_id = str(ticket.tool_id)
        asyncio.run(linear_adapter.assign(tool_id, ToolAccount(id="account-a", display_name="Account A")))
        created = asyncio.run(
            linear_client.execute(
                "write",
                "IssueLabelCreate",
                LinearGraphqlClient.ISSUE_LABEL_CREATE,
                {"input": {"teamId": "team-eng", "name": "by-hand"}},
                LinearIssueLabelCreateAnswer,
            )
        )
        label = created.issue_label_create.issue_label
        assert label is not None
        asyncio.run(
            linear_client.execute(
                "write",
                "IssueUpdate",
                LinearGraphqlClient.ISSUE_UPDATE,
                {"id": tool_id, "input": {"labelIds": [label.id]}},
                LinearIssueUpdateAnswer,
            )
        )
        updated = asyncio.run(linear_adapter.update_item(tool_id, "T4.12 New title", "New body.", ["engine"]))
        assert isinstance(updated, BoardItem)
        assert {"by-hand", "engine"} <= set(updated.labels)
        assert updated.assignee is not None
        assert updated.assignee.id == "account-a"

    def test_a_milestone_is_a_linear_project_created_once(
        self, linear_adapter: LinearAdapter, linear_client: LinearGraphqlClient
    ) -> None:
        assert asyncio.run(linear_adapter.ensure_milestone("P4")) is None
        assert asyncio.run(linear_adapter.ensure_milestone("P4")) is None
        assert [project.name for project in self._projects(linear_client)] == ["P4"]

    def test_an_item_joins_the_project_of_its_milestone(self, linear_adapter: LinearAdapter) -> None:
        asyncio.run(linear_adapter.ensure_milestone("P4"))
        item = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12", "P4")
        assert item.milestone == "P4"

    def test_a_refused_project_becomes_a_label_and_a_degradation(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn, linear_client: LinearGraphqlClient
    ) -> None:
        linear_stand_in.refuse_projects()
        result = asyncio.run(linear_adapter.ensure_milestone("P4"))
        assert isinstance(result, Degradation)
        assert result.operation == "ensure_milestone"
        assert "P4" in self._team_labels(linear_client)

    def test_closing_a_milestone_completes_the_project(
        self, linear_adapter: LinearAdapter, linear_client: LinearGraphqlClient
    ) -> None:
        asyncio.run(linear_adapter.ensure_milestone("P4"))
        assert asyncio.run(linear_adapter.close_milestone("P4")) is None
        assert [project.state for project in self._projects(linear_client)] == ["completed"]

    def test_labels_are_created_once_and_one_can_be_removed(
        self, linear_adapter: LinearAdapter, linear_client: LinearGraphqlClient
    ) -> None:
        assert asyncio.run(linear_adapter.ensure_labels(["alpha", "beta"])) is None
        assert asyncio.run(linear_adapter.ensure_labels(["alpha"])) is None
        assert sorted(self._team_labels(linear_client)) == ["alpha", "beta"]
        created = asyncio.run(
            linear_adapter.create_item(BoardItemKind.TICKET, "T4.12", "Title", "Body.", ["alpha", "beta"], None)
        )
        assert isinstance(created, BoardItem)
        assert asyncio.run(linear_adapter.remove_label(str(created.tool_id), "alpha")) is None
        read = asyncio.run(linear_adapter.read_item(str(created.tool_id)))
        assert isinstance(read, BoardItem)
        assert read.labels == ["beta"]

    def test_filing_one_fingerprint_twice_gives_one_issue_outside_the_board(
        self, linear_adapter: LinearAdapter
    ) -> None:
        first = asyncio.run(
            linear_adapter.file_issue("Found a bug", "It breaks.", ["bug"], "abc123", FiledIssueKind.BUG)
        )
        second = asyncio.run(
            linear_adapter.file_issue("Found a bug", "It breaks.", ["bug"], "abc123", FiledIssueKind.BUG)
        )
        assert first.tool_id == second.tool_id  # type: ignore[union-attr]
        assert asyncio.run(linear_adapter.list_items()) == []
        answer = asyncio.run(
            linear_adapter.client.execute(
                "read",
                "Issue",
                LinearGraphqlClient.ISSUE,
                {"id": first.tool_id},  # type: ignore[union-attr]
                LinearIssueAnswer,
            )
        )
        assert answer.issue.description is not None
        assert "hscaffold-fingerprint: abc123" in answer.issue.description

    def test_a_project_on_the_second_page_is_found_and_not_created_again(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn
    ) -> None:
        linear_stand_in.workspace.projects.extend(
            {"id": f"project-old-{number}", "name": f"Old {number}", "state": "planned"} for number in range(100)
        )
        linear_stand_in.workspace.projects.append({"id": "project-p4", "name": "P4", "state": "planned"})
        assert asyncio.run(linear_adapter.ensure_milestone("P4")) is None
        assert asyncio.run(linear_adapter.ensure_milestone("P4")) is None
        assert len(linear_stand_in.workspace.projects) == 101
        item = self._item(linear_adapter, BoardItemKind.TICKET, "T4.12", "P4")
        assert item.milestone == "P4"

    def test_a_label_on_the_second_page_is_found_and_not_created_again(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn
    ) -> None:
        linear_stand_in.workspace.labels.extend(
            {"id": f"label-old-{number}", "name": f"old-{number}"} for number in range(100)
        )
        linear_stand_in.workspace.labels.append({"id": "label-late", "name": "late"})
        assert asyncio.run(linear_adapter.ensure_labels(["late"])) is None
        created = asyncio.run(
            linear_adapter.create_item(BoardItemKind.TICKET, "T4.12", "Title", "Body.", ["late"], None)
        )
        assert isinstance(created, BoardItem)
        assert created.labels == ["late"]
        assert len(linear_stand_in.workspace.labels) == 101

    def test_the_board_is_the_team_of_the_project(self, linear_adapter: LinearAdapter) -> None:
        board = asyncio.run(linear_adapter.ensure_project())
        assert board.tool_id == "team-eng"  # type: ignore[union-attr]
        assert board.name == "Engineering"  # type: ignore[union-attr]
        assert board.url == "https://linear.app/stand-in/team/ENG"  # type: ignore[union-attr]
        assert linear_adapter.board_url() == "https://linear.app/stand-in/team/ENG"

    def test_the_access_check_names_the_viewer_and_the_needed_permissions(self, linear_adapter: LinearAdapter) -> None:
        check = asyncio.run(linear_adapter.check_access())
        assert check.account.id == "viewer-1"  # type: ignore[union-attr]
        assert check.needed == ["read", "write"]  # type: ignore[union-attr]

    @pytest.mark.parametrize("project", [None, "NOPE"])
    def test_a_missing_or_unknown_team_key_is_refused(self, linear_client: LinearGraphqlClient, project: str) -> None:
        config = {"tool": "linear"} if project is None else {"tool": "linear", "project": project}
        adapter = LinearAdapter(project=ProjectManagementConfig.model_validate(config), client=linear_client)
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(adapter.ensure_project())
