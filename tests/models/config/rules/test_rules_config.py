from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.config.harness_config.exceptions import SEHarnessConfigUnknownKey
from hscaffold.models.config.rules.exceptions import (
    SEInvalidRulesConfigException,
    SERulesConfigInvalidIdPrefix,
    SERulesConfigInvalidIndexPath,
    SERulesConfigInvalidPagesDir,
    SERulesConfigInvalidRegistryPath,
    SERulesConfigInvalidStatementLinesMax,
)
from hscaffold.models.config.rules.rules_config import RulesConfig


class TestRulesConfig:
    FULL_YAML = """
index-path: docs/rules/index.md
pages-dir: docs/rules/pages
registry-path: docs/rules/enforcement.json
id-prefix: TKT
statement-lines-max: 5
"""

    PATH_ERRORS: Dict[str, Type[SEInvalidRulesConfigException]] = {
        "index-path": SERulesConfigInvalidIndexPath,
        "pages-dir": SERulesConfigInvalidPagesDir,
        "registry-path": SERulesConfigInvalidRegistryPath,
    }

    def test_defaults(self) -> None:
        config = RulesConfig.model_validate({})

        assert config.index_path == ".harness/rules/index.md"
        assert config.pages_dir == ".harness/rules/pages"
        assert config.registry_path == ".harness/rules/enforcement.json"
        assert config.id_prefix == "RULE"
        assert config.statement_lines_max == 3
        assert RulesConfig.SECTION == "rules"

    def test_full_valid_construction(self) -> None:
        config = RulesConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.index_path == "docs/rules/index.md"
        assert config.pages_dir == "docs/rules/pages"
        assert config.registry_path == "docs/rules/enforcement.json"
        assert config.id_prefix == "TKT"
        assert config.statement_lines_max == 5

    def test_values_are_stripped(self) -> None:
        config = RulesConfig.model_validate(
            {"index-path": " a/index.md ", "pages-dir": " a/pages ", "id-prefix": " T1 "}
        )

        assert config.index_path == "a/index.md"
        assert config.pages_dir == "a/pages"
        assert config.id_prefix == "T1"

    @pytest.mark.parametrize("key", ["index-path", "pages-dir", "registry-path", "id-prefix", "statement-lines-max"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert RulesConfig.model_validate({key: None}) == RulesConfig()

    def test_the_bounds_and_the_pattern_are_class_constants(self) -> None:
        assert RulesConfig.STATEMENT_LINES_MAX_MIN == 1
        assert RulesConfig.STATEMENT_LINES_MAX_MAX == 20
        assert RulesConfig.ID_PREFIX_PATTERN == r"^[A-Z][A-Z0-9]*$"

    @pytest.mark.parametrize("value", [1, 20])
    def test_the_bounds_of_the_statement_lines_are_accepted(self, value: int) -> None:
        assert RulesConfig.model_validate({"statement-lines-max": value}).statement_lines_max == value

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("index-path", "", SERulesConfigInvalidIndexPath),
            ("index-path", "   ", SERulesConfigInvalidIndexPath),
            ("index-path", 5, SERulesConfigInvalidIndexPath),
            ("index-path", True, SERulesConfigInvalidIndexPath),
            ("index-path", ["a"], SERulesConfigInvalidIndexPath),
            ("pages-dir", "", SERulesConfigInvalidPagesDir),
            ("pages-dir", 5, SERulesConfigInvalidPagesDir),
            ("pages-dir", ["a"], SERulesConfigInvalidPagesDir),
            ("registry-path", "", SERulesConfigInvalidRegistryPath),
            ("registry-path", 5, SERulesConfigInvalidRegistryPath),
            ("registry-path", ["a"], SERulesConfigInvalidRegistryPath),
            ("id-prefix", "", SERulesConfigInvalidIdPrefix),
            ("id-prefix", "rule", SERulesConfigInvalidIdPrefix),
            ("id-prefix", "1RULE", SERulesConfigInvalidIdPrefix),
            ("id-prefix", "RU-LE", SERulesConfigInvalidIdPrefix),
            ("id-prefix", "RU LE", SERulesConfigInvalidIdPrefix),
            ("id-prefix", 5, SERulesConfigInvalidIdPrefix),
            ("id-prefix", True, SERulesConfigInvalidIdPrefix),
            ("statement-lines-max", 0, SERulesConfigInvalidStatementLinesMax),
            ("statement-lines-max", 21, SERulesConfigInvalidStatementLinesMax),
            ("statement-lines-max", -1, SERulesConfigInvalidStatementLinesMax),
            ("statement-lines-max", True, SERulesConfigInvalidStatementLinesMax),
            ("statement-lines-max", False, SERulesConfigInvalidStatementLinesMax),
            ("statement-lines-max", "3", SERulesConfigInvalidStatementLinesMax),
            ("statement-lines-max", 2.5, SERulesConfigInvalidStatementLinesMax),
            ("statement-lines-max", [3], SERulesConfigInvalidStatementLinesMax),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidRulesConfigException]
    ) -> None:
        with pytest.raises(error_type):
            RulesConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["index-path", "pages-dir", "registry-path"])
    @pytest.mark.parametrize("value", ["/abs/path", "C:/rules", "C:rules", "../up", "a/../b", "a/..", "a\\b", "..\\a"])
    def test_an_unsafe_path_is_refused_for_each_path(self, key: str, value: str) -> None:
        with pytest.raises(self.PATH_ERRORS[key]):
            RulesConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["index-path", "pages-dir", "registry-path"])
    def test_a_dotted_name_is_not_a_parent_segment(self, key: str) -> None:
        config = RulesConfig.model_validate({key: "a/..b/c.d"})

        assert getattr(config, key.replace("-", "_")) == "a/..b/c.d"

    def test_a_refused_value_is_an_invalid_rules_config_exception(self) -> None:
        with pytest.raises(SEInvalidRulesConfigException):
            RulesConfig.model_validate({"id-prefix": "bad"})

    def test_an_invalid_rules_config_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidRulesConfigException, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["index_path", "colour", "statement_lines_max"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            RulesConfig.model_validate({key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = RulesConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"index-path", "pages-dir", "registry-path", "id-prefix", "statement-lines-max"}
        assert RulesConfig.model_validate(dumped) == config
        assert RulesConfig.model_validate(config) == config
