from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.ai.contract import AiAdapterContract

NAMES = ["gemini", "cursor", "antigravity"]
CASES = [("gemini", GeminiAdapter), ("cursor", CursorAdapter), ("antigravity", AntigravityAdapter)]


def a_config(name: str) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": name, "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def a_request(tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
    return AgentRequest(task_id="K08", tier=tier, prompt="Do the work.", tools=tools, worktree="worktree", timeout_s=60)


class TestAiToolRegistrations:
    @pytest.mark.parametrize("name", ["claude-code", "codex", "gemini", "cursor", "antigravity"])
    def test_the_registry_lists_the_tool_among_the_ai_tools(self, name: str) -> None:
        assert name in Registry().names(RegistryKind.AI_TOOL)

    @pytest.mark.parametrize(("name", "adapter_class"), CASES)
    def test_the_registry_gives_the_adapter_class(self, name: str, adapter_class: type) -> None:
        assert Registry().get(RegistryKind.AI_TOOL, name) is adapter_class

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_declares_its_scopes_as_the_contract_wants(self, name: str) -> None:
        AiAdapterContract().check_scopes(Registry().get(RegistryKind.AI_TOOL, name)())

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_keeps_target_paths_inside_the_scope_root(self, name: str) -> None:
        AiAdapterContract().check_target_paths(Registry().get(RegistryKind.AI_TOOL, name)())

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_refuses_an_undeclared_scope_and_writes_nothing(
        self, name: str, tmp_path: Path
    ) -> None:
        project_folder = tmp_path / "project"
        home_folder = tmp_path / "home"
        project_folder.mkdir()
        home_folder.mkdir()
        adapter = Registry().get(RegistryKind.AI_TOOL, name)()
        AiAdapterContract().check_undeclared_scope(adapter, a_config(name), project_folder, home_folder)

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_keeps_repository_only_files_out_of_the_global_scope(self, name: str) -> None:
        AiAdapterContract().check_global_scope(Registry().get(RegistryKind.AI_TOOL, name)(), a_config(name))

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_reports_its_capabilities_as_the_contract_wants(self, name: str) -> None:
        AiAdapterContract().check_capabilities(Registry().get(RegistryKind.AI_TOOL, name)())

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_builds_its_headless_commands_as_the_contract_wants(self, name: str) -> None:
        AiAdapterContract().check_headless_commands(Registry().get(RegistryKind.AI_TOOL, name), a_request)

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_reports_a_missing_executable_as_the_contract_wants(
        self, name: str, tmp_path: Path
    ) -> None:
        AiAdapterContract().check_missing_executable(Registry().get(RegistryKind.AI_TOOL, name), tmp_path)

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_lists_its_instruction_files_without_writing(self, name: str, tmp_path: Path) -> None:
        AiAdapterContract().check_instruction_files(Registry().get(RegistryKind.AI_TOOL, name)(), tmp_path)

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_forbids_the_actions_the_contract_wants(self, name: str) -> None:
        AiAdapterContract().check_forbidden_actions(Registry().get(RegistryKind.AI_TOOL, name)())

    @pytest.mark.parametrize("name", NAMES)
    def test_the_registered_class_declares_the_interface_version(self, name: str) -> None:
        AiAdapterContract().check_interface_version(Registry().get(RegistryKind.AI_TOOL, name)())
