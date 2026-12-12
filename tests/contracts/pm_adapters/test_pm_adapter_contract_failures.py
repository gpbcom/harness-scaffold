from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapters.pm.project_tool import ProjectToolAdapter
from hscaffold.models.pm_adapters.board_items.board_item import BoardItem
from hscaffold.models.pm_adapters.column_mappings.column_mapping import ColumnMapping
from hscaffold.models.pm_adapters.enums import BoardItemKind, TicketState
from hscaffold.models.pm_adapters.exceptions import SEProjectToolTransitionError
from tests.contracts.pm_adapters.fakes.fake_pm_tool import FakePmToolAdapter
from tests.contracts.pm_adapters.fakes.forgetful_pm_tool import ForgetfulPmToolAdapter
from tests.contracts.pm_adapters.fakes.incomplete_pm_tool import IncompletePmTool
from tests.contracts.pm_adapters.pm_adapter_contract import PmAdapterContract


class TestPmAdapterContractFailures:
    contract = PmAdapterContract()

    @pytest.mark.parametrize("operation", ProjectToolAdapter.OPERATIONS)
    def test_an_adapter_missing_one_operation_fails_naming_it_and_the_adapter(self, operation: str) -> None:
        adapter_class = IncompletePmTool().without(operation)

        with pytest.raises(AssertionError) as caught:
            self.contract.check_operations(adapter_class)

        assert operation in str(caught.value)
        assert f"without-{operation}" in str(caught.value)

    @pytest.mark.parametrize("operation", ProjectToolAdapter.OPERATIONS)
    def test_the_incomplete_class_holds_every_other_operation(self, operation: str) -> None:
        adapter_class = IncompletePmTool().without(operation)

        present = [name for name in ProjectToolAdapter.OPERATIONS if hasattr(adapter_class, name)]

        assert sorted([*present, operation]) == sorted(ProjectToolAdapter.OPERATIONS)
        assert not issubclass(adapter_class, ProjectToolAdapter)

    @pytest.mark.parametrize(
        ("check", "operation"),
        [
            ("check_assignee", "move_item"),
            ("check_second_claim", "assign"),
            ("check_create_twice", "create_item"),
            ("check_degradations", "ensure_milestone"),
        ],
    )
    def test_the_forgetful_adapter_fails_each_check_naming_the_operation(
        self, check: str, operation: str, column_mapping: ColumnMapping
    ) -> None:
        adapter = ForgetfulPmToolAdapter(mapping=column_mapping)

        with pytest.raises(AssertionError) as caught:
            getattr(self.contract, check)(adapter)

        assert operation in str(caught.value)
        assert "forgetful" in str(caught.value)

    def test_the_fake_refuses_backlog_straight_to_done_and_still_passes(self, column_mapping: ColumnMapping) -> None:
        adapter = FakePmToolAdapter(mapping=column_mapping)
        created = adapter.create_item(BoardItemKind.TICKET, "T9.01", "A title", "A body", [], None)
        assert isinstance(created, BoardItem)
        assert created.tool_id is not None

        with pytest.raises(SEProjectToolTransitionError):
            adapter.move_item(created.tool_id, TicketState.DONE)

        self.contract.check_move_uses_mapping(FakePmToolAdapter(mapping=column_mapping))
