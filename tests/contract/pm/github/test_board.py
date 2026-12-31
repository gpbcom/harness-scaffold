from __future__ import annotations

import asyncio
from typing import Dict, List, Tuple

import pytest

from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from tests.contract.pm.github.recording.api import RecordedGitHubApi

ROADMAP: List[Tuple[BoardItemKind, str, str]] = [
    (BoardItemKind.PHASE, "P1", "First phase"),
    (BoardItemKind.EPIC, "E1.1", "First epic"),
    (BoardItemKind.TICKET, "T1.01", "First ticket"),
    (BoardItemKind.TICKET, "T1.02", "Second ticket"),
]
LABELS = ["phase:p1"]
MILESTONE = "P1"


class TestGitHubProjectBoard:
    def _create_roadmap(self, adapter: GitHubProjectAdapter) -> Dict[str, BoardItem]:
        asyncio.run(adapter.ensure_labels(LABELS))
        asyncio.run(adapter.ensure_milestone(MILESTONE))
        items: Dict[str, BoardItem] = {}
        for kind, roadmap_id, title in ROADMAP:
            item = asyncio.run(
                adapter.create_item(kind, roadmap_id, title, f"Body of {roadmap_id}.", LABELS, MILESTONE)
            )
            assert isinstance(item, BoardItem)
            items[roadmap_id] = item
        return items

    def _counts(self, recorded_api: RecordedGitHubApi) -> Tuple[int, int, int, int, int]:
        items = recorded_api.projects()[0]["items"] if recorded_api.projects() else []
        assert isinstance(items, list)
        return (
            len(recorded_api.issues()),
            len(items),
            len(recorded_api.projects()),
            len(recorded_api.labels()),
            len(recorded_api.milestones()),
        )

    def test_ensure_project_creates_one_project_titled_roadmap(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        board = asyncio.run(github_adapter.ensure_project())
        assert isinstance(board, ProjectBoard)
        assert board.name == "Roadmap"
        assert board.tool_id == recorded_api.projects()[0]["id"]
        assert board.url
        assert [project["title"] for project in recorded_api.projects()] == ["Roadmap"]

    def test_ensure_project_twice_creates_none_more(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        first = asyncio.run(github_adapter.ensure_project())
        second = asyncio.run(github_adapter.ensure_project())
        assert first == second
        assert len(recorded_api.projects()) == 1

    def test_a_second_adapter_on_the_same_stand_in_creates_no_project(
        self,
        github_adapter: GitHubProjectAdapter,
        project_config: ProjectManagementConfig,
        column_mapping: ColumnMapping,
        recorded_api: RecordedGitHubApi,
        github_client: GitHubApiClient,
    ) -> None:
        first = asyncio.run(github_adapter.ensure_project())
        other = GitHubProjectAdapter(project=project_config, mapping=column_mapping, client=github_client)
        assert asyncio.run(other.ensure_project()) == first
        assert len(recorded_api.projects()) == 1

    def test_board_url_gives_the_url_of_the_project(self, github_adapter: GitHubProjectAdapter) -> None:
        board = asyncio.run(github_adapter.ensure_project())
        assert isinstance(board, ProjectBoard)
        assert github_adapter.board_url() == board.url

    @pytest.mark.parametrize(("kind", "roadmap_id", "title"), ROADMAP)
    def test_each_roadmap_item_is_an_issue_of_the_project_titled_with_its_id(
        self,
        github_adapter: GitHubProjectAdapter,
        recorded_api: RecordedGitHubApi,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
    ) -> None:
        items = self._create_roadmap(github_adapter)
        issue = next(entry for entry in recorded_api.issues() if entry["id"] == items[roadmap_id].tool_id)
        assert issue["title"] == f"{roadmap_id} {title}"
        labels = issue["labels"]
        project_items = recorded_api.projects()[0]["items"]
        assert isinstance(labels, list)
        assert isinstance(project_items, list)
        assert "phase:p1" in labels
        assert issue["milestone"] == "P1"
        assert items[roadmap_id].tool_id in project_items

    @pytest.mark.parametrize(("kind", "roadmap_id", "title"), ROADMAP)
    def test_read_item_gives_back_the_roadmap_id_kind_labels_and_milestone(
        self, github_adapter: GitHubProjectAdapter, kind: BoardItemKind, roadmap_id: str, title: str
    ) -> None:
        items = self._create_roadmap(github_adapter)
        tool_id = items[roadmap_id].tool_id
        assert tool_id is not None
        read = asyncio.run(github_adapter.read_item(tool_id))
        assert isinstance(read, BoardItem)
        assert read.roadmap_id == roadmap_id
        assert read.kind == kind
        assert read.labels == LABELS
        assert read.milestone == MILESTONE

    def test_creating_the_roadmap_twice_duplicates_nothing(
        self,
        github_adapter: GitHubProjectAdapter,
        project_config: ProjectManagementConfig,
        column_mapping: ColumnMapping,
        github_client: GitHubApiClient,
        recorded_api: RecordedGitHubApi,
    ) -> None:
        first = self._create_roadmap(github_adapter)
        counts = self._counts(recorded_api)
        fresh = GitHubProjectAdapter(project=project_config, mapping=column_mapping, client=github_client)
        second = self._create_roadmap(fresh)
        assert {key: item.tool_id for key, item in second.items()} == {key: item.tool_id for key, item in first.items()}
        assert self._counts(recorded_api) == counts
        assert counts == (4, 4, 1, 1, 1)

    def test_a_title_that_starts_with_the_roadmap_id_is_not_prefixed_twice(
        self, github_adapter: GitHubProjectAdapter
    ) -> None:
        item = asyncio.run(
            github_adapter.create_item(BoardItemKind.TICKET, "T1.01", "T1.01 Already prefixed", "", [], None)
        )
        assert isinstance(item, BoardItem)
        assert item.title == "T1.01 Already prefixed"

    def test_a_seeded_issue_not_on_the_project_is_added_not_created_again(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        seeded = recorded_api.seed_issue("T1.03 Seeded")
        item = asyncio.run(github_adapter.create_item(BoardItemKind.TICKET, "T1.03", "Seeded", "", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id == seeded
        assert len(recorded_api.issues()) == 1
        assert recorded_api.projects()[0]["items"] == [seeded]

    def test_list_items_lists_every_item_once_with_its_roadmap_id(self, github_adapter: GitHubProjectAdapter) -> None:
        self._create_roadmap(github_adapter)
        listed = asyncio.run(github_adapter.list_items())
        assert sorted(item.roadmap_id for item in listed) == sorted(roadmap_id for _, roadmap_id, _ in ROADMAP)

    def test_update_item_keeps_the_prefix_kind_added_label_and_assignee(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        seeded = recorded_api.seed_issue(
            "E1.2 Old title", body="Old.\n\n<!-- hscaffold-kind: epic -->", labels=["added-by-a-person"]
        )
        recorded_api.seed_assignee(seeded, "account-a")
        asyncio.run(github_adapter.ensure_labels(LABELS))
        created = asyncio.run(github_adapter.create_item(BoardItemKind.EPIC, "E1.2", "Old title", "Old.", [], None))
        assert isinstance(created, BoardItem)
        assert created.tool_id is not None
        updated = asyncio.run(github_adapter.update_item(created.tool_id, "New title", "New body.", LABELS))
        assert isinstance(updated, BoardItem)
        assert updated.title.startswith("E1.2 ")
        assert "New title" in updated.title
        assert updated.roadmap_id == "E1.2"
        assert updated.kind == BoardItemKind.EPIC
        assert set(updated.labels) == {"added-by-a-person", "phase:p1"}
        assert updated.assignee is not None
        assert updated.assignee.id == "account-a"
        issue = recorded_api.issues()[0]
        body = issue["body"]
        assert isinstance(body, str)
        assert "New body." in body
        assert issue["assignees"] == ["account-a"]

    def test_read_item_of_an_unknown_id_is_refused_naming_the_adapter(
        self, github_adapter: GitHubProjectAdapter
    ) -> None:
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(github_adapter.read_item("no-such-issue"))
        assert "github-projects" in str(raised.value) or raised.value.adapter_id == "github-projects"

    def test_the_exact_project_is_found_beyond_the_first_page_of_matches(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.seed_projects([f"Roadmap {index}" for index in range(25)] + ["Roadmap"])
        board = asyncio.run(github_adapter.ensure_project())
        assert isinstance(board, ProjectBoard)
        assert board.tool_id == "project-26"
        assert len(recorded_api.projects()) == 26

    def test_a_label_beyond_the_first_hundred_is_reused_on_create(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.seed_labels([f"label-{index}" for index in range(120)] + ["Phase:P1"])
        item = asyncio.run(
            github_adapter.create_item(BoardItemKind.TICKET, "T1.01", "First", "Body.", ["phase:p1"], None)
        )
        assert isinstance(item, BoardItem)
        assert len(recorded_api.labels()) == 121

    def test_ensure_labels_reuses_a_label_beyond_the_first_hundred(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.seed_labels([f"label-{index}" for index in range(120)])
        assert asyncio.run(github_adapter.ensure_labels(["label-119", "new"])) is None
        assert len(recorded_api.labels()) == 121

    def test_update_item_keeps_labels_beyond_the_first_hundred(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.seed_labels([f"label-{index}" for index in range(120)])
        issue_id = recorded_api.seed_issue("T1.01 First", "Body.", ["label-110", "added"])
        item = asyncio.run(github_adapter.update_item(issue_id, "First", "New body.", ["label-115"]))
        assert isinstance(item, BoardItem)
        held = recorded_api.issues()[0]["labels"]
        assert isinstance(held, list)
        assert sorted(str(name) for name in held) == ["added", "label-110", "label-115"]
        assert len(recorded_api.labels()) == 121

    def test_a_milestone_beyond_the_first_hundred_is_not_created_again(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.seed_milestones([f"M{index}" for index in range(120)])
        assert asyncio.run(github_adapter.ensure_milestone("M119")) is None
        assert len(recorded_api.milestones()) == 120
