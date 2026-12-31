from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack


def _lacks() -> Dict[str, Lack]:
    return {lack.capability.value: lack for lack in CodexAdapter().desktop_profile().lacks}


class TestCodexDesktopProfile:
    def test_the_profile_gives_the_plugin_and_the_mcp_file_of_the_project(self) -> None:
        profile = CodexAdapter().desktop_profile()

        assert profile.plugin_manifest == "plugin.json"
        assert profile.plugin_marketplace == ".claude-plugin/marketplace.json"
        assert profile.mcp_file == ".codex/config.toml"
        assert profile.mcp_key == "mcp_servers"

    def test_no_event_and_no_conversation_command_is_claimed(self) -> None:
        profile = CodexAdapter().desktop_profile()

        assert profile.notify_event is None
        assert profile.conversation_commands == []
        assert profile.pull_request_hint is None

    def test_the_profile_names_the_scheduler_and_the_steps_of_its_form(self) -> None:
        profile = CodexAdapter().desktop_profile()

        assert profile.scheduler == CodexAdapter.SCHEDULER
        assert profile.scheduler_steps == list(CodexAdapter.SCHEDULER_STEPS)
        assert len(profile.scheduler_steps) >= 1

    def test_the_scheduler_leaves_the_scheduled_run_lacking_with_no_desktop_gap(self) -> None:
        adapter = CodexAdapter()
        profile = adapter.desktop_profile()

        assert profile.scheduler is not None
        assert AdapterCapability.SCHEDULED_RUN in profile.lacking()
        assert AdapterCapability.SCHEDULED_RUN not in profile.has()
        assert adapter.desktop_gaps() == []

    def test_the_codex_folder_of_the_desktop_app_is_an_unknown(self) -> None:
        assert CodexAdapter().desktop_profile().unknowns == [
            "Whether the ChatGPT desktop app reads the project's .codex/ folder as the command line does "
            "is not documented."
        ]

    def test_codex_has_the_plugin_bundle_and_the_mcp_client(self) -> None:
        had = CodexAdapter().desktop_profile().has()

        assert sorted(capability.value for capability in had) == ["mcp-client", "plugin-bundle"]
        assert {"plugin-bundle", "mcp-client"} <= {capability.value for capability in CodexAdapter.CAPABILITIES}

    def test_the_notification_the_scheduled_run_and_the_conversation_are_lacking_in_order(self) -> None:
        adapter = CodexAdapter()
        lacks = adapter.desktop_profile().lacks

        assert [lack.capability.value for lack in lacks] == ["notify", "scheduled-run", "conversation"]
        assert adapter.lacks()[-3:] == lacks
        assert adapter.capability_gaps() == []

    def test_the_notify_line_is_the_hook_command_of_codex(self) -> None:
        assert CodexAdapter.NOTIFY_LINE == 'notify = ["hscaffold", "hook", "notify", "--tool", "codex"]'

    @pytest.mark.parametrize("words", ["~/.codex/config.toml", "orchestrator.notify"])
    def test_the_notification_replacement_names_the_sinks_and_the_person_s_own_file(self, words: str) -> None:
        assert words in _lacks()["notify"].replacement

    def test_the_notification_replacement_holds_the_line_the_person_may_add(self) -> None:
        assert CodexAdapter.NOTIFY_LINE in _lacks()["notify"].replacement

    def test_the_notification_message_says_the_project_file_is_ignored(self) -> None:
        message = _lacks()["notify"].message

        assert ".codex/config.toml" in message
        assert "ignored" in message

    @pytest.mark.parametrize("capability", ["scheduled-run", "conversation"])
    def test_a_lack_says_that_the_vendor_has_not_documented_it(self, capability: str) -> None:
        assert "not documented" in _lacks()[capability].message

    def test_the_scheduled_run_is_replaced_as_for_claude_code(self) -> None:
        claude = {lack.capability.value: lack for lack in ClaudeCodeAdapter().desktop_profile().lacks}

        assert _lacks()["scheduled-run"].replacement == claude["scheduled-run"].replacement

    def test_the_conversation_replacement_holds_no_claude_command(self) -> None:
        replacement = _lacks()["conversation"].replacement

        assert all(words in replacement for words in ("ID", "pull request", "skill"))
        assert "claude" not in replacement.lower()
