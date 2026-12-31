from __future__ import annotations

# Standard library imports
import logging
from typing import Optional, Tuple, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from tests.contract.hook.contract import HookContract
from tests.extension.adapter.ai.hook.stand_in_mapping import StandInHookMapping


class TestHookMappingFailure:
    REPLACEMENT = "The Git hooks refuse a commit or a push that a failed guard let through."
    MESSAGE = "The tool has no setting that refuses an action when a guard hook fails or times out."

    @staticmethod
    def _fail_closed_mapping() -> Type[HookMapping]:
        return type("FailClosedHookMapping", (StandInHookMapping,), {"FAIL_CLOSED": ("onFailure", "block")})

    def test_the_base_declares_no_fail_closed_form(self) -> None:
        assert HookMapping.FAIL_CLOSED is None

    def test_the_base_holds_the_replacement_and_the_message_of_the_lack(self) -> None:
        assert HookMapping.FAIL_CLOSED_LACK == (self.REPLACEMENT, self.MESSAGE)

    def test_a_tool_with_a_fail_closed_form_has_no_fail_closed_lack(self) -> None:
        assert self._fail_closed_mapping()().fail_closed_lack() is None

    def test_a_tool_without_a_fail_closed_form_lacks_it_for_the_hooks_capability(self) -> None:
        assert StandInHookMapping().fail_closed_lack() == Lack(
            capability=AdapterCapability.HOOKS, replacement=self.REPLACEMENT, message=self.MESSAGE
        )

    def test_the_fail_closed_lack_is_logged_as_a_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            StandInHookMapping().fail_closed_lack()
        assert [record for record in caplog.records if record.levelno == logging.WARNING]

    def test_the_fail_closed_lack_is_not_one_of_the_hook_lacks(self) -> None:
        mapping = StandInHookMapping()
        lack = mapping.fail_closed_lack()
        assert lack is not None
        assert lack not in mapping.hook_lacks()
        assert mapping.hook_lacks() == self._fail_closed_mapping()().hook_lacks()

    @pytest.mark.parametrize(
        ("tool_id", "fail_closed"),
        [
            ("claude-code", ("onFailure", "block")),
            ("cursor", ("failClosed", True)),
            ("codex", None),
            ("gemini", None),
        ],
    )
    def test_each_shipped_mapping_declares_the_form_of_its_tool(
        self, tool_id: str, fail_closed: Optional[Tuple[str, JsonValue]]
    ) -> None:
        mapping = HookContract().discover()[tool_id]
        assert fail_closed == mapping.FAIL_CLOSED
