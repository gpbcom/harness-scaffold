from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.contract.ai.contract import AiAdapterContract


class TestCursorAdapterContract:
    def test_the_scopes_pass_the_contract(self) -> None:
        AiAdapterContract().check_scopes(CursorAdapter())

    def test_the_target_paths_pass_the_contract(self) -> None:
        AiAdapterContract().check_target_paths(CursorAdapter())

    def test_an_undeclared_scope_is_refused_and_writes_nothing(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        project_folder = tmp_path / "project"
        home_folder = tmp_path / "home"
        project_folder.mkdir()
        home_folder.mkdir()
        AiAdapterContract().check_undeclared_scope(CursorAdapter(), harness_config, project_folder, home_folder)

    def test_nothing_goes_to_the_global_scope(self, harness_config: HarnessConfig) -> None:
        AiAdapterContract().check_global_scope(CursorAdapter(), harness_config)

    def test_the_capabilities_pass_the_contract(self) -> None:
        AiAdapterContract().check_capabilities(CursorAdapter())

    def test_the_headless_commands_pass_the_contract(self, tmp_path: Path) -> None:
        def builder(tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
            return AgentRequest(
                task_id="K01", tier=tier, prompt="Do the work.", tools=tools, worktree=str(tmp_path), timeout_s=60
            )

        AiAdapterContract().check_headless_commands(CursorAdapter, builder)

    def test_a_missing_executable_passes_the_contract(self, tmp_path: Path) -> None:
        AiAdapterContract().check_missing_executable(CursorAdapter, tmp_path)

    def test_the_instruction_files_pass_the_contract(self, tmp_path: Path) -> None:
        AiAdapterContract().check_instruction_files(CursorAdapter(), tmp_path)

    def test_the_forbidden_actions_pass_the_contract(self) -> None:
        AiAdapterContract().check_forbidden_actions(CursorAdapter())

    def test_the_interface_version_passes_the_contract(self) -> None:
        AiAdapterContract().check_interface_version(CursorAdapter())
