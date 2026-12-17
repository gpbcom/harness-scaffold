from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from tests.contract.pm.contract import PmAdapterContract


class TestTrelloContract:
    contract = PmAdapterContract()

    def test_every_operation_is_present_callable_and_not_abstract(self) -> None:
        self.contract.check_operations(TrelloAdapter)

    def test_the_interface_version_is_one_the_contract_accepts(self, trello_adapter: TrelloAdapter) -> None:
        self.contract.check_interface_version(trello_adapter)

    def test_creating_one_roadmap_id_twice_gives_one_card(self, trello_adapter: TrelloAdapter) -> None:
        self.contract.check_create_twice(trello_adapter)

    def test_each_kind_of_link_gives_a_link_or_a_degradation(self, trello_adapter: TrelloAdapter) -> None:
        self.contract.check_link(trello_adapter)

    def test_a_move_puts_the_card_in_the_list_of_the_state(self, trello_adapter: TrelloAdapter) -> None:
        self.contract.check_move_uses_mapping(trello_adapter)

    def test_the_assignee_survives_a_move_and_a_close(self, trello_adapter: TrelloAdapter) -> None:
        self.contract.check_assignee(trello_adapter)

    def test_a_second_account_cannot_claim_a_card(self, trello_adapter: TrelloAdapter) -> None:
        self.contract.check_second_claim(trello_adapter)

    def test_filing_one_fingerprint_twice_gives_one_card(self, trello_adapter: TrelloAdapter) -> None:
        self.contract.check_file_issue_twice(trello_adapter)

    def test_every_degradation_names_the_adapter_and_hides_no_declared_capability(
        self, trello_adapter: TrelloAdapter
    ) -> None:
        self.contract.check_degradations(trello_adapter)
