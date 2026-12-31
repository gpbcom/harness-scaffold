from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.agent.agent import CiSettingsReport

PASSED_TOOLS = "The role's tools are passed with the allowed tools of its headless command."


def a_config(tools: List[JsonValue]) -> HarnessConfig:
    return HarnessConfigFile().validate(
        {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": tools,
        }
    )


class TestCiSettingsReport:
    def test_the_operation_is_the_ci_settings(self) -> None:
        assert CiSettingsReport.OPERATION == "ci-settings"

    def test_a_tool_with_a_ci_settings_file_has_no_lack(self) -> None:
        config = a_config([{"id": "claude-code", "scope": "project"}])

        assert CiSettingsReport().lacks(config) == []

    def test_a_configuration_without_tools_has_no_lack(self) -> None:
        assert CiSettingsReport().lacks(a_config([])) == []

    @pytest.mark.parametrize(
        ("tool", "name"),
        [
            ("codex", "Codex"),
            ("gemini", "Gemini CLI"),
            ("cursor", "Cursor"),
            ("antigravity", "Antigravity CLI"),
            ("opencode", "OpenCode"),
        ],
    )
    def test_a_headless_tool_without_a_ci_settings_file_has_its_role_tools_passed(self, tool: str, name: str) -> None:
        lacks = CiSettingsReport().lacks(a_config([{"id": tool, "scope": "project"}]))

        assert [lack.operation for lack in lacks] == ["ci-settings"]
        assert lacks[0].reason == f"The AI tool {name} has no settings file for CI."
        assert lacks[0].instead == PASSED_TOOLS
        assert lacks[0].off is False

    def test_a_tool_without_a_headless_run_has_no_agent_started_in_ci(self) -> None:
        lacks = CiSettingsReport().lacks(a_config([{"id": "agents-md", "scope": "project"}]))

        assert [lack.operation for lack in lacks] == ["ci-settings"]
        assert lacks[0].reason == "The AI tool AGENTS.md and Agent Skills has no settings file for CI."
        assert lacks[0].instead == "No agent of this tool is started in CI."

    def test_only_the_tools_that_lack_the_file_are_reported(self) -> None:
        config = a_config([{"id": "claude-code", "scope": "project"}, {"id": "codex", "scope": "project"}])

        lacks = CiSettingsReport().lacks(config)

        assert [lack.reason for lack in lacks] == ["The AI tool Codex has no settings file for CI."]

    def test_the_tools_of_both_scopes_are_reported_project_first(self) -> None:
        config = a_config([{"id": "codex", "scope": "project"}, {"id": "gemini", "scope": "global"}])

        lacks = CiSettingsReport().lacks(config)

        assert [lack.reason for lack in lacks] == [
            "The AI tool Codex has no settings file for CI.",
            "The AI tool Gemini CLI has no settings file for CI.",
        ]

    def test_a_tool_of_the_global_scope_alone_is_reported(self) -> None:
        lacks = CiSettingsReport().lacks(a_config([{"id": "gemini", "scope": "global"}]))

        assert [lack.reason for lack in lacks] == ["The AI tool Gemini CLI has no settings file for CI."]
