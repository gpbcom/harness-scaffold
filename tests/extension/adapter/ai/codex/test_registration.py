from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.ai.contract import AiAdapterContract


def a_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "codex", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def a_request(tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
    return AgentRequest(task_id="K01", tier=tier, prompt="Do the work.", tools=tools, worktree="worktree", timeout_s=60)


class TestCodexAdapterRegistration:
    def test_the_registry_lists_codex_among_the_ai_tools(self) -> None:
        assert "codex" in Registry().names(RegistryKind.AI_TOOL)

    def test_the_registry_gives_the_codex_adapter_class(self) -> None:
        assert Registry().get(RegistryKind.AI_TOOL, "codex") is CodexAdapter

    def test_codex_declares_its_scopes_as_the_contract_wants(self) -> None:
        AiAdapterContract().check_scopes(CodexAdapter())

    def test_codex_target_paths_stay_inside_the_scope_root(self) -> None:
        AiAdapterContract().check_target_paths(CodexAdapter())

    def test_codex_refuses_an_undeclared_scope_and_writes_nothing(self, tmp_path: Path) -> None:
        project_folder = tmp_path / "project"
        home_folder = tmp_path / "home"
        project_folder.mkdir()
        home_folder.mkdir()
        AiAdapterContract().check_undeclared_scope(CodexAdapter(), a_config(), project_folder, home_folder)

    def test_codex_keeps_repository_only_files_out_of_the_global_scope(self) -> None:
        AiAdapterContract().check_global_scope(CodexAdapter(), a_config())

    def test_codex_reports_its_capabilities_as_the_contract_wants(self) -> None:
        AiAdapterContract().check_capabilities(CodexAdapter())

    def test_codex_builds_its_headless_commands_as_the_contract_wants(self) -> None:
        AiAdapterContract().check_headless_commands(CodexAdapter, a_request)

    def test_codex_reports_a_missing_executable_as_the_contract_wants(self, tmp_path: Path) -> None:
        AiAdapterContract().check_missing_executable(CodexAdapter, tmp_path)

    def test_codex_lists_its_instruction_files_without_writing(self, tmp_path: Path) -> None:
        AiAdapterContract().check_instruction_files(CodexAdapter(), tmp_path)

    def test_codex_forbids_the_actions_the_contract_wants(self) -> None:
        AiAdapterContract().check_forbidden_actions(CodexAdapter())

    def test_codex_declares_the_interface_version(self) -> None:
        AiAdapterContract().check_interface_version(CodexAdapter())
