from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack


def _lacks() -> Dict[str, Lack]:
    return {lack.capability.value: lack for lack in ClaudeCodeAdapter().desktop_profile().lacks}


class TestClaudeCodeDesktopProfile:
    def test_the_profile_gives_the_plugin_the_mcp_file_the_event_and_the_pull_request_hint(self) -> None:
        profile = ClaudeCodeAdapter().desktop_profile()

        assert profile.plugin_manifest == ".claude-plugin/plugin.json"
        assert profile.plugin_marketplace == ".claude-plugin/marketplace.json"
        assert profile.mcp_file == ".mcp.json"
        assert profile.mcp_key == "mcpServers"
        assert profile.notify_event == "Notification"
        assert profile.pull_request_hint == "claude --from-pr {number}"

    def test_no_conversation_command_is_claimed(self) -> None:
        assert ClaudeCodeAdapter().desktop_profile().conversation_commands == []

    def test_the_profile_names_the_scheduler_and_the_steps_of_its_form(self) -> None:
        profile = ClaudeCodeAdapter().desktop_profile()

        assert profile.scheduler == ClaudeCodeAdapter.SCHEDULER
        assert profile.scheduler_steps == list(ClaudeCodeAdapter.SCHEDULER_STEPS)
        assert len(profile.scheduler_steps) >= 1

    def test_the_scheduler_leaves_the_scheduled_run_lacking_with_no_desktop_gap(self) -> None:
        adapter = ClaudeCodeAdapter()
        profile = adapter.desktop_profile()

        assert profile.scheduler is not None
        assert AdapterCapability.SCHEDULED_RUN in profile.lacking()
        assert AdapterCapability.SCHEDULED_RUN not in profile.has()
        assert adapter.desktop_gaps() == []

    def test_claude_code_has_the_plugin_bundle_the_mcp_client_and_the_notification(self) -> None:
        had = ClaudeCodeAdapter().desktop_profile().has()

        assert sorted(capability.value for capability in had) == ["mcp-client", "notify", "plugin-bundle"]

    def test_the_capabilities_are_every_one_but_the_scheduled_run_and_the_conversation(self) -> None:
        capabilities = {capability.value for capability in ClaudeCodeAdapter.CAPABILITIES}

        assert {"plugin-bundle", "mcp-client", "notify"} <= capabilities
        assert not {"scheduled-run", "conversation"} & capabilities

    def test_the_adapter_lacks_what_its_profile_lacks(self) -> None:
        adapter = ClaudeCodeAdapter()

        assert [lack.capability.value for lack in adapter.lacks()] == [
            "rate-limit-answer",
            "scheduled-run",
            "conversation",
        ]
        assert adapter.lacks()[1:] == adapter.desktop_profile().lacks
        assert adapter.capability_gaps() == []

    @pytest.mark.parametrize("capability", ["scheduled-run", "conversation"])
    def test_a_lack_says_that_the_vendor_has_not_documented_it(self, capability: str) -> None:
        assert "not documented" in _lacks()[capability].message

    def test_the_scheduled_run_is_replaced_by_board_schedule(self) -> None:
        assert "board-schedule" in _lacks()["scheduled-run"].replacement

    @pytest.mark.parametrize("words", ["ID", "pull request", "skill", "claude --from-pr"])
    def test_the_conversation_replacement_says_how_a_ticket_stays_reachable(self, words: str) -> None:
        assert words in _lacks()["conversation"].replacement
