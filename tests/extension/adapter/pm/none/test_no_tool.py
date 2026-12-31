from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Dict, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import (
    BoardItemKind,
    FiledIssueKind,
    LinkKind,
    PmCapability,
    TicketState,
)
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.registry.enums import RegistryKind


def _mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
    )


def _account(name: str = "Ada", account_id: str = "u1") -> ToolAccount:
    return ToolAccount(id=account_id, display_name=name)


def _calls() -> Dict[str, Dict[str, Union[JsonValue, ToolAccount]]]:
    return {
        "check_access": {},
        "ensure_project": {},
        "columns": {},
        "create_item": {
            "kind": BoardItemKind.TICKET,
            "roadmap_id": "T1.01",
            "title": "T1.01 A ticket",
            "body": "Body",
            "labels": ["a"],
            "milestone": None,
        },
        "update_item": {"tool_id": "1", "title": "T1.01 A ticket", "body": "Body", "labels": ["a"]},
        "read_item": {"tool_id": "1"},
        "link": {"kind": LinkKind.PARENT, "from_id": "T1.01", "to_id": "E1.1"},
        "move_item": {"tool_id": "1", "state": TicketState.RUNNING},
        "close_item": {"tool_id": "1"},
        "ensure_milestone": {"name": "P1"},
        "close_milestone": {"name": "P1"},
        "ensure_labels": {"labels": ["a"]},
        "assign": {"tool_id": "1", "account": _account()},
        "unassign": {"tool_id": "1"},
        "remove_label": {"tool_id": "1", "label": "a"},
        "file_issue": {
            "title": "A bug",
            "body": "Body",
            "labels": ["bug"],
            "fingerprint": "abc",
            "kind": FiledIssueKind.BUG,
        },
    }


class TestNoToolAdapter:
    def _call_everything(self, adapter: NoToolAdapter) -> None:
        for name, arguments in _calls().items():
            asyncio.run(getattr(adapter, name)(**arguments))
        asyncio.run(adapter.check_columns(_mapping()))
        asyncio.run(adapter.list_items())
        asyncio.run(adapter.find_account("someone"))
        adapter.board_url()

    def test_its_identity_is_none_with_no_capability(self) -> None:
        assert NoToolAdapter.ID == "none"
        assert NoToolAdapter.DISPLAY_NAME == "No tool"
        assert frozenset() == NoToolAdapter.CAPABILITIES
        assert NoToolAdapter.INTERFACE_VERSION == "2"

    def test_it_is_a_project_tool_adapter(self) -> None:
        assert issubclass(NoToolAdapter, ProjectToolAdapter)

    def test_it_describes_itself_without_capability(self) -> None:
        description = NoToolAdapter().describe()

        assert description.tool_id == "none"
        assert description.interface_version == "2"
        assert description.capabilities == []
        assert PmCapability.ASSIGNEES not in description.capabilities

    @pytest.mark.parametrize("name", list(_calls()))
    def test_a_no_op_operation_returns_its_degradation(self, name: str) -> None:
        result = asyncio.run(getattr(NoToolAdapter(), name)(**_calls()[name]))

        assert result == Degradation(
            adapter="none", operation=name, reason=NoToolAdapter.NOTICE, instead=NoToolAdapter.INSTEAD
        )

    def test_the_sixteen_no_ops_are_all_covered(self) -> None:
        assert len(_calls()) == 16

    def test_check_columns_and_list_items_return_nothing(self) -> None:
        adapter = NoToolAdapter()

        assert asyncio.run(adapter.check_columns(_mapping())) == []
        assert asyncio.run(adapter.list_items()) == []

    def test_find_account_and_board_url_return_none(self) -> None:
        adapter = NoToolAdapter()

        assert asyncio.run(adapter.find_account("someone")) is None
        assert adapter.board_url() is None

    def test_many_calls_say_the_notice_once_at_info(self, caplog: pytest.LogCaptureFixture) -> None:
        adapter = NoToolAdapter()
        with caplog.at_level(logging.DEBUG):
            for _ in range(3):
                self._call_everything(adapter)

        notices = [r for r in caplog.records if r.levelno == logging.INFO and r.getMessage() == NoToolAdapter.NOTICE]
        assert len(notices) == 1
        assert [r for r in caplog.records if r.levelno == logging.INFO] == notices
        assert adapter.reported is True
        assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []

    def test_a_new_instance_reports_again(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.INFO):
            first = NoToolAdapter()
            first.board_url()
            second = NoToolAdapter()
            assert second.reported is False
            second.board_url()

        notices = [r for r in caplog.records if r.getMessage() == NoToolAdapter.NOTICE]
        assert len(notices) == 2
        assert second.reported is True

    def test_a_second_account_assigning_is_not_refused(self) -> None:
        adapter = NoToolAdapter()
        asyncio.run(adapter.assign("1", _account()))

        result = asyncio.run(adapter.assign("1", _account("Grace", "u2")))

        assert isinstance(result, Degradation)
        assert result.operation == "assign"

    def test_no_operation_writes_a_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)

        self._call_everything(NoToolAdapter())

        assert list(tmp_path.iterdir()) == []

    def test_the_constructor_stores_the_project_and_the_mapping(self) -> None:
        project = ProjectManagementConfig.model_validate({"tool": "none"})
        mapping = _mapping()

        adapter = NoToolAdapter(project=project, mapping=mapping)

        assert adapter.project == project
        assert adapter.mapping == mapping

    def test_the_registry_finds_it_under_the_name_none(self) -> None:
        registry = Registry(contracts=[ProjectToolAdapter.CONTRACT])

        assert registry.get(RegistryKind.PM_TOOL, "none") is NoToolAdapter
