from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Type

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.contract.language.pack.contract import LanguagePackContract


class TestLanguagePackContract:
    contract = LanguagePackContract()

    def test_every_operation_is_present_callable_and_not_abstract(self, pack_class: Type[LanguagePack]) -> None:
        self.contract.check_operations(pack_class)

    def test_the_interface_version_is_one_the_contract_accepts(self, pack_class: Type[LanguagePack]) -> None:
        self.contract.check_interface_version(pack_class())

    def test_each_file_type_of_the_pack_has_a_comment_style(
        self, pack_class: Type[LanguagePack], harness_config: HarnessConfig
    ) -> None:
        self.contract.check_comment_styles(pack_class(), harness_config)

    def test_every_operation_returns_its_model(
        self, pack_class: Type[LanguagePack], harness_config: HarnessConfig, project_folder: Path
    ) -> None:
        self.contract.check_return_models(pack_class(), harness_config, project_folder)

    def test_the_skeleton_stays_inside_the_folders_and_writes_nothing(
        self, pack_class: Type[LanguagePack], harness_config: HarnessConfig, project_folder: Path
    ) -> None:
        self.contract.check_skeleton(pack_class(), harness_config, ["app", "lib"], project_folder)

    def test_each_toolchain_holds_the_commands_and_an_undeclared_one_is_refused(
        self, pack_class: Type[LanguagePack], project_folder: Path
    ) -> None:
        self.contract.check_commands(pack_class(), project_folder)

    def test_two_calls_on_the_same_input_give_equal_answers(
        self, pack_class: Type[LanguagePack], harness_config: HarnessConfig, project_folder: Path
    ) -> None:
        self.contract.check_repeatable(pack_class(), harness_config, project_folder)

    def test_an_unknown_kind_of_agent_instruction_gives_nothing(self, pack_class: Type[LanguagePack]) -> None:
        self.contract.check_agent_instructions(pack_class())

    def test_an_empty_folder_is_not_recognised_and_stays_empty(
        self, pack_class: Type[LanguagePack], project_folder: Path
    ) -> None:
        self.contract.check_recognise(pack_class(), project_folder)
