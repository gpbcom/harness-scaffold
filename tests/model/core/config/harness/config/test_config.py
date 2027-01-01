from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.board.config import BoardConfig
from hscaffold.model.core.config.board.exception import SEBoardConfigInvalidCloseDone
from hscaffold.model.core.config.git.exception import SEGitConfigInvalidHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidAiTools,
    SEHarnessConfigInvalidLanguages,
    SEHarnessConfigInvalidTelemetry,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.harness.pack.config import PacksConfig
from hscaffold.model.core.config.harness.pack.exception import SEPacksConfigInvalidIndex
from hscaffold.model.core.config.interface.adopt.config import AdoptConfig
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.exception import SEDeviceConfigNoSize
from hscaffold.model.core.config.interface.exception import SEInterfaceConfigInvalidKind
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.core.config.language.exception import SELanguageConfigUnknownToolchain
from hscaffold.model.core.config.language.toolchain.toolchain import PackToolchains
from hscaffold.model.core.config.module.config import ModulesConfig
from hscaffold.model.core.config.module.qa.config import QaConfig
from hscaffold.model.core.config.module.qa.exception import SEQaConfigInvalidBuildEnvironment
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.orchestrator.exception import SEOrchestratorConfigInvalidCiRoles
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.core.config.rule.exception import SERulesConfigInvalidIdPrefix
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.core.config.spec.enums import SpecChangeFormat
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry


