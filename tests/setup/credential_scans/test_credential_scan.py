from __future__ import annotations

# Standard library imports
import logging
from typing import ClassVar, Dict, Mapping

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.modules.setup.credential_scans.credential_scan import CredentialScan
from hscaffold.modules.setup.replays.exceptions import SESetupReplayCredentialError
from hscaffold.modules.setup.tokens.token_check import TokenCheck


class TestCredentialScan:
    GITHUB_TOKEN: ClassVar[str] = "ghp_" + "aBcDeFgHiJkLmNoPqRsTuVwXyZaBcDeFgHiJ"
    GITLAB_TOKEN: ClassVar[str] = "glpat-" + "a1b2c3d4e5f6a7b8c9d0"
    LONG_WORD: ClassVar[str] = "a1b2c3d4e5" * 4

    def _config(self, **overrides: Mapping[str, JsonValue]) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [],
        }
        for section, values in overrides.items():
            current = data[section]
            assert isinstance(current, dict)
            current.update(values)
        return HarnessConfigFile().validate(data)

    def _scan(self) -> CredentialScan:
        return CredentialScan(TokenCheck())

    def test_a_config_without_a_token_like_value_has_no_credential(self) -> None:
        assert self._scan().find_credential(self._config()) is None

    def test_a_config_without_a_token_like_value_passes_the_scan(self) -> None:
        self._scan().scan_config(self._config())

    def test_the_default_token_check_is_a_real_one(self) -> None:
        assert isinstance(CredentialScan().tokens, TokenCheck)

    @pytest.mark.parametrize("token", [GITHUB_TOKEN, GITLAB_TOKEN, LONG_WORD])
    def test_a_token_in_the_description_is_found_by_its_field(self, token: str) -> None:
        config = self._config(project={"description": token})
        assert self._scan().find_credential(config) == "project.description"

    @pytest.mark.parametrize("token", [GITHUB_TOKEN, GITLAB_TOKEN, LONG_WORD])
    def test_a_token_in_the_description_is_refused_with_its_field_named(self, token: str) -> None:
        config = self._config(project={"description": token})
        with pytest.raises(SESetupReplayCredentialError) as raised:
            self._scan().scan_config(config)
        assert "project.description" in str(raised.value)
        assert token not in str(raised.value)

    @pytest.mark.parametrize("token", [GITHUB_TOKEN, GITLAB_TOKEN, LONG_WORD])
    def test_the_refusal_exits_with_the_usage_code(self, token: str) -> None:
        config = self._config(project={"description": token})
        with pytest.raises(SESetupReplayCredentialError) as raised:
            self._scan().scan_config(config)
        assert raised.value.exit_code == ExitCode.USAGE

    def test_a_token_in_the_project_management_project_is_named_by_its_alias_path(self) -> None:
        config = self._config(**{"project-management": {"tool": "jira", "project": self.GITHUB_TOKEN}})
        assert self._scan().find_credential(config) == "project-management.project"

    @pytest.mark.parametrize("token", [GITHUB_TOKEN, GITLAB_TOKEN, LONG_WORD])
    def test_no_log_record_holds_the_token_value(self, token: str, caplog: pytest.LogCaptureFixture) -> None:
        config = self._config(project={"description": token})
        scan = CredentialScan(TokenCheck())
        with caplog.at_level(logging.DEBUG):
            scan.find_credential(config)
            with pytest.raises(SESetupReplayCredentialError):
                scan.scan_config(config)
        assert all(token not in record.getMessage() for record in caplog.records)

    def test_an_address_is_not_taken_for_a_token(self) -> None:
        config = self._config(**{"project-management": {"tool": "jira", "site": "https://acme.atlassian.net"}})
        assert self._scan().find_credential(config) is None

    def test_a_short_key_is_not_taken_for_a_token(self) -> None:
        config = self._config(**{"project-management": {"tool": "jira", "project": "ACME"}})
        assert self._scan().find_credential(config) is None
