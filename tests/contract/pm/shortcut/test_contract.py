from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.pm.shortcut.shortcut import ShortcutAdapter
from tests.contract.pm.contract import PmAdapterContract


class TestShortcutContract:
    contract = PmAdapterContract()

    def test_every_operation_is_present_callable_and_not_abstract(self) -> None:
        self.contract.check_operations(ShortcutAdapter)

    def test_the_interface_version_is_one_the_contract_accepts(self, shortcut_adapter: ShortcutAdapter) -> None:
        self.contract.check_interface_version(shortcut_adapter)

    def test_creating_one_roadmap_id_twice_gives_one_item(self, shortcut_adapter: ShortcutAdapter) -> None:
        self.contract.check_create_twice(shortcut_adapter)

    def test_each_kind_of_link_gives_a_link_or_a_degradation(self, shortcut_adapter: ShortcutAdapter) -> None:
        self.contract.check_link(shortcut_adapter)

    def test_a_move_puts_the_item_in_the_column_of_the_state(self, shortcut_adapter: ShortcutAdapter) -> None:
        self.contract.check_move_uses_mapping(shortcut_adapter)

    def test_the_assignee_survives_a_move_and_a_close(self, shortcut_adapter: ShortcutAdapter) -> None:
        self.contract.check_assignee(shortcut_adapter)

    def test_a_second_account_cannot_claim_an_item(self, shortcut_adapter: ShortcutAdapter) -> None:
        self.contract.check_second_claim(shortcut_adapter)

    def test_filing_one_fingerprint_twice_gives_one_issue(self, shortcut_adapter: ShortcutAdapter) -> None:
        self.contract.check_file_issue_twice(shortcut_adapter)

    def test_every_degradation_names_the_adapter_and_hides_no_declared_capability(
        self, shortcut_adapter: ShortcutAdapter
    ) -> None:
        self.contract.check_degradations(shortcut_adapter)
