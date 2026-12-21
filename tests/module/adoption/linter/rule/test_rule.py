from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.module.adoption.linter.rule.rule import SettingRule

TOKEN = "ghp_abcdefghijklmnopqrstuvwxyz0123456789"


def installed(name: str) -> Optional[str]:
    return f"/usr/bin/{name}"


def missing(name: str) -> Optional[str]:
    return None


def a_setting(
    statement: str = "Lines are at most 120 characters", command: Optional[str] = "uv run ruff check"
) -> PackSetting:
    return PackSetting(
        statement=statement,
        file="sub/pyproject.toml",
        line=7,
        command=command,
        key="tool.ruff.line-length",
        tool="ruff",
    )


class TestSettingRule:
    def test_the_source_cites_the_scan_path_the_line_the_key_and_the_pack(self) -> None:
        rule = SettingRule(which=installed).to_rule(a_setting(), "pyproject.toml", "python", "AR-01")
        source = rule.sources[0]
        assert source.kind == RuleSourceKind.LINTER_CONFIG
        assert source.path == "pyproject.toml"
        assert source.line_start == 7
        assert source.setting == "tool.ruff.line-length"
        assert source.read_by == "python"
        assert source.tool == "ruff"

    def test_the_rule_is_an_extracted_linter_rule_of_the_pack_language(self) -> None:
        rule = SettingRule(which=installed).to_rule(a_setting(), "pyproject.toml", "python", "AR-04")
        assert rule.id == "AR-04"
        assert rule.statement == "Lines are at most 120 characters"
        assert rule.origin == ExtractedRuleOrigin.LINTER
        assert rule.status == ExtractedRuleStatus.EXTRACTED
        assert rule.language == "python"

    def test_the_enforcer_is_the_formatted_command_and_the_rule_is_enforced(self) -> None:
        rule = SettingRule(which=installed).to_rule(a_setting(), "pyproject.toml", "python", "AR-01")
        expected = SettingRule.ENFORCER_FORMAT.format(path="pyproject.toml", line=7, command="uv run ruff check")
        assert rule.enforcers == [expected]
        assert rule.enforced is True

    def test_a_setting_without_a_command_has_no_enforcer_and_is_not_enforced(self) -> None:
        rule = SettingRule(which=installed).to_rule(a_setting(command=None), "pyproject.toml", "python", "AR-01")
        assert rule.enforcers == []
        assert rule.enforced is False

    def test_a_tool_that_is_not_installed_marks_its_enforcer(self) -> None:
        rule = SettingRule(which=missing).to_rule(a_setting(), "pyproject.toml", "python", "AR-01")
        assert rule.enforcers[0].endswith(SettingRule.NOT_INSTALLED)
        assert rule.enforced is True

    def test_an_installed_tool_leaves_its_enforcer_unmarked(self) -> None:
        rule = SettingRule(which=installed).to_rule(a_setting(), "pyproject.toml", "python", "AR-01")
        assert SettingRule.NOT_INSTALLED not in rule.enforcers[0]

    def test_the_first_word_of_the_command_is_the_one_looked_up(self) -> None:
        looked_up = []

        def record(name: str) -> Optional[str]:
            looked_up.append(name)
            return None

        SettingRule(which=record).to_rule(a_setting(), "pyproject.toml", "python", "AR-01")
        assert looked_up == ["uv"]

    @pytest.mark.parametrize("statement", [f"Token is {TOKEN}", f"{TOKEN}"])
    def test_a_statement_holding_a_token_is_replaced_by_the_hidden_text(self, statement: str) -> None:
        setting = a_setting(statement=statement)
        rule = SettingRule(which=installed).to_rule(setting, "pyproject.toml", "python", "AR-01")
        assert rule.statement == SettingRule.HIDDEN_FORMAT.format(line=7, path="pyproject.toml")
        assert TOKEN not in rule.model_dump_json()

    def test_the_token_is_in_no_log_record(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("DEBUG"):
            SettingRule(which=installed).to_rule(
                a_setting(statement=f"Token is {TOKEN}"), "pyproject.toml", "python", "AR-01"
            )
        assert any(record.levelname == "WARNING" for record in caplog.records)
        assert TOKEN not in caplog.text
