from __future__ import annotations

# Standard library imports
import logging
from typing import List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.pack.check.capability.capability import PackCapabilityCheck
from hscaffold.engine.orchestrator.pack.check.exception import (
    SEWorkflowPackCheckError,
    SEWorkflowPackCheckHeadlessMissing,
)
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability


class TestPackCapabilityCheck:
    def _pack(self, *steps: List[str]) -> WorkflowPack:
        planners: List[JsonValue] = [
            {
                "name": f"plan-{number}",
                "kind": "run-agent",
                "agent-kind": "planner",
                "capabilities": [*capabilities],
            }
            for number, capabilities in enumerate(steps)
        ]
        closing: List[JsonValue] = [
            {"name": "checks", "kind": "run-gate"},
            {"name": "code-review", "kind": "stop-for-person"},
            {"name": "finish", "kind": "commit-and-publish"},
        ]
        return WorkflowPack.model_validate(
            {"name": "tiny", "version": "1", "engine": ">=0.1", "steps": planners + closing}
        )

    def test_the_check_keeps_the_adapter_it_was_given(self) -> None:
        adapter = ClaudeCodeAdapter()

        check = PackCapabilityCheck(adapter)

        assert check.adapter is adapter

    def test_each_needed_capability_is_listed_once_in_order_of_first_appearance(self) -> None:
        pack = self._pack(["structured-output", "headless"], ["headless", "hooks", "structured-output"])

        needed = PackCapabilityCheck(ClaudeCodeAdapter()).needs(pack)

        assert needed == [
            AdapterCapability.STRUCTURED_OUTPUT,
            AdapterCapability.HEADLESS,
            AdapterCapability.HOOKS,
        ]

    @pytest.mark.parametrize("name", ["default", "quick", "thorough"])
    @pytest.mark.parametrize(
        "adapter_class",
        [ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter, AntigravityAdapter, AgentsMdAdapter],
    )
    def test_a_shipped_pack_needs_nothing_and_meets_no_lack(
        self, name: str, adapter_class: Type[AiToolAdapter]
    ) -> None:
        pack = WorkflowPackFile().read(name)
        check = PackCapabilityCheck(adapter_class())

        assert check.needs(pack) == []
        assert check.lacks(pack) == []
        assert check.ensure_startable(pack) == []

    def test_a_tool_with_every_needed_capability_meets_no_lack(self) -> None:
        pack = self._pack(["headless", "structured-output", "hooks"])

        assert PackCapabilityCheck(ClaudeCodeAdapter()).lacks(pack) == []

    def test_a_lack_the_adapter_lists_comes_back_as_its_own(self) -> None:
        adapter = GeminiAdapter()
        pack = self._pack(["headless", "structured-output"])

        found = PackCapabilityCheck(adapter).lacks(pack)

        assert found == [lack for lack in adapter.lacks() if lack.capability is AdapterCapability.STRUCTURED_OUTPUT]
        assert len(found) == 1

    def test_the_lacks_follow_the_order_of_the_needs(self) -> None:
        pack = self._pack(["structured-output", "hooks"], ["headless"])

        found = PackCapabilityCheck(AgentsMdAdapter()).lacks(pack)

        assert [lack.capability for lack in found] == [
            AdapterCapability.STRUCTURED_OUTPUT,
            AdapterCapability.HOOKS,
            AdapterCapability.HEADLESS,
        ]

    def test_a_lack_the_adapter_does_not_list_is_written_for_the_pack(self, monkeypatch: pytest.MonkeyPatch) -> None:
        adapter = ClaudeCodeAdapter()
        monkeypatch.setattr(adapter, "CAPABILITIES", frozenset(AdapterCapability) - {AdapterCapability.HOOKS})

        found = PackCapabilityCheck(adapter).lacks(self._pack(["hooks"]))

        assert [lack.capability for lack in found] == [AdapterCapability.HOOKS]
        assert found[0].replacement == PackCapabilityCheck.REPLACEMENT
        assert found[0].message == "Claude Code lacks hooks, which the workflow pack tiny needs."

    def test_each_lack_is_logged_as_a_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        check = PackCapabilityCheck(AgentsMdAdapter(), logging.getLogger("capability-check"))

        with caplog.at_level(logging.WARNING, logger="capability-check"):
            check.lacks(self._pack(["structured-output", "hooks"]))

        levels = [record.levelno for record in caplog.records if record.name == "capability-check"]
        assert levels == [logging.WARNING, logging.WARNING]

    def test_a_run_without_a_headless_need_starts_with_its_lacks(self) -> None:
        check = PackCapabilityCheck(AgentsMdAdapter())
        pack = self._pack(["structured-output", "hooks"])

        found = check.ensure_startable(pack)

        assert found == check.lacks(pack)
        assert len(found) == 2

    def test_a_run_that_needs_a_missing_headless_mode_is_refused(self, caplog: pytest.LogCaptureFixture) -> None:
        check = PackCapabilityCheck(AgentsMdAdapter(), logging.getLogger("capability-check"))

        pack = self._pack(["headless", "hooks"])

        with (
            caplog.at_level(logging.ERROR, logger="capability-check"),
            pytest.raises(SEWorkflowPackCheckHeadlessMissing) as raised,
        ):
            check.ensure_startable(pack)

        assert isinstance(raised.value, SEWorkflowPackCheckError)
        assert AgentsMdAdapter.DISPLAY_NAME in raised.value.cause
        assert "tiny" in raised.value.cause
        assert logging.ERROR in [record.levelno for record in caplog.records if record.name == "capability-check"]
