from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, List, Type

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.contract.ai.contract import AiAdapterContract


class TestAiAdapterContract:
    contract = AiAdapterContract()

    def test_the_scopes_are_declared_and_match_the_description(self, adapter_class: Type[AiToolAdapter]) -> None:
        self.contract.check_scopes(adapter_class())

    def test_every_target_path_stays_inside_its_root(self, adapter_class: Type[AiToolAdapter]) -> None:
        self.contract.check_target_paths(adapter_class())

    def test_an_undeclared_scope_is_refused_and_writes_nothing(
        self,
        adapter_class: Type[AiToolAdapter],
        harness_config: HarnessConfig,
        project_folder: Path,
        home_folder: Path,
    ) -> None:
        self.contract.check_undeclared_scope(adapter_class(), harness_config, project_folder, home_folder)

    def test_nothing_of_one_repository_goes_to_the_global_scope(
        self, adapter_class: Type[AiToolAdapter], harness_config: HarnessConfig
    ) -> None:
        self.contract.check_global_scope(adapter_class(), harness_config)

    def test_no_capability_is_silently_missing(self, adapter_class: Type[AiToolAdapter]) -> None:
        self.contract.check_capabilities(adapter_class())

    def test_a_rate_limit_answer_is_told_or_its_lack_listed(self, adapter_class: Type[AiToolAdapter]) -> None:
        self.contract.check_rate_limit(adapter_class())

    def test_the_headless_command_is_complete_for_every_tier_and_agent(
        self,
        adapter_class: Type[AiToolAdapter],
        an_agent_request: Callable[[AgentTier, List[AgentTool]], AgentRequest],
    ) -> None:
        self.contract.check_headless_commands(adapter_class, an_agent_request)

    def test_a_missing_executable_is_reported_as_not_installed(
        self, adapter_class: Type[AiToolAdapter], tmp_path: Path
    ) -> None:
        self.contract.check_missing_executable(adapter_class, tmp_path)

    def test_an_empty_folder_holds_no_instruction_file(
        self, adapter_class: Type[AiToolAdapter], tmp_path: Path
    ) -> None:
        self.contract.check_instruction_files(adapter_class(), tmp_path)

    def test_the_forbidden_actions_are_distinct_strings(self, adapter_class: Type[AiToolAdapter]) -> None:
        self.contract.check_forbidden_actions(adapter_class())

    def test_the_interface_version_is_one(self, adapter_class: Type[AiToolAdapter]) -> None:
        self.contract.check_interface_version(adapter_class())
