from __future__ import annotations

import asyncio
from typing import List

import pytest

from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.gitlab.board.board import GitLabIssueBoard
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.gitlab.board.board import GitLabBoard
from hscaffold.model.extension.adapter.pm.tool.label.label import ToolLabel
from tests.contract.pm.gitlab.fake.server import GitLabStandIn

PROJECT_PATH = "/projects/acme/tools/demo"
WEB_URL = "https://gitlab.example.com/acme/tools/demo"
COLUMNS = ["Backlog", "Ready", "Planned", "Running", "In review", "Done"]


class TestGitLabIssueBoard:
    @pytest.fixture
    def mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
        )

    def _board(
        self, stand_in: GitLabStandIn, store: CredentialStore, project: str = GitLabStandIn.PROJECT
    ) -> GitLabIssueBoard:
        client = GitLabIssueClient(site=stand_in.url, project=project, store=store, retry_wait_s=0.0)
        return GitLabIssueBoard(client)

    def _label_names(self, stand_in: GitLabStandIn) -> List[str]:
        return [str(body["name"]) for body in stand_in.bodies("POST", f"{PROJECT_PATH}/labels")]

    def test_the_recorded_board_is_found_and_nothing_is_created(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, mapping: ColumnMapping
    ) -> None:
        board = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure("ensure", mapping))
        assert board.tool_id == "9"
        assert board.name == "Roadmap"
        assert board.url == f"{WEB_URL}/-/boards/9"
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards") == 0
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/labels") == 0
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/9/lists") == 0

    def test_a_missing_board_is_created_with_its_labels_and_lists_in_order(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, mapping: ColumnMapping
    ) -> None:
        gitlab_stand_in.without_boards()
        board = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure("ensure", mapping))
        assert gitlab_stand_in.bodies("POST", f"{PROJECT_PATH}/boards") == [{"name": "Roadmap"}]
        assert self._label_names(gitlab_stand_in) == COLUMNS
        for body in gitlab_stand_in.bodies("POST", f"{PROJECT_PATH}/labels"):
            assert body["color"] == "#ededed"
        lists = gitlab_stand_in.bodies("POST", f"{PROJECT_PATH}/boards/{board.tool_id}/lists")
        assert len(lists) == len(COLUMNS)
        assert len({str(item["label_id"]) for item in lists}) == len(COLUMNS)
        assert board.name == "Roadmap"
        assert board.url == f"{WEB_URL}/-/boards/{board.tool_id}"

    def test_a_second_ensure_creates_nothing(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, mapping: ColumnMapping
    ) -> None:
        gitlab_stand_in.without_boards()
        gitlab = self._board(gitlab_stand_in, gitlab_store)
        first = asyncio.run(gitlab.ensure("ensure", mapping))
        second = asyncio.run(gitlab.ensure("ensure", mapping))
        assert second == first
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards") == 1
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/labels") == len(COLUMNS)
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{first.tool_id}/lists") == len(COLUMNS)

    def test_a_new_object_on_the_same_project_creates_nothing(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, mapping: ColumnMapping
    ) -> None:
        gitlab_stand_in.without_boards()
        first = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure("ensure", mapping))
        second = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure("ensure", mapping))
        assert second == first
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards") == 1
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/labels") == len(COLUMNS)
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{first.tool_id}/lists") == len(COLUMNS)

    def _stop_after_first_list(self, stand_in: GitLabStandIn, gitlab: GitLabIssueBoard, mapping: ColumnMapping) -> str:
        board = asyncio.run(gitlab.ensure("setup"))
        labels = asyncio.run(gitlab.ensure_labels("setup", [COLUMNS[0]]))
        path = f"/boards/{board.tool_id}/lists"
        asyncio.run(
            gitlab.client.send(
                "setup", "POST", gitlab.client.project_path("setup", path), body={"label_id": int(labels[0].id)}
            )
        )
        return board.tool_id

    def test_a_run_stopped_after_one_list_is_completed_by_the_same_object(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, mapping: ColumnMapping
    ) -> None:
        gitlab_stand_in.without_boards()
        gitlab = self._board(gitlab_stand_in, gitlab_store)
        tool_id = self._stop_after_first_list(gitlab_stand_in, gitlab, mapping)
        asyncio.run(gitlab.ensure("ensure", mapping))
        assert asyncio.run(gitlab.columns("columns")) == ["Open", *COLUMNS, "Closed"]
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{tool_id}/lists") == len(COLUMNS)

    def test_a_run_stopped_after_one_list_is_completed_by_a_new_object(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, mapping: ColumnMapping
    ) -> None:
        gitlab_stand_in.without_boards()
        tool_id = self._stop_after_first_list(gitlab_stand_in, self._board(gitlab_stand_in, gitlab_store), mapping)
        gitlab = self._board(gitlab_stand_in, gitlab_store)
        asyncio.run(gitlab.ensure("ensure", mapping))
        assert asyncio.run(gitlab.columns("columns")) == ["Open", *COLUMNS, "Closed"]
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{tool_id}/lists") == len(COLUMNS)

    def test_a_board_holding_some_mapped_lists_gets_the_others(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        mapping = ColumnMapping(
            backlog="Backlog",
            ready="Ready",
            planned="Planned",
            running="Running",
            in_review="In review",
            done="Blocked",
        )
        gitlab = self._board(gitlab_stand_in, gitlab_store)
        asyncio.run(gitlab.ensure("ensure", mapping))
        assert asyncio.run(gitlab.columns("columns")) == ["Open", *COLUMNS, "Blocked", "Closed"]
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/9/lists") == 1

    def test_open_and_closed_never_become_a_label_or_a_list(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        gitlab_stand_in.without_boards()
        mapping = ColumnMapping(
            backlog="Open", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Closed"
        )
        board = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure("ensure", mapping))
        assert self._label_names(gitlab_stand_in) == ["Ready", "Planned", "Running", "In review"]
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{board.tool_id}/lists") == 4

    def test_two_states_mapped_to_one_column_give_one_list(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        gitlab_stand_in.without_boards()
        mapping = ColumnMapping(
            backlog="Todo", ready="Todo", planned="Planned", running="Running", in_review="In review", done="Done"
        )
        board = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure("ensure", mapping))
        assert self._label_names(gitlab_stand_in) == ["Todo", "Planned", "Running", "In review", "Done"]
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{board.tool_id}/lists") == 5

    def test_a_board_a_person_made_under_another_name_is_left_as_it_is(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, mapping: ColumnMapping
    ) -> None:
        gitlab_stand_in.without_boards()
        gitlab = self._board(gitlab_stand_in, gitlab_store)
        made = asyncio.run(
            gitlab.client.request(
                "setup", "POST", gitlab.client.project_path("setup", "/boards"), GitLabBoard, body={"name": "Mine"}
            )
        )
        board = asyncio.run(gitlab.ensure("ensure", mapping))
        assert board.name == "Roadmap"
        assert board.tool_id != str(made.id)
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{made.id}/lists") == 0

    def test_ensure_without_a_mapping_makes_the_board_and_no_list(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        gitlab_stand_in.without_boards()
        board = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure("ensure"))
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards") == 1
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/labels") == 0
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards/{board.tool_id}/lists") == 0

    def test_columns_give_open_the_lists_by_position_then_closed(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        columns = asyncio.run(self._board(gitlab_stand_in, gitlab_store).columns("columns"))
        assert columns == ["Open", *COLUMNS, "Closed"]

    def test_columns_with_no_board_are_open_and_closed_only(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        gitlab_stand_in.without_boards()
        columns = asyncio.run(self._board(gitlab_stand_in, gitlab_store).columns("columns"))
        assert columns == ["Open", "Closed"]
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards") == 0

    def test_url_is_the_address_of_the_board(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        assert asyncio.run(self._board(gitlab_stand_in, gitlab_store).url("url")) == f"{WEB_URL}/-/boards/9"

    def test_url_with_no_board_is_the_boards_page_and_creates_nothing(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        gitlab_stand_in.without_boards()
        assert asyncio.run(self._board(gitlab_stand_in, gitlab_store).url("url")) == f"{WEB_URL}/-/boards"
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/boards") == 0

    def test_ensure_labels_creates_each_missing_label_once_and_returns_them_in_first_asked_order(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        gitlab_stand_in.without_boards()
        gitlab = self._board(gitlab_stand_in, gitlab_store)
        first = asyncio.run(gitlab.ensure_labels("labels", ["beta", "alpha", "beta"]))
        second = asyncio.run(gitlab.ensure_labels("labels", ["beta", "alpha"]))
        assert all(isinstance(label, ToolLabel) for label in first)
        assert [label.name for label in first] == ["beta", "alpha"]
        assert all(label.id.isdigit() for label in first)
        assert first[0].id != first[1].id
        assert second == first
        assert self._label_names(gitlab_stand_in) == ["beta", "alpha"]

    def test_ensure_labels_returns_an_existing_label_without_creating_it(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        recorded = [label for label in gitlab_stand_in.workspace.labels if label["name"] == "Backlog"]
        labels = asyncio.run(self._board(gitlab_stand_in, gitlab_store).ensure_labels("labels", ["Backlog"]))
        assert labels == [ToolLabel(id=str(recorded[0]["id"]), name="Backlog")]
        assert gitlab_stand_in.count("POST", f"{PROJECT_PATH}/labels") == 0

    @pytest.mark.parametrize("method", ["ensure", "columns", "url"])
    def test_a_project_gitlab_does_not_have_is_refused_and_never_created(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, method: str
    ) -> None:
        gitlab = self._board(gitlab_stand_in, gitlab_store, project="acme/tools/missing")
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(getattr(gitlab, method)(method))
        assert gitlab_stand_in.count("POST", "/projects") == 0
