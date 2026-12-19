from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from tests.contract.hook.contract import HookContract


class TestHookAnswer:
    def test_a_refusal_gives_the_blocking_answer_with_the_rule_and_the_allowed_way(
        self, mapping: HookMapping, contract: HookContract
    ) -> None:
        contract.check_refusal(mapping)

    def test_an_allowance_exits_zero_and_writes_nothing(self, mapping: HookMapping, contract: HookContract) -> None:
        contract.check_allowance(mapping)
