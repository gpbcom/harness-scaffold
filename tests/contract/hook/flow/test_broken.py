from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from tests.contract.hook.contract import HookContract


class TestBrokenEvent:
    @pytest.mark.usefixtures("folder")
    def test_a_guard_refuses_a_broken_event_and_the_other_hooks_allow_it_with_a_warning(
        self, mapping: HookMapping, contract: HookContract, caplog: pytest.LogCaptureFixture
    ) -> None:
        contract.check_broken_events(mapping, caplog)
