from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.codex.hook.mapping import CodexHookMapping
from hscaffold.extension.adapter.ai.cursor.hook.mapping import CursorHookMapping
from hscaffold.extension.adapter.ai.gemini.hook.mapping import GeminiHookMapping
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.rule.hook.enums import HookName
from tests.extension.adapter.ai.hook.stand_in_mapping import StandInHookMapping


class TestNotifyDefaultLack:
    REPLACEMENT: ClassVar[str] = "The progress report, and the engine's own sinks of orchestrator.notify."

    @staticmethod
    def a_mapping(
        wirings: Optional[Dict[HookName, Tuple[str, Optional[str]]]] = None,
        lacks: Optional[Dict[HookName, Tuple[str, str]]] = None,
    ) -> HookMapping:
        attributes = {
            "WIRINGS": {**StandInHookMapping.WIRINGS, **(wirings or {})},
            "LACKS": {**StandInHookMapping.LACKS, **(lacks or {})},
        }
        return type("NotifyHookMapping", (StandInHookMapping,), attributes)()

    def test_only_notify_has_a_default_lack(self) -> None:
        assert list(HookMapping.DEFAULT_LACKS) == [HookName.NOTIFY]
        assert HookMapping.DEFAULT_LACKS[HookName.NOTIFY][0] == self.REPLACEMENT

    def test_a_mapping_that_neither_wires_nor_lacks_notify_answers_the_default_lack(self) -> None:
        lack = StandInHookMapping().hook_event(HookName.NOTIFY)

        assert isinstance(lack, Lack)
        assert lack.capability == AdapterCapability.HOOKS
        assert lack.replacement == self.REPLACEMENT
        assert lack.message == HookMapping.DEFAULT_LACKS[HookName.NOTIFY][1]
        assert "hscaffold hook notify" in lack.message

    def test_the_default_lack_is_listed_with_the_lacks_of_the_hooks(self) -> None:
        mapping = StandInHookMapping()

        assert mapping.hook_event(HookName.NOTIFY) in mapping.hook_lacks()

    def test_a_wiring_of_notify_comes_before_the_default_lack(self) -> None:
        mapping = self.a_mapping(wirings={HookName.NOTIFY: ("OnNotice", None)})

        assert mapping.hook_event(HookName.NOTIFY) == HookWiring(event="OnNotice", matcher=None)

    def test_the_own_lack_of_a_mapping_comes_before_the_default_lack(self) -> None:
        mapping = self.a_mapping(lacks={HookName.NOTIFY: ("Watch the screen.", "The stand-in sends no notice.")})

        assert mapping.hook_event(HookName.NOTIFY) == Lack(
            capability=AdapterCapability.HOOKS,
            replacement="Watch the screen.",
            message="The stand-in sends no notice.",
        )

    @pytest.mark.parametrize("mapping", [CodexHookMapping, CursorHookMapping, GeminiHookMapping])
    def test_the_other_tools_lack_notify(self, mapping: Type[HookMapping]) -> None:
        lack = mapping().hook_event(HookName.NOTIFY)

        assert isinstance(lack, Lack)
        assert lack.capability == AdapterCapability.HOOKS
        assert lack.replacement == self.REPLACEMENT
