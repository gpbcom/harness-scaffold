from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from tests.contract.hook.contract import HookContract


class TestHookWiring:
    def test_the_four_first_party_tools_have_a_hook_mapping(self, contract: HookContract) -> None:
        found = contract.discover()

        assert {"claude-code", "codex", "gemini", "cursor"} <= set(found)

    def test_every_hook_is_wired_or_lacking_with_a_replacement(
        self, mapping: HookMapping, contract: HookContract
    ) -> None:
        contract.check_wiring(mapping)

    def test_the_shipped_templates_call_each_wired_hook_and_no_other(
        self, mapping: HookMapping, contract: HookContract
    ) -> None:
        contract.check_templates(mapping)

    def test_every_guard_of_the_shipped_templates_fails_closed_or_is_a_reported_lack(
        self, mapping: HookMapping, contract: HookContract
    ) -> None:
        contract.check_fail_closed(mapping)
