from __future__ import annotations

# Standard library imports
import logging
from logging import getLogger

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.description.description import ToolDescription
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.registry.enums import RegistryKind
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


class TestProjectToolAdapter:
    def test_the_operations_are_the_twenty_one_names_in_order(self) -> None:
        assert tuple(OPERATION_NAMES) == ProjectToolAdapter.OPERATIONS

    def test_the_contract_names_the_kind_the_version_and_the_operations(self) -> None:
        contract = ProjectToolAdapter.CONTRACT

        assert contract.kind == RegistryKind.PM_TOOL
        assert contract.interface_versions == ["1"]
        assert contract.operations == list(ProjectToolAdapter.OPERATIONS)

    def test_the_interface_version_is_one(self) -> None:
        assert ProjectToolAdapter.INTERFACE_VERSION == "1"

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
            tool_id="stub", interface_version="1", capabilities=[PmCapability.ASSIGNEES, PmCapability.LABELS]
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
