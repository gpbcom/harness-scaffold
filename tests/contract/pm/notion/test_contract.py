from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.notion.notion import NotionAdapter
from tests.contract.pm.contract import PmAdapterContract


class TestNotionContract:
    contract = PmAdapterContract()

    def test_every_operation_is_present_and_not_abstract(self) -> None:
        self.contract.check_operations(NotionAdapter)

    @pytest.mark.parametrize(
        "check",
        [
            "check_interface_version",
            "check_create_twice",
            "check_link",
            "check_move_uses_mapping",
            "check_assignee",
            "check_second_claim",
            "check_file_issue_twice",
            "check_degradations",
        ],
    )
    def test_the_adapter_passes_each_check_of_the_contract(self, check: str, notion_adapter: NotionAdapter) -> None:
        assert getattr(self.contract, check)(notion_adapter) is None
