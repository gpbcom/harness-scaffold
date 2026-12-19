from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.core.config.rule.exception import (
    SEInvalidRulesConfigException,
    SERulesConfigInvalidDir,
    SERulesConfigInvalidPacks,
    SERulesConfigInvalidStartSeverity,
)
from hscaffold.model.module.rule.enums import RuleSeverity
from hscaffold.model.module.rule.pack.off.off import RuleOff
from hscaffold.model.module.rule.pack.pack import RulePack


class TestPacks:
    KEYS: ClassVar[List[str]] = ["packs", "dir", "start-severity"]
    LANGUAGE_PACK: ClassVar[Dict[str, JsonValue]] = {
        "name": "python",
        "version": "1.0.0",
        "source": "registry",
        "rules": ["PY-1"],
        "off": [{"rule": "PY-2", "reason": "generated code"}],
    }
    GIT_PACK: ClassVar[Dict[str, JsonValue]] = {
        "name": "acme-conventions",
        "version": "1.2.0",
        "source": "git@host:acme/rules.git",
        "signature": "sha256:abc123",
        "rules": ["AC-2"],
        "off": [{"rule": "AC-1", "reason": "legacy"}],
    }
    FULL_YAML: ClassVar[str] = """
dir: docs/rules
start-severity: error
packs:
- name: python
  version: 1.0.0
  source: registry
  rules:
  - PY-1
  "off":
  - rule: PY-2
    reason: generated code
- name: acme-conventions
  version: 1.2.0
  source: git@host:acme/rules.git
  signature: sha256:abc123
  rules:
  - AC-1
"""
    HARNESS_HEAD: ClassVar[str] = (
        "project:\n"
        "  name: acme-api\n"
        "  description: Billing API for Acme\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: jira\n"
        "  site: https://acme.atlassian.net\n"
        "  project: PRJ\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
        "modules:\n"
        "  tickets: true\n"
        "  specs: true\n"
        "  board: true\n"
        "  rules: true\n"
        "  qa: false\n"
    )

    @staticmethod
    def a_config(packs: List[Dict[str, JsonValue]]) -> RulesConfig:
        return RulesConfig.model_validate({"packs": packs})

    def test_defaults(self) -> None:
        config = RulesConfig.model_validate({})

        assert config.packs is None
        assert config.dir is None
        assert config.start_severity is None
        assert config.rules_dir == ".harness/rules"
        assert config.starting_severity == RuleSeverity.WARNING
        assert RulesConfig.DIR_DEFAULT == ".harness/rules"

    def test_full_valid_construction(self) -> None:
        config = RulesConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.dir == "docs/rules"
        assert config.rules_dir == "docs/rules"
        assert config.start_severity == RuleSeverity.ERROR
        assert config.starting_severity == RuleSeverity.ERROR
        assert config.packs is not None
        assert [pack.name for pack in config.packs] == ["python", "acme-conventions"]
        assert all(isinstance(pack, RulePack) for pack in config.packs)

    @pytest.mark.parametrize("key", KEYS)
    def test_none_becomes_the_default(self, key: str) -> None:
        assert RulesConfig.model_validate({key: None}) == RulesConfig()

    @pytest.mark.parametrize("by_alias", [True, False])
    def test_an_unset_key_is_left_out_of_the_dump(self, by_alias: bool) -> None:
        dumped = RulesConfig().model_dump(mode="json", by_alias=by_alias)

        assert not {"packs", "dir", "start-severity", "start_severity"} & set(dumped)

    @pytest.mark.parametrize("by_alias", [True, False])
    def test_a_set_key_is_dumped_and_the_others_are_not(self, by_alias: bool) -> None:
        dumped = RulesConfig.model_validate({"dir": "docs/rules"}).model_dump(mode="json", by_alias=by_alias)

        assert dumped["dir"] == "docs/rules"
        assert not {"packs", "start-severity", "start_severity"} & set(dumped)

    def test_round_trip(self) -> None:
        config = RulesConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert {"packs", "dir", "start-severity"} <= set(dumped)
        assert dumped["start-severity"] == "error"
        assert RulesConfig.model_validate(dumped) == config
        assert RulesConfig.model_validate(config) == config

    def test_a_pack_object_is_kept(self) -> None:
        pack = RulePack.model_validate(self.GIT_PACK)

        config = RulesConfig.model_validate({"packs": [pack]})

        assert config.packs == [pack]

    def test_an_empty_list_of_packs_is_kept(self) -> None:
        assert RulesConfig.model_validate({"packs": []}).packs == []

    def test_the_severity_is_read_as_an_enum_member(self) -> None:
        assert RulesConfig.model_validate({"start-severity": RuleSeverity.ERROR}).start_severity == RuleSeverity.ERROR
        assert RulesConfig.model_validate({"start-severity": "warning"}).start_severity == RuleSeverity.WARNING

    def test_the_dir_is_stripped(self) -> None:
        assert RulesConfig.model_validate({"dir": " docs/rules "}).dir == "docs/rules"

    @pytest.mark.parametrize(
        "value", ["/abs/path", "C:/rules", "C:rules", "../up", "a/../b", "a/..", "a\\b", "", "  ", 5, True, ["a"]]
    )
    def test_an_unsafe_dir_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SERulesConfigInvalidDir):
            RulesConfig.model_validate({"dir": value})

    @pytest.mark.parametrize("value", ["info", "", "fatal", 5, True, ["error"]])
    def test_an_unknown_severity_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SERulesConfigInvalidStartSeverity):
            RulesConfig.model_validate({"start-severity": value})

    @pytest.mark.parametrize("value", ["python", 5, True, {"name": "python"}, "registry"])
    def test_packs_that_is_not_a_list_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SERulesConfigInvalidPacks):
            RulesConfig.model_validate({"packs": value})

    @pytest.mark.parametrize(
        "pack",
        [
            5,
            "python",
            {},
            {"name": "python"},
            {"name": "python", "version": "1.0.0"},
            {"name": "python", "version": "1.0.0", "source": "registry", "colour": "red"},
            {"name": "python", "version": "1.0.0", "source": "registry", "off": [{"rule": "PY-1"}]},
            {"name": "python", "version": "1.0.0", "source": "registry", "off": [{"rule": "PY-1", "reason": ""}]},
            {"name": "python", "version": "1.0.0", "source": "registry", "off": [{"rule": "PY-1", "reason": "  "}]},
        ],
    )
    def test_an_invalid_pack_is_refused(self, pack: JsonValue) -> None:
        with pytest.raises(SERulesConfigInvalidPacks):
            RulesConfig.model_validate({"packs": [pack]})

    def test_the_same_pack_name_twice_is_refused(self) -> None:
        with pytest.raises(SERulesConfigInvalidPacks):
            self.a_config([self.LANGUAGE_PACK, dict(self.LANGUAGE_PACK)])

    def test_a_refused_key_is_an_invalid_rules_config_exception(self) -> None:
        with pytest.raises(SEInvalidRulesConfigException):
            RulesConfig.model_validate({"start-severity": "info"})

    @pytest.mark.parametrize(
        "error_type", [SERulesConfigInvalidDir, SERulesConfigInvalidPacks, SERulesConfigInvalidStartSeverity]
    )
    def test_each_new_exception_is_an_invalid_rules_config_exception(
        self, error_type: Type[SEInvalidRulesConfigException]
    ) -> None:
        assert issubclass(error_type, SEInvalidRulesConfigException)

    def test_a_pack_is_found_by_name(self) -> None:
        config = self.a_config([self.LANGUAGE_PACK, self.GIT_PACK])

        found = config.pack("acme-conventions")

        assert found is not None
        assert found.version == "1.2.0"

    @pytest.mark.parametrize("packs", [None, [], [LANGUAGE_PACK]])
    def test_an_unknown_pack_gives_none(self, packs: List[Dict[str, JsonValue]]) -> None:
        assert RulesConfig.model_validate({"packs": packs}).pack("missing") is None

    def test_the_rules_turned_off_in_a_language_pack_are_listed(self) -> None:
        config = self.a_config([self.LANGUAGE_PACK, self.GIT_PACK])

        assert config.off_rules("python") == ["PY-2"]

    def test_a_git_pack_of_the_same_name_turns_off_nothing_for_a_language(self) -> None:
        git_pack = dict(self.GIT_PACK, name="python")

        assert self.a_config([git_pack]).off_rules("python") == []

    @pytest.mark.parametrize("language", ["typescript", ""])
    def test_an_unknown_language_has_no_rule_turned_off(self, language: str) -> None:
        assert self.a_config([self.LANGUAGE_PACK]).off_rules(language) == []

    def test_no_packs_turn_nothing_off(self) -> None:
        assert RulesConfig().off_rules("python") == []

    def test_off_entries_are_rule_off_objects(self) -> None:
        pack = self.a_config([self.LANGUAGE_PACK]).pack("python")

        assert pack is not None
        assert pack.off == [RuleOff(rule="PY-2", reason="generated code")]
        assert pack.is_language is True

    def test_a_whole_harness_file_with_packs_is_loaded(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_text(
            self.HARNESS_HEAD + "rules:\n" + "".join(f"  {line}\n" for line in self.FULL_YAML.strip().splitlines()),
            encoding="utf-8",
        )

        config = HarnessConfigFile().load(path)

        assert config.rules is not None
        assert config.rules.rules_dir == "docs/rules"
        assert config.rules.starting_severity == RuleSeverity.ERROR
        assert config.rules.off_rules("python") == ["PY-2"]
        assert config.rules.pack("acme-conventions") is not None

    def test_write_keys_writes_the_packs_and_they_are_read_back(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        file = HarnessConfigFile()

        written = file.write_keys({"rules.packs": [self.LANGUAGE_PACK, self.GIT_PACK]}, path)
        data = yaml.safe_load(path.read_text(encoding="utf-8"))

        assert written is True
        assert [pack["name"] for pack in data["rules"]["packs"]] == ["python", "acme-conventions"]
        assert RulesConfig.model_validate(data["rules"]).off_rules("python") == ["PY-2"]
        assert file.write_keys({"rules.packs": [self.LANGUAGE_PACK, self.GIT_PACK]}, path) is False
