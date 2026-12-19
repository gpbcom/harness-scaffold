from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from tests.contract.hook.contract import HookContract


class TestHookEvent:
    def test_every_wired_hook_has_one_recorded_event(self, mapping: HookMapping, contract: HookContract) -> None:
        contract.check_recording_covers_wirings(mapping)

    def test_each_recorded_event_is_read_into_the_same_hook_event(
        self, mapping: HookMapping, contract: HookContract, folder: Path
    ) -> None:
        contract.check_event(mapping, folder)

    def test_an_event_the_tool_could_not_have_sent_is_unreadable(
        self, mapping: HookMapping, contract: HookContract
    ) -> None:
        contract.check_unreadable(mapping)
