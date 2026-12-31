from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, List, Union

# Third-party imports
import pytest
from pydantic import BaseModel

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from hscaffold.extension.adapter.pm.notion.notion import NotionAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
    SEProjectToolUnauthorizedError,
)
from tests.contract.pm.contract import PmAdapterContract
from tests.contract.pm.notion.server.server import NotionStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestNotionFailures:
    @staticmethod
    def _created(adapter: NotionAdapter, roadmap_id: str = "T9.01") -> str:
        item = asyncio.run(adapter.create_item(BoardItemKind.TICKET, roadmap_id, "A title", "A body", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    @staticmethod
    def _collect(attempt: Callable[[], Union[BaseModel, List[BoardItem]]], errors: List[SEProjectToolError]) -> None:
        try:
            attempt()
        except SEProjectToolError as error:
            errors.append(error)

    def test_a_move_the_workflow_forbids_names_the_statuses_and_leaves_the_item_in_backlog(
        self, stand_in: NotionStandIn, notion_adapter: NotionAdapter
    ) -> None:
        tool_id = self._created(notion_adapter)
        stand_in.forbidden_moves = {"Backlog": ["Done"]}

        with pytest.raises(SEProjectToolTransitionError) as caught:
            asyncio.run(notion_adapter.move_item(tool_id, TicketState.DONE))

        assert caught.value.operation == "move_item"
        assert caught.value.adapter_id == "notion"
        text = str(caught.value)
        assert "Backlog" in text
        assert "Done" in text
        assert any(status in text for status in ("Ready", "Planned", "Running", "In review"))
        item = asyncio.run(notion_adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        assert item.column == TicketState.BACKLOG

    def test_a_missing_token_is_refused_naming_notion_and_the_command_that_sets_it(
        self, stand_in: NotionStandIn, notion_mapping: ColumnMapping, notion_project: ProjectManagementConfig
    ) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        client = NotionClient(api_url=stand_in.url, credentials=store, timeout_s=5)
        adapter = NotionAdapter(project=notion_project, mapping=notion_mapping, client=client)

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(adapter.check_access())

        assert "notion" in str(caught.value)
        assert "hscaffold credentials set notion" in str(caught.value)

    def test_rate_limiting_is_retried_and_then_refused(
        self, stand_in: NotionStandIn, notion_adapter: NotionAdapter
    ) -> None:
        stand_in.rate_limited = 100

        with pytest.raises(SEProjectToolRateLimitedError) as caught:
            asyncio.run(notion_adapter.list_items())

        assert caught.value.adapter_id == "notion"
        assert len(stand_in.calls) > 1

    def test_an_unknown_page_is_refused(self, notion_adapter: NotionAdapter) -> None:
        with pytest.raises(SEProjectToolRefusedError) as caught:
            asyncio.run(notion_adapter.read_item("00000000-0000-4000-8000-0000000000ff"))

        assert caught.value.operation == "read_item"

    def test_a_database_setting_with_a_space_is_refused_by_notion(
        self, stand_in: NotionStandIn, notion_store: CredentialStore
    ) -> None:
        client = NotionClient(api_url=stand_in.url, credentials=notion_store, timeout_s=5)
        project = ProjectManagementConfig(tool=ProjectManagementTool.NOTION, project="My roadmap")
        adapter = NotionAdapter(project=project, client=client)

        with pytest.raises(SEProjectToolRefusedError) as caught:
            asyncio.run(adapter.ensure_project())

        assert caught.value.operation == "ensure_project"

    @pytest.mark.parametrize("project", [None, ProjectManagementConfig(tool=ProjectManagementTool.NOTION)])
    def test_a_project_without_a_database_is_refused_naming_the_setting(
        self, notion_store: CredentialStore, project: ProjectManagementConfig
    ) -> None:
        client = NotionClient(api_url="http://127.0.0.1:9", credentials=notion_store, timeout_s=1)
        adapter = NotionAdapter(project=project, client=client)

        with pytest.raises(SEProjectToolRefusedError) as caught:
            asyncio.run(adapter.list_items())

        assert "project-management.project" in str(caught.value)

    def test_the_token_appears_in_no_error_log_or_answer_across_a_full_run(
        self,
        stand_in: NotionStandIn,
        notion_adapter: NotionAdapter,
        notion_mapping: ColumnMapping,
        notion_project: ProjectManagementConfig,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        token = NotionStandIn.TOKEN
        errors: List[SEProjectToolError] = []
        answers: List[str] = []
        with caplog.at_level(logging.DEBUG):
            PmAdapterContract().check_degradations(notion_adapter)
            PmAdapterContract().check_assignee(notion_adapter)
            tool_id = self._created(notion_adapter, "T9.20")
            for answer in (
                asyncio.run(notion_adapter.check_access()),
                asyncio.run(notion_adapter.ensure_project()),
                asyncio.run(notion_adapter.read_item(tool_id)),
                asyncio.run(notion_adapter.link(LinkKind.PARENT, tool_id, tool_id)),
                asyncio.run(notion_adapter.file_issue("A bug", "Body", [], "tok", FiledIssueKind.BUG)),
                asyncio.run(notion_adapter.find_account("carol")),
            ):
                if answer is not None:
                    answers.append(answer.model_dump_json())
            stand_in.forbidden_moves = {"Backlog": ["Done"]}
            self._collect(lambda: asyncio.run(notion_adapter.move_item(tool_id, TicketState.DONE)), errors)
            self._collect(lambda: asyncio.run(notion_adapter.read_item("00000000-0000-4000-8000-0000000000ff")), errors)
            bare = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
            client = NotionClient(api_url=stand_in.url, credentials=bare, timeout_s=5)
            unauthorised = NotionAdapter(project=notion_project, mapping=notion_mapping, client=client)
            self._collect(lambda: asyncio.run(unauthorised.check_access()), errors)
            stand_in.rate_limited = 100
            self._collect(lambda: asyncio.run(notion_adapter.list_items()), errors)

        assert len(errors) == 4
        assert all(token not in str(error) for error in errors)
        assert all(token not in message for message in caplog.messages)
        assert all(token not in answer for answer in answers)
