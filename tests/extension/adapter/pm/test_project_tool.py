from __future__ import annotations

# Standard library imports
import asyncio
import inspect
import logging
from logging import getLogger

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.description.description import ToolDescription
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, PmCapability
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.pm.fake.tool import FakePmToolAdapter
from tests.extension.adapter.pm.stub_pm_tool import StubPmToolAdapter

OPERATION_NAMES = [
    "describe",
    "check_access",
    "ensure_project",
    "columns",
    "check_columns",
    "create_item",
    "update_item",
    "read_item",
    "list_items",
    "link",
    "move_item",
    "close_item",
    "ensure_milestone",
    "close_milestone",
    "ensure_labels",
    "assign",
    "unassign",
    "find_account",
    "remove_label",
    "file_issue",
    "board_url",
]

SYNCHRONOUS_NAMES = ["describe", "board_url", "_degrade", "_error"]

COROUTINE_NAMES = [name for name in OPERATION_NAMES if name not in SYNCHRONOUS_NAMES] + [
    "assignee",
    "comment",
    "comments",
]


class TestProjectToolAdapter:
    def test_the_operations_are_the_twenty_one_names_in_order(self) -> None:
        assert tuple(OPERATION_NAMES) == ProjectToolAdapter.OPERATIONS

    def test_the_contract_names_the_kind_the_version_and_the_operations(self) -> None:
        contract = ProjectToolAdapter.CONTRACT

        assert contract.kind == RegistryKind.PM_TOOL
        assert contract.interface_versions == ["2"]
        assert contract.operations == list(ProjectToolAdapter.OPERATIONS)

    def test_the_interface_version_is_two(self) -> None:
        assert ProjectToolAdapter.INTERFACE_VERSION == "2"

    @pytest.mark.parametrize("operation", COROUTINE_NAMES)
    def test_an_operation_that_calls_the_tool_is_a_coroutine(self, operation: str) -> None:
        assert inspect.iscoroutinefunction(getattr(ProjectToolAdapter, operation))

    @pytest.mark.parametrize("operation", SYNCHRONOUS_NAMES)
    def test_an_operation_that_calls_no_tool_is_not_a_coroutine(self, operation: str) -> None:
        assert not inspect.iscoroutinefunction(getattr(ProjectToolAdapter, operation))

    def test_assignee_awaits_read_item_and_gives_its_assignee(self) -> None:
        adapter = FakePmToolAdapter()
        account = FakePmToolAdapter.ACCOUNTS[0]

        async def claim_and_read() -> None:
            created = await adapter.create_item(BoardItemKind.TICKET, "T9.01", "A title", "A body", [], None)
            assert isinstance(created, BoardItem)
            assert created.tool_id is not None
            await adapter.assign(created.tool_id, account)
            assert await adapter.assignee(created.tool_id) == account

        asyncio.run(claim_and_read())

    def test_assignee_gives_the_degradation_of_read_item(self) -> None:
        result = asyncio.run(NoToolAdapter().assignee("42"))

        assert isinstance(result, Degradation)
        assert result.operation == "read_item"

    def test_the_abstract_base_cannot_be_instantiated(self) -> None:
        with pytest.raises(TypeError):
            ProjectToolAdapter()  # type: ignore[abstract]

    @pytest.mark.parametrize("operation", [name for name in OPERATION_NAMES if name != "describe"])
    def test_every_operation_but_describe_is_abstract(self, operation: str) -> None:
        assert operation in ProjectToolAdapter.__abstractmethods__

    def test_describe_is_concrete(self) -> None:
        assert "describe" not in ProjectToolAdapter.__abstractmethods__

    def test_describe_gives_the_id_the_version_and_the_capabilities_sorted_by_value(self) -> None:
        description = StubPmToolAdapter().describe()

        assert description == ToolDescription(
            tool_id="stub", interface_version="2", capabilities=[PmCapability.ASSIGNEES, PmCapability.LABELS]
        )

    def test_the_constructor_defaults_the_project_and_the_mapping_to_none(self) -> None:
        adapter = StubPmToolAdapter()

        assert adapter.project is None
        assert adapter.mapping is None

    def test_the_constructor_stores_the_project_the_mapping_and_the_logger(self) -> None:
        project = ProjectManagementConfig(tool=ProjectManagementTool.JIRA, site="https://a.example", project="ABC")
        mapping = ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="Review", done="Done"
        )
        logger = getLogger("a-test-logger")

        adapter = StubPmToolAdapter(project=project, mapping=mapping, logger=logger)

        assert adapter.project == project
        assert adapter.mapping == mapping
        assert adapter.logger is logger

    def test_the_logger_defaults_to_one_of_its_own(self) -> None:
        assert isinstance(StubPmToolAdapter().logger, logging.Logger)

    def test_degrade_returns_the_degradation_and_logs_one_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            degradation = StubPmToolAdapter()._degrade("link", "no such link", "write it in the body")

        assert degradation == Degradation(
            adapter="stub", operation="link", reason="no such link", instead="write it in the body"
        )
        assert [record.levelno for record in caplog.records].count(logging.WARNING) == 1

    def test_error_returns_the_error_and_logs_one_error(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            error = StubPmToolAdapter()._error(SEProjectToolRefusedError, "read_item", "not found", "check the id")

        assert type(error) is SEProjectToolRefusedError
        assert error.adapter_id == "stub"
        assert error.operation == "read_item"
        assert [record.levelno for record in caplog.records].count(logging.ERROR) == 1