class TestHarnessConfig:
    FULL_YAML: ClassVar[str] = """
project:
  name: demo
  description: A demo project.
languages: [python, typescript]
git:
  host: github
  main-branch: master
  development-branch: dev
project-management:
  tool: jira
  site: https://example.atlassian.net
  project: DEMO
ai-tools:
  - {id: claude-code, scope: project}
  - {id: codex, scope: global}
modules:
  tickets: true
  specs: false
  board: true
  rules: false
  qa: true
"""

    @staticmethod
    def minimal() -> Dict[str, JsonValue]:
        return {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }

    def test_defaults(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.modules == ModulesConfig()
        assert config.project.name == "demo"
        assert config.git.main_branch == "main"
        assert config.git.development_branch == "develop"

    @pytest.mark.parametrize("key", ["project", "languages", "git", "project-management", "ai-tools"])
    def test_the_required_keys_have_no_default(self, key: str) -> None:
        data = self.minimal()
        del data[key]

        with pytest.raises(SEHarnessConfigMissingKey) as caught:
            HarnessConfig.model_validate(data)

        assert key in str(caught.value)

    def test_full_valid_construction(self) -> None:
        config = HarnessConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.project.name == "demo"
        assert config.project.description == "A demo project."
        assert config.language_ids == ["python", "typescript"]
        assert config.git.main_branch == "master"
        assert config.git.development_branch == "dev"
        assert config.project_management.project == "DEMO"
        assert [tool.id.value for tool in config.ai_tools] == ["claude-code", "codex"]
        assert [tool.scope.value for tool in config.ai_tools] == ["project", "global"]
        assert config.modules.qa is True
        assert config.modules.rules is False

    def test_none_becomes_the_default(self) -> None:
        data = self.minimal()
        data["modules"] = None

        config = HarnessConfig.model_validate(data)

        assert config.modules == ModulesConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("languages", "python", SEHarnessConfigInvalidLanguages),
            ("languages", [""], SEHarnessConfigInvalidLanguages),
            ("languages", ["python", "python"], SEHarnessConfigInvalidLanguages),
            ("languages", ["python", {"id": "python", "toolchain": "poetry"}], SEHarnessConfigInvalidLanguages),
            ("languages", [5], SEHarnessConfigInvalidLanguages),
            ("languages", [None], SEHarnessConfigInvalidLanguages),
            ("languages", [["python"]], SEHarnessConfigInvalidLanguages),
            ("ai-tools", "claude-code", SEHarnessConfigInvalidAiTools),
            (
                "ai-tools",
                [{"id": "codex", "scope": "project"}, {"id": "codex", "scope": "global"}],
                SEHarnessConfigInvalidAiTools,
            ),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        value: JsonValue,
        error_type: Type[SEInvalidHarnessConfigException],
    ) -> None:
        data = self.minimal()
        data[key] = value

        with pytest.raises(error_type):
            HarnessConfig.model_validate(data)

    @pytest.mark.parametrize("key", ["boards", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        data = self.minimal()
        data[key] = {}

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            HarnessConfig.model_validate(data)

        assert key in caught.value.cause
        assert "project, languages, git, project-management, ai-tools, modules" in caught.value.action

    def test_round_trip(self) -> None:
        config = HarnessConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert HarnessConfig.model_validate(dumped) == config
        assert HarnessConfig.model_validate(config) == config

    def test_a_non_list_of_languages_names_the_field_and_the_expected_type(self) -> None:
        data = self.minimal()
        data["languages"] = "python"

        with pytest.raises(SEHarnessConfigInvalidLanguages) as caught:
            HarnessConfig.model_validate(data)

        assert caught.value.cause == "Invalid languages: 'python'."
        assert caught.value.action == "Give a list of the ids of the installed language packs."

    def test_an_empty_list_of_languages_is_accepted(self) -> None:
        data = self.minimal()
        data["languages"] = []

        assert HarnessConfig.model_validate(data).language_ids == []

    def test_a_language_is_a_bare_id_or_a_mapping_with_a_toolchain(self) -> None:
        data = self.minimal()
        data["languages"] = yaml.safe_load("[python, {id: typescript, toolchain: npm}]")

        config = HarnessConfig.model_validate(data)

        assert config.language_ids == ["python", "typescript"]
        assert config.languages[0].toolchain is None
        assert config.languages[1].toolchain == "npm"
        assert config.model_dump(mode="json")["languages"] == ["python", {"id": "typescript", "toolchain": "npm"}]

    def test_a_default_toolchain_mapping_survives_a_round_trip(self) -> None:
        data = self.minimal()
        data["languages"] = [{"id": "python", "toolchain": "default"}]
        config = HarnessConfig.model_validate(data)

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped["languages"] == [{"id": "python", "toolchain": "default"}]
        assert HarnessConfig.model_validate(dumped) == config

    def test_a_duplicate_language_id_is_named(self) -> None:
        data = self.minimal()
        data["languages"] = ["python", {"id": "python", "toolchain": "poetry"}]

        with pytest.raises(SEHarnessConfigInvalidLanguages) as caught:
            HarnessConfig.model_validate(data)

        assert "python" in caught.value.cause
        assert caught.value.action == "Give each language pack id once."

    def test_an_undeclared_toolchain_is_refused_and_names_the_declared_ones(self) -> None:
        data = self.minimal()
        data["languages"] = [{"id": "python", "toolchain": "maven"}]
        config = HarnessConfig.model_validate(data)

        with pytest.raises(SELanguageConfigUnknownToolchain) as caught:
            config.check_toolchains([PackToolchains(pack_id="python", toolchains=["default", "poetry"])])

        assert "default, poetry" in caught.value.action

    def test_a_language_absent_from_the_toolchains_is_not_checked(self) -> None:
        data = self.minimal()
        data["languages"] = [{"id": "python", "toolchain": "maven"}]

        HarnessConfig.model_validate(data).check_toolchains([PackToolchains(pack_id="typescript", toolchains=["npm"])])

    def test_a_declared_toolchain_is_accepted(self) -> None:
        data = self.minimal()
        data["languages"] = ["python", {"id": "typescript", "toolchain": "npm"}]

        HarnessConfig.model_validate(data).check_toolchains(
            [
                PackToolchains(pack_id="python", toolchains=["default"]),
                PackToolchains(pack_id="typescript", toolchains=["pnpm", "npm"]),
            ]
        )

    def test_the_default_toolchain_is_written_as_a_bare_id(self) -> None:
        data = self.minimal()
        data["languages"] = [
            {"id": "python", "toolchain": "default"},
            {"id": "typescript", "toolchain": "npm"},
            {"id": "go", "toolchain": "default"},
        ]

        config = HarnessConfig.model_validate(data).without_default_toolchains(
            [
                PackToolchains(pack_id="python", toolchains=["default", "poetry"]),
                PackToolchains(pack_id="typescript", toolchains=["pnpm", "npm"]),
            ]
        )

        assert config.model_dump(mode="json")["languages"] == [
            "python",
            {"id": "typescript", "toolchain": "npm"},
            {"id": "go", "toolchain": "default"},
        ]

    def test_an_empty_list_of_ai_tools_is_accepted(self) -> None:
        data = self.minimal()
        data["ai-tools"] = []

        assert HarnessConfig.model_validate(data).ai_tools == []

    def test_a_duplicate_ai_tool_id_is_named(self) -> None:
        data = self.minimal()
        data["ai-tools"] = [{"id": "gemini", "scope": "project"}, {"id": "gemini", "scope": "global"}]

        with pytest.raises(SEHarnessConfigInvalidAiTools) as caught:
            HarnessConfig.model_validate(data)

        assert "gemini" in caught.value.cause

    def test_a_section_refusal_goes_through_unchanged(self) -> None:
        data = self.minimal()
        data["git"] = {"host": "svn"}

        with pytest.raises(SEGitConfigInvalidHost) as caught:
            HarnessConfig.model_validate(data)

        assert not isinstance(caught.value, ValidationError)

    def test_an_unknown_key_in_a_section_goes_through_unchanged(self) -> None:
        data = self.minimal()
        data["git"] = {"host": "github", "colour": "red"}

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            HarnessConfig.model_validate(data)

        assert "git.colour" in caught.value.cause

    def test_a_top_level_credential_is_refused_without_its_value(self) -> None:
        data = self.minimal()
        data["token"] = "s3cret-value"

        with pytest.raises(SEHarnessConfigCredential) as caught:
            HarnessConfig.model_validate(data)

        assert "token" in str(caught.value)
        assert "s3cret-value" not in str(caught.value)

    def test_a_missing_project_names_the_key(self) -> None:
        data = self.minimal()
        del data["project"]

        with pytest.raises(SEHarnessConfigMissingKey) as caught:
            HarnessConfig.model_validate(data)

        assert "project" in caught.value.cause

    def test_a_value_that_is_not_a_dict_is_refused(self) -> None:
        with pytest.raises(SEInvalidHarnessConfigException):
            HarnessConfig.model_validate(["project"])

    def test_the_fields_follow_the_order_of_the_file(self) -> None:
        names: List[str] = list(HarnessConfig.model_fields)

        assert names == [
            "project",
            "languages",
            "git",
            "project_management",
            "ai_tools",
            "modules",
            "rules",
            "specs",
            "telemetry",
            "orchestrator",
            "gui",
            "team",
            "board",
            "release",
            "qa",
            "tickets",
            "packs",
            "extends",
        ]

    def test_a_config_without_a_rules_key_has_no_rules(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.rules is None

    def test_the_dump_of_a_config_without_rules_holds_no_rules_key(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert "rules" not in config.model_dump(mode="json", exclude_none=True, by_alias=True)

    def test_a_rules_mapping_becomes_a_rules_config(self) -> None:
        data = self.minimal()
        data["rules"] = {"id-prefix": "TKT", "statement-lines-max": 4}

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.rules, RulesConfig)
        assert config.rules.id_prefix == "TKT"
        assert config.rules.statement_lines_max == 4

    def test_a_none_rules_section_stays_none(self) -> None:
        data = self.minimal()
        data["rules"] = None

        assert HarnessConfig.model_validate(data).rules is None

    def test_an_invalid_rules_id_prefix_is_refused(self) -> None:
        data = self.minimal()
        data["rules"] = {"id-prefix": "bad prefix"}

        with pytest.raises(SERulesConfigInvalidIdPrefix):
            HarnessConfig.model_validate(data)

    def test_a_config_without_a_specs_key_has_no_specs(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.specs is None

    def test_a_specs_mapping_becomes_a_specs_config(self) -> None:
        data = self.minimal()
        data["specs"] = {"owners": {"src/billing": "F3"}}

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.specs, SpecsConfig)
        assert config.specs.owners == [TextEntry(key="src/billing", value="F3")]

    def test_a_none_specs_section_stays_none(self) -> None:
        data = self.minimal()
        data["specs"] = None

        assert HarnessConfig.model_validate(data).specs is None

    def test_the_dump_of_a_config_without_specs_holds_no_specs_key(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert "specs" not in config.model_dump(mode="json", exclude_none=True)

    def test_a_specs_change_format_is_read_through_the_config(self) -> None:
        data = self.minimal()
        data["specs"] = {"change-format": "delta"}

        config = HarnessConfig.model_validate(data)

        assert config.specs is not None
        assert config.specs.change_format is SpecChangeFormat.DELTA

    def test_a_config_without_a_telemetry_key_has_no_telemetry(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.telemetry is None

    @pytest.mark.parametrize("value", [True, False, None])
    def test_a_boolean_or_none_telemetry_is_kept(self, value: Optional[bool]) -> None:
        data = self.minimal()
        data["telemetry"] = value

        config = HarnessConfig.model_validate(data)

        assert config.telemetry is value

    @pytest.mark.parametrize("value", ["true", "", 0, 1, 2.5, ["true"], {"enabled": True}])
    def test_a_telemetry_that_is_not_a_boolean_is_refused(self, value: JsonValue) -> None:
        data = self.minimal()
        data["telemetry"] = value

        with pytest.raises(SEHarnessConfigInvalidTelemetry) as caught:
            HarnessConfig.model_validate(data)

        assert "telemetry" in caught.value.cause
        assert "true or false" in caught.value.action

    def test_the_dump_of_a_config_without_telemetry_holds_no_telemetry_key(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert "telemetry" not in config.model_dump(mode="json", exclude_none=True)

    def test_a_telemetry_switched_on_survives_a_round_trip(self) -> None:
        data = self.minimal()
        data["telemetry"] = True
        config = HarnessConfig.model_validate(data)

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", exclude_none=True), sort_keys=False))

        assert dumped["telemetry"] is True
        assert HarnessConfig.model_validate(dumped) == config

    def test_a_config_without_an_orchestrator_key_has_no_orchestrator(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.orchestrator is None

    def test_a_none_orchestrator_section_stays_none(self) -> None:
        data = self.minimal()
        data["orchestrator"] = None

        assert HarnessConfig.model_validate(data).orchestrator is None

    def test_an_orchestrator_mapping_becomes_an_orchestrator_config(self) -> None:
        data = self.minimal()
        data["orchestrator"] = {"max-agents": 4, "ci-roles": {"worker": ["Read", "Bash(git status)"]}}

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.orchestrator, OrchestratorConfig)
        assert config.orchestrator.max_agents == 4
        assert config.orchestrator.ci_roles == [ListEntry(key="worker", values=["Read", "Bash(git status)"])]

    def test_an_orchestrator_section_refusal_goes_through_unchanged(self) -> None:
        data = self.minimal()
        data["orchestrator"] = {"ci-roles": ["worker"]}

        with pytest.raises(SEOrchestratorConfigInvalidCiRoles) as caught:
            HarnessConfig.model_validate(data)

        assert not isinstance(caught.value, ValidationError)

    def test_the_dump_of_a_config_without_an_orchestrator_holds_no_orchestrator_key(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert "orchestrator" not in config.model_dump(mode="json", exclude_none=True)

    def test_a_config_without_a_gui_key_has_no_gui(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.gui is None

    def test_the_dump_of_a_config_without_gui_holds_no_gui_key(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert "gui" not in config.model_dump(mode="json", exclude_none=True)

    def test_a_none_gui_section_stays_none(self) -> None:
        data = self.minimal()
        data["gui"] = None

        assert HarnessConfig.model_validate(data).gui is None

    def test_a_gui_of_one_web_interface_with_two_devices_becomes_a_gui_config(self) -> None:
        data = self.minimal()
        data["gui"] = {"interfaces": [{"name": "backoffice", "kind": "web", "devices": ["desktop", "mobile"]}]}

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.gui, GuiConfig)
        assert config.gui.is_declared is True
        assert isinstance(config.gui.interfaces[0], InterfaceConfig)
        assert config.gui.interfaces[0].name == "backoffice"
        assert [device.name for device in config.gui.interfaces[0].devices] == ["desktop", "mobile"]

    def test_an_unknown_interface_kind_is_refused_through_the_config(self) -> None:
        data = self.minimal()
        data["gui"] = {"interfaces": [{"name": "backoffice", "kind": "terminal"}]}

        with pytest.raises(SEInterfaceConfigInvalidKind) as caught:
            HarnessConfig.model_validate(data)

        assert not isinstance(caught.value, ValidationError)

    def test_a_custom_device_with_no_size_is_refused_through_the_config(self) -> None:
        data = self.minimal()
        data["gui"] = {"interfaces": [{"name": "backoffice", "kind": "web", "devices": [{"name": "watch"}]}]}

        with pytest.raises(SEDeviceConfigNoSize) as caught:
            HarnessConfig.model_validate(data)

        assert "watch" in str(caught.value)

    def test_the_gui_adopt_key_is_accepted_with_its_defaults(self) -> None:
        data = self.minimal()
        data["gui"] = {"adopt": {}}

        config = HarnessConfig.model_validate(data)

        assert config.gui is not None
        assert config.gui.adopt == AdoptConfig()

    def test_the_gui_capture_key_is_accepted(self) -> None:
        data = self.minimal()
        data["gui"] = {"capture": {"timeout-s": 10}}

        config = HarnessConfig.model_validate(data)

        assert config.gui is not None
        assert isinstance(config.gui.capture, CaptureConfig)
        assert config.gui.capture.timeout_s == 10

    def test_a_gui_section_survives_a_round_trip(self) -> None:
        data = self.minimal()
        data["gui"] = {
            "interfaces": [{"name": "backoffice", "kind": "web", "devices": ["desktop", "mobile"]}],
            "default-language": "fr",
            "mockups": {"folder": "docs/ux/mockups"},
        }
        config = HarnessConfig.model_validate(data)

        dumped = yaml.safe_load(
            yaml.safe_dump(config.model_dump(mode="json", exclude_none=True, by_alias=True), sort_keys=False)
        )

        assert dumped["gui"]["interfaces"][0]["name"] == "backoffice"
        assert HarnessConfig.model_validate(dumped) == config

    def test_a_config_without_a_team_key_has_no_team(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.team is None

    def test_the_dump_of_a_config_without_team_holds_no_team_key(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert "team" not in config.model_dump(mode="json", exclude_none=True, by_alias=True)

    def test_a_team_mapping_becomes_a_team_config(self) -> None:
        data = self.minimal()
        data["team"] = {
            "people": [{"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["lead"]}],
            "roles": [{"name": "lead"}],
            "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
        }

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.team, TeamConfig)
        assert config.team.people[0].id == "ana"

    def test_a_none_team_section_stays_none(self) -> None:
        data = self.minimal()
        data["team"] = None

        assert HarnessConfig.model_validate(data).team is None

    def test_the_personal_setting_team_me_is_refused_in_the_shared_file(self) -> None:
        data = self.minimal()
        data["team"] = {
            "me": "ana",
            "people": [{"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["lead"]}],
            "roles": [{"name": "lead"}],
            "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
        }

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            HarnessConfig.model_validate(data)

        assert "team.me" in caught.value.cause

    def test_a_top_level_colour_is_refused(self) -> None:
        data = self.minimal()
        data["colour"] = "red"

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            HarnessConfig.model_validate(data)

        assert "colour" in caught.value.cause

    def test_a_config_without_a_board_key_has_no_board(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.board is None

    def test_a_board_mapping_becomes_a_board_config(self) -> None:
        data = self.minimal()
        data["board"] = {"close-done": False}

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.board, BoardConfig)
        assert config.board.close_done is False

    def test_a_bad_close_done_is_refused_through_the_config(self) -> None:
        data = self.minimal()
        data["board"] = {"close-done": "yes"}

        with pytest.raises(SEBoardConfigInvalidCloseDone):
            HarnessConfig.model_validate(data)

    def test_a_config_without_a_qa_key_has_no_qa(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.qa is None

    def test_a_none_qa_section_stays_none(self) -> None:
        data = self.minimal()
        data["qa"] = None

        assert HarnessConfig.model_validate(data).qa is None

    def test_a_qa_mapping_becomes_a_qa_config(self) -> None:
        data = self.minimal()
        data["qa"] = {"build-environment": ["python", "env.py"]}

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.qa, QaConfig)
        assert config.qa.build_environment == ["python", "env.py"]

    def test_an_invalid_qa_build_environment_is_refused_through_the_config(self) -> None:
        data = self.minimal()
        data["qa"] = {"build-environment": "python env.py"}

        with pytest.raises(SEQaConfigInvalidBuildEnvironment):
            HarnessConfig.model_validate(data)

    def test_an_unknown_key_under_qa_is_refused(self) -> None:
        data = self.minimal()
        data["qa"] = {"colour": "red"}

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            HarnessConfig.model_validate(data)

        assert "qa.colour" in caught.value.cause

    def test_a_packs_mapping_becomes_a_packs_config(self) -> None:
        data = self.minimal()
        data["packs"] = {"index": [{"url": "https://example.com/acme/index.git", "tag": "v1"}]}

        config = HarnessConfig.model_validate(data)

        assert isinstance(config.packs, PacksConfig)
        assert [index.reference for index in config.packs.index] == ["https://example.com/acme/index.git@v1"]

    def test_a_config_with_packs_survives_a_round_trip(self) -> None:
        data = self.minimal()
        data["packs"] = {"index": [{"url": "/srv/index", "tag": "v2"}]}
        config = HarnessConfig.model_validate(data)

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", exclude_none=True), sort_keys=False))

        assert dumped["packs"] == {"index": [{"url": "/srv/index", "tag": "v2"}]}
        assert HarnessConfig.model_validate(dumped) == config

    def test_a_config_without_a_packs_key_has_no_packs(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.packs is None

    def test_a_none_packs_section_stays_none(self) -> None:
        data = self.minimal()
        data["packs"] = None

        assert HarnessConfig.model_validate(data).packs is None

    def test_the_dump_of_a_config_without_packs_holds_the_same_keys_as_before(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        dumped = config.model_dump(mode="json", exclude_none=True)

        assert list(dumped) == ["project", "languages", "git", "project-management", "ai-tools", "modules"]

    def test_an_invalid_packs_index_is_refused(self) -> None:
        data = self.minimal()
        data["packs"] = {"index": "https://example.com/acme/index.git"}

        with pytest.raises(SEPacksConfigInvalidIndex):
            HarnessConfig.model_validate(data)
