from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict, List, Optional, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from tests.contract.pm.gitlab.fake.server import GitLabStandIn


class TestGitLabBoard:
    ISSUES = "/projects/acme/tools/demo/issues"
    MILESTONES = "/projects/acme/tools/demo/milestones"
    LABELS = "/projects/acme/tools/demo/labels"
    CREATING = ("/issues", "/labels", "/milestones", "/epics", "/boards", "/lists")
    PHASES = [("P1", "Phase one"), ("P2", "Phase two")]
    EPICS = [("E1.1", "P1"), ("E1.2", "P1"), ("E2.1", "P2")]
    TICKETS = [
        ("T1.01", "E1.1"),
        ("T1.02", "E1.1"),
        ("T1.03", "E1.2"),
        ("T1.04", "E1.2"),
        ("T2.01", "E2.1"),
        ("T2.02", "E2.1"),
    ]
    LISTS = {
        "column_mapping": ["Open", "Backlog", "Ready", "Planned", "Running", "In review", "Done", "Closed"],
        "scoped_mapping": [
            "Open",
            "status::ready",
            "status::planned",
            "status::running",
            "status::in-review",
            "Closed",
        ],
    }

    def _item(self, value: Union[BoardItem, Degradation]) -> BoardItem:
        assert isinstance(value, BoardItem)
        return value

    def _columns(self, adapter: GitLabIssueAdapter) -> List[str]:
        columns = asyncio.run(adapter.columns())
        assert isinstance(columns, list)
        return columns

    def _board(self, adapter: GitLabIssueAdapter) -> ProjectBoard:
        board = asyncio.run(adapter.ensure_project())
        assert isinstance(board, ProjectBoard)
        return board

    def _bodies(self, stand_in: GitLabStandIn, method: str, path: str) -> List[Dict[str, JsonValue]]:
        return stand_in.bodies(method, path)

    def _another(
        self, adapter: GitLabIssueAdapter, project: ProjectManagementConfig, mapping: ColumnMapping
    ) -> GitLabIssueAdapter:
        return GitLabIssueAdapter(project=project, mapping=mapping, client=adapter.client)

    def _build(self, adapter: GitLabIssueAdapter) -> None:
        self._board(adapter)
        asyncio.run(adapter.ensure_labels(["roadmap", "phase"]))
        ids: Dict[str, str] = {}
        for roadmap_id, title in self.PHASES:
            asyncio.run(adapter.ensure_milestone(title))
            ids[roadmap_id] = self._create(adapter, BoardItemKind.PHASE, roadmap_id, title, title)
        for roadmap_id, parent in self.EPICS:
            milestone = dict(self.PHASES)[parent]
            ids[roadmap_id] = self._create(adapter, BoardItemKind.EPIC, roadmap_id, "Epic " + roadmap_id, milestone)
            asyncio.run(adapter.link(LinkKind.PARENT, ids[roadmap_id], ids[parent]))
        epic_phase = dict(self.EPICS)
        for roadmap_id, parent in self.TICKETS:
            milestone = dict(self.PHASES)[epic_phase[parent]]
            ids[roadmap_id] = self._create(adapter, BoardItemKind.TICKET, roadmap_id, "Ticket " + roadmap_id, milestone)
            asyncio.run(adapter.link(LinkKind.PARENT, ids[roadmap_id], ids[parent]))

    def _create(
        self, adapter: GitLabIssueAdapter, kind: BoardItemKind, roadmap_id: str, title: str, milestone: str
    ) -> str:
        item = self._item(
            asyncio.run(
                adapter.create_item(
                    kind=kind, roadmap_id=roadmap_id, title=title, body="Body.", labels=["roadmap"], milestone=milestone
                )
            )
        )
        assert item.tool_id is not None
        return item.tool_id

    def _creations(self, stand_in: GitLabStandIn, since: int) -> List[str]:
        return [
            str(request["path"])
            for request in stand_in.requests[since:]
            if request["method"] == "POST" and str(request["path"]).endswith(self.CREATING)
        ]

    @pytest.mark.parametrize("mapping_name", ["column_mapping", "scoped_mapping"])
    def test_a_roadmap_creates_its_issues_milestones_labels_parents_and_board(
        self,
        request: pytest.FixtureRequest,
        gitlab_adapter: GitLabIssueAdapter,
        gitlab_project: ProjectManagementConfig,
        gitlab_stand_in: GitLabStandIn,
        mapping_name: str,
    ) -> None:
        gitlab_stand_in.without_boards()
        mapping: ColumnMapping = request.getfixturevalue(mapping_name)
        adapter = self._another(gitlab_adapter, gitlab_project, mapping)

        self._build(adapter)

        assert gitlab_stand_in.count("POST", self.ISSUES) == 11
        assert len(self._bodies(gitlab_stand_in, "POST", self.MILESTONES)) == 2
        labels = [body["name"] for body in self._bodies(gitlab_stand_in, "POST", self.LABELS)]
        assert "roadmap" in labels
        assert "phase" in labels
        listed = {item.roadmap_id: item for item in asyncio.run(adapter.list_items())}
        assert len(listed) == 11
        for roadmap_id, parent in self.TICKETS + self.EPICS:
            assert listed[roadmap_id].parent == parent
        assert self._columns(adapter) == self.LISTS[mapping_name]

    def test_the_same_run_again_with_a_new_adapter_creates_nothing(
        self,
        gitlab_adapter: GitLabIssueAdapter,
        gitlab_project: ProjectManagementConfig,
        column_mapping: ColumnMapping,
        gitlab_stand_in: GitLabStandIn,
    ) -> None:
        gitlab_stand_in.without_boards()
        self._build(gitlab_adapter)
        sent = len(gitlab_stand_in.requests)

        self._build(self._another(gitlab_adapter, gitlab_project, column_mapping))

        assert self._creations(gitlab_stand_in, sent) == []

    def test_the_project_gives_its_board_and_its_address(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        board = self._board(gitlab_adapter)
        assert board.name == "Roadmap"
        assert board.tool_id == "9"
        assert board.url is not None
        assert "acme/tools/demo" in board.url
        assert gitlab_adapter.board_url() == board.url
        assert gitlab_stand_in.count("POST", "/projects/acme/tools/demo/boards") == 0

    def test_a_project_gitlab_does_not_have_is_refused(
        self, gitlab_adapter: GitLabIssueAdapter, column_mapping: ColumnMapping
    ) -> None:
        project = ProjectManagementConfig.model_validate({"tool": "gitlab", "project": "nowhere/at/all"})
        adapter = GitLabIssueAdapter(project=project, mapping=column_mapping, client=gitlab_adapter.client)
        with pytest.raises(SEProjectToolRefusedError, match="nowhere/at/all"):
            asyncio.run(adapter.ensure_project())

    def test_the_columns_are_open_the_lists_and_closed(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        assert self._columns(gitlab_adapter) == self.LISTS["column_mapping"]

    def test_no_state_is_missing_from_a_complete_board(
        self, gitlab_adapter: GitLabIssueAdapter, column_mapping: ColumnMapping
    ) -> None:
        assert asyncio.run(gitlab_adapter.check_columns(column_mapping)) == []

    def test_every_state_is_missing_without_boards_and_nothing_is_created(
        self, gitlab_adapter: GitLabIssueAdapter, column_mapping: ColumnMapping, gitlab_stand_in: GitLabStandIn
    ) -> None:
        gitlab_stand_in.without_boards()
        sent = len(gitlab_stand_in.requests)
        assert set(asyncio.run(gitlab_adapter.check_columns(column_mapping))) == set(TicketState)
        assert self._creations(gitlab_stand_in, sent) == []

    def test_the_board_url_is_none_without_a_project_and_makes_no_call(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        sent = len(gitlab_stand_in.requests)
        assert GitLabIssueAdapter(client=gitlab_adapter.client).board_url() is None
        assert len(gitlab_stand_in.requests) == sent

    def test_the_access_check_names_the_account_and_the_scopes(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        check = asyncio.run(gitlab_adapter.check_access())
        assert isinstance(check, AccessCheck)
        assert check.account is not None
        assert check.account.id == "harness-bot"
        assert check.account.display_name == "Harness Bot"
        assert check.needed == ["api"]
        assert "api" in check.granted

    def test_the_access_check_degrades_when_gitlab_gives_no_scopes(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        gitlab_stand_in.without_scopes()
        degradation: Optional[Union[AccessCheck, Degradation]] = asyncio.run(gitlab_adapter.check_access())
        assert isinstance(degradation, Degradation)
        assert degradation.operation == "check_access"

    def test_a_refused_token_is_unauthorised(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        gitlab_stand_in.fail_next(401)
        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(gitlab_adapter.check_access())
