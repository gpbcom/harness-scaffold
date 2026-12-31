from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.company.exception import (
    SECompanyLevelCredentialError,
    SECompanyLevelLockedKeyError,
    SECompanyLevelPinError,
)
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigInvalidExtends
from tests.core.config.company.conftest import CompanyProject


class TestCompanyResolution:
    SECRET: ClassVar[str] = "s3cr3t-value"
    CANONICAL: ClassVar[str] = (
        "project:\n"
        "  name: acme-api\n"
        "  description: Billing API for Acme\n"
        "languages:\n"
        "- python\n"
        "- typescript\n"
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
    def a_rule_pack(name: str) -> Dict[str, JsonValue]:
        return {"name": name, "version": "1.0.0", "source": "registry"}

    def a_project(self, company: CompanyProject, data: Dict[str, JsonValue]) -> Path:
        path = company.root / "harness.yaml"
        extends = {"extends": company.source, **data}
        path.write_text(self.CANONICAL + yaml.safe_dump(extends), encoding="utf-8")
        return path

    def test_without_extends_the_file_loads_as_it_does_today(self, company_project: CompanyProject) -> None:
        company_project.install({"orchestrator": {"max-agents": 6}})
        path = company_project.root / "harness.yaml"
        path.write_text(self.CANONICAL, encoding="utf-8")
        config = HarnessConfigFile().load(path)
        assert config == HarnessConfigFile().validate(yaml.safe_load(self.CANONICAL))
        assert config.orchestrator is None
        assert HarnessConfigFile().dump(config) == self.CANONICAL

    def test_resolve_without_a_company_only_validates(self) -> None:
        data = yaml.safe_load(self.CANONICAL)
        assert HarnessConfigFile().resolve(data, None) == HarnessConfigFile().validate(data)

    def test_the_company_value_applies_when_the_project_has_none(self, company_project: CompanyProject) -> None:
        company_project.install({"orchestrator": {"max-agents": 6}})
        config = HarnessConfigFile().load(self.a_project(company_project, {}))
        assert config.orchestrator is not None
        assert config.orchestrator.max_agents == 6
        assert config.extends == company_project.source

    def test_the_project_value_wins_and_the_other_company_keys_stay(self, company_project: CompanyProject) -> None:
        company_project.install({"orchestrator": {"max-agents": 6, "max-cpu-percent": 50}})
        path = self.a_project(company_project, {"orchestrator": {"max-agents": 4}})
        config = HarnessConfigFile().load(path)
        assert config.orchestrator is not None
        assert config.orchestrator.max_agents == 4
        assert config.orchestrator.max_cpu_percent == 50

    def test_a_company_that_adds_a_rule_pack_is_accepted(self, company_project: CompanyProject) -> None:
        company_project.install({"rules": {"packs": [self.a_rule_pack("security")]}, "locked": ["rules.packs"]})
        config = HarnessConfigFile().load(self.a_project(company_project, {}))
        assert config.rules is not None
        assert config.rules.packs is not None
        assert [pack.name for pack in config.rules.packs] == ["security"]

    def test_a_project_list_replaces_an_unlocked_company_list_whole(self, company_project: CompanyProject) -> None:
        company_project.install({"rules": {"packs": [self.a_rule_pack("security")]}})
        path = self.a_project(company_project, {"rules": {"packs": [self.a_rule_pack("style")]}})
        config = HarnessConfigFile().load(path)
        assert config.rules is not None
        assert config.rules.packs is not None
        assert [pack.name for pack in config.rules.packs] == ["style"]

    def test_a_project_value_under_a_locked_path_is_refused_with_the_key_and_the_source(
        self, company_project: CompanyProject
    ) -> None:
        company_project.install({"rules": {"packs": [self.a_rule_pack("security")]}, "locked": ["rules.packs"]})
        path = self.a_project(company_project, {"rules": {"packs": [self.a_rule_pack("style")]}})
        with pytest.raises(SECompanyLevelLockedKeyError) as raised:
            HarnessConfigFile().load(path)
        assert "rules.packs" in raised.value.cause
        assert company_project.source in raised.value.cause

    def test_a_credential_in_the_company_settings_is_refused_and_never_shown_or_logged(
        self, company_project: CompanyProject, caplog: pytest.LogCaptureFixture
    ) -> None:
        company_project.install({"orchestrator": {"token": self.SECRET}})
        path = self.a_project(company_project, {})
        with caplog.at_level(logging.DEBUG), pytest.raises(SECompanyLevelCredentialError) as raised:
            HarnessConfigFile().load(path)
        assert "token" in raised.value.cause
        assert company_project.source in raised.value.cause
        assert self.SECRET not in str(raised.value)
        assert self.SECRET not in caplog.text

    def test_a_company_level_that_is_not_installed_is_refused(self, company_project: CompanyProject) -> None:
        with pytest.raises(SECompanyLevelPinError):
            HarnessConfigFile().load(self.a_project(company_project, {}))

    def test_a_range_in_extends_is_refused_with_the_path(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_text(f"{self.CANONICAL}extends: {CompanyProject.URL}@^1.2.0\n", encoding="utf-8")
        with pytest.raises(SEHarnessConfigInvalidExtends) as raised:
            HarnessConfigFile().load(path)
        assert str(path) in raised.value.cause
