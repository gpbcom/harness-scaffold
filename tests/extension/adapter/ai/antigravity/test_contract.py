from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.contract.ai.contract import AiAdapterContract


class TestAntigravityAdapterContract:
    def test_antigravity_declares_its_scopes_as_the_contract_wants(self) -> None:
        AiAdapterContract().check_scopes(AntigravityAdapter())

    def test_antigravity_target_paths_stay_inside_the_scope_root(self) -> None:
        AiAdapterContract().check_target_paths(AntigravityAdapter())

    def test_antigravity_refuses_an_undeclared_scope_and_writes_nothing(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        project_folder = tmp_path / "project"
        home_folder = tmp_path / "home"
        project_folder.mkdir()
        home_folder.mkdir()
        AiAdapterContract().check_undeclared_scope(AntigravityAdapter(), harness_config, project_folder, home_folder)

    def test_antigravity_keeps_repository_only_files_out_of_the_global_scope(
        self, harness_config: HarnessConfig
    ) -> None:
        AiAdapterContract().check_global_scope(AntigravityAdapter(), harness_config)

    def test_antigravity_reports_its_capabilities_as_the_contract_wants(self) -> None:
        AiAdapterContract().check_capabilities(AntigravityAdapter())

    def test_antigravity_builds_its_headless_commands_as_the_contract_wants(self, tmp_path: Path) -> None:
        def request_builder(tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
            return AgentRequest(
                task_id="K01", tier=tier, prompt="Do the work.", tools=tools, worktree=str(tmp_path), timeout_s=60
            )

        AiAdapterContract().check_headless_commands(AntigravityAdapter, request_builder)

    def test_antigravity_reports_a_missing_executable_as_the_contract_wants(self, tmp_path: Path) -> None:
        AiAdapterContract().check_missing_executable(AntigravityAdapter, tmp_path)

    def test_antigravity_lists_its_instruction_files_without_writing(self, tmp_path: Path) -> None:
        AiAdapterContract().check_instruction_files(AntigravityAdapter(), tmp_path)

    def test_antigravity_forbids_the_actions_the_contract_wants(self) -> None:
        AiAdapterContract().check_forbidden_actions(AntigravityAdapter())

    def test_antigravity_declares_the_interface_version(self) -> None:
        AiAdapterContract().check_interface_version(AntigravityAdapter())
